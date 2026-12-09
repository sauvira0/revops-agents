"""python3 -m unittest discover tests   (rules only, no model calls)"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import checks  # noqa: E402

AS_OF = "2026-11-02"
COMPANY = {"name": "Test Co", "as_of": AS_OF, "policy": {
    "stale_days": 14, "max_pushes": 2, "stage_days_limit": {"Proposal": 30},
    "stage_gates": {"Proposal": ["champion", "economic_buyer"]}}}


def deal(i=1, **changes):
    d = {"deal_id": f"D{i}", "rep": "Rep 01", "amount": 100.0, "stage": "Proposal", "status": "open",
         "created_date": "2026-09-01", "stage_entered_date": "2026-10-20", "last_activity_date": "2026-10-30",
         "close_date": "2026-12-01", "close_date_pushes": 0, "champion": "yes", "economic_buyer": "yes",
         "next_step": "Call booked"}
    d.update(changes)
    return d


def rules(deals):
    return [f["rule"] for f in checks.run_all(deals, COMPANY)]


class RulesTest(unittest.TestCase):
    def test_a_clean_deal_has_no_findings(self):
        self.assertEqual(rules([deal()]), [])

    def test_each_problem_trips_only_its_own_rule(self):
        self.assertEqual(rules([deal(last_activity_date="2026-10-01")]), ["stale"])
        self.assertEqual(rules([deal(stage_entered_date="2026-09-20")]), ["stuck in stage"])
        self.assertEqual(rules([deal(close_date_pushes=2)]), ["close date pushed"])
        self.assertEqual(rules([deal(close_date="2026-10-28")]), ["close date in the past"])
        self.assertEqual(rules([deal(economic_buyer=" ")]), ["stage gate"])

    def test_stale_starts_the_day_after_the_limit(self):
        self.assertEqual(checks.stale([deal(last_activity_date="2026-10-19")], AS_OF, 14), [])
        self.assertEqual(len(checks.stale([deal(last_activity_date="2026-10-18")], AS_OF, 14)), 1)

    def test_closed_deals_are_never_flagged(self):
        old = dict(last_activity_date="2026-01-01", close_date="2026-01-01", close_date_pushes=5, economic_buyer="")
        self.assertEqual(rules([deal(status="won", **old), deal(2, status="lost", **old)]), [])

    def test_a_blank_date_is_a_data_problem_not_a_crash(self):
        self.assertEqual(rules([deal(close_date="", last_activity_date="soon")]), ["data problem"])

    def test_a_stage_with_no_limit_or_gate_is_left_alone(self):
        self.assertEqual(rules([deal(stage="Discovery", stage_entered_date="2026-01-01", economic_buyer="")]), [])

    def test_the_gate_names_the_blank_fields(self):
        f = checks.gate_gaps([deal(champion="", economic_buyer="")], COMPANY["policy"]["stage_gates"])[0]
        self.assertIn("champion, economic buyer", f["detail"])


class RepTest(unittest.TestCase):
    def test_a_deal_with_two_problems_counts_once(self):
        deals = [deal(1, close_date_pushes=3, last_activity_date="2026-09-01"), deal(2)]
        row = checks.by_rep(deals, checks.run_all(deals, COMPANY))[0]
        self.assertEqual((row["open_amount"], row["flagged_amount"], row["share"]), (200.0, 100.0, 0.5))

    def test_worst_rep_comes_first(self):
        deals = [deal(1), deal(2, rep="Rep 02", close_date_pushes=2)]
        self.assertEqual([r["rep"] for r in checks.by_rep(deals, checks.run_all(deals, COMPANY))], ["Rep 02", "Rep 01"])

    def test_zero_dollar_pipeline_has_no_share(self):
        self.assertIsNone(checks.by_rep([deal(amount=0.0)], [])[0]["share"])


class ReportTest(unittest.TestCase):
    def test_no_open_deals_says_so(self):
        text = agent.report({"company": COMPANY, "deals": [deal(status="won")]})
        self.assertIn("No open deals", text)
        self.assertTrue(text.splitlines()[-1].startswith("A person still decides:"))

    def test_long_lists_are_cut_and_counted(self):
        text = agent.report({"company": COMPANY, "deals": [deal(i, close_date_pushes=2) for i in range(13)]})
        self.assertIn("and 3 more", text)

    def test_the_sample_finds_what_was_planted(self):
        c = agent.loader.load_company()
        found = checks.run_all(c["deals"], c["company"])
        count = lambda rule: sum(f["rule"] == rule for f in found)  # noqa: E731
        self.assertEqual((count("stale"), count("close date in the past"), count("close date pushed"), count("stage gate")), (8, 3, 5, 6))
        self.assertEqual(count("data problem"), 0)


if __name__ == "__main__":
    unittest.main()
