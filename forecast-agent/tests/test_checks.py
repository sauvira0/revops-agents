"""python3 -m unittest discover tests   (rules only, no model calls)"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import checks  # noqa: E402

HISTORY = [
    {"quarter": "2025-Q1", "stage": "Proposal", "deals": 100, "won": 10},
    {"quarter": "2025-Q2", "stage": "Proposal", "deals": 100, "won": 20},
    {"quarter": "2025-Q3", "stage": "Proposal", "deals": 100, "won": 20},
    {"quarter": "2025-Q4", "stage": "Proposal", "deals": 100, "won": 30},
]


def deal(i, amount=100.0, stage="Proposal", rep="Rep 01", category="Pipeline", close="2026-12-01"):
    return {"deal_id": f"D{i}", "amount": amount, "stage": stage, "rep": rep, "forecast_category": category,
            "status": "open", "close_date": close, "closed_date": ""}


class RatesTest(unittest.TestCase):
    def test_a_strong_quarter_lifts_the_rate(self):
        self.assertAlmostEqual(checks.stage_rates(HISTORY, 4)["Proposal"], 0.30)
        self.assertAlmostEqual(checks.stage_rates(HISTORY, 1)["Proposal"], 0.10)

    def test_a_rate_never_goes_above_one(self):
        h = [{"quarter": "2025-Q1", "stage": "X", "deals": 10, "won": 1},
             {"quarter": "2025-Q4", "stage": "X", "deals": 10, "won": 10},
             {"quarter": "2025-Q4", "stage": "Y", "deals": 10, "won": 10},
             {"quarter": "2025-Q1", "stage": "Y", "deals": 10, "won": 9}]
        self.assertLessEqual(max(checks.stage_rates(h, 4).values()), 1.0)

    def test_a_quarter_with_no_history_uses_the_average(self):
        self.assertAlmostEqual(checks.stage_rates(HISTORY[:2], 4)["Proposal"], 0.15)

    def test_empty_history_gives_no_rates(self):
        self.assertEqual(checks.stage_rates([], 4), {})


class SimulateTest(unittest.TestCase):
    def test_certain_deals_always_close(self):
        totals = checks.simulate([deal(1), deal(2, 50.0)], {"Proposal": 1.0}, runs=50)
        self.assertEqual(set(totals), {150.0})

    def test_hopeless_deals_never_close(self):
        self.assertEqual(set(checks.simulate([deal(1)], {"Proposal": 0.0}, runs=50)), {0})

    def test_same_seed_same_answer(self):
        deals = [deal(i) for i in range(20)]
        self.assertEqual(checks.simulate(deals, {"Proposal": 0.3}, 200), checks.simulate(deals, {"Proposal": 0.3}, 200))

    def test_unknown_stage_is_skipped_and_reported(self):
        deals = [deal(1), deal(2, stage="Unknown")]
        self.assertEqual(set(checks.simulate(deals, {"Proposal": 1.0}, runs=10)), {100.0})
        self.assertEqual(len(checks.problems(deals, {"Proposal": 1.0})), 1)
        self.assertIn("D2", checks.problems(deals, {"Proposal": 1.0})[0])


class SummaryTest(unittest.TestCase):
    def test_closed_business_is_added_to_every_case(self):
        s = checks.summary([0.0, 100.0, 200.0], 1000.0, 1150.0)
        self.assertEqual((s["low"], s["mid"], s["high"]), (1000.0, 1100.0, 1100.0))
        self.assertAlmostEqual(s["chance_of_target"], 1 / 3)
        self.assertEqual(s["gap"], 50.0)

    def test_no_target_gives_no_chance(self):
        self.assertIsNone(checks.summary([1.0, 2.0], 0, 0)["chance_of_target"])

    def test_no_runs_does_not_crash(self):
        self.assertEqual(checks.summary([], 500.0, 400.0)["chance_of_target"], 1.0)


class RepTest(unittest.TestCase):
    def test_commit_above_the_high_case_is_flagged(self):
        deals = [deal(i, rep="Rep 01", category="Commit") for i in range(10)]
        deals += [deal(i + 10, rep="Rep 02") for i in range(10)]
        rows = {r["rep"]: r for r in checks.by_rep(deals, {"Proposal": 0.2}, runs=500)}
        self.assertTrue(rows["Rep 01"]["flag"])
        self.assertEqual(rows["Rep 01"]["commit"], 1000.0)
        self.assertFalse(rows["Rep 02"]["flag"])


class ReportTest(unittest.TestCase):
    COMPANY = {"name": "Test Co", "as_of": "2026-11-02", "quarter": "2026-Q4", "quarter_end": "2026-12-31",
               "quarter_target": 0, "stages": ["Proposal"]}

    def test_no_open_deals_says_so(self):
        text = agent.report({"company": self.COMPANY, "deals": [], "history": HISTORY})
        self.assertIn("No open deals", text)
        self.assertTrue(text.splitlines()[-1].startswith("A person still decides:"))

    def test_no_target_prints_na(self):
        text = agent.report({"company": self.COMPANY, "deals": [deal(1)], "history": HISTORY})
        self.assertIn("n/a", text)

    def test_next_quarters_deals_are_left_out(self):
        text = agent.report({"company": self.COMPANY, "deals": [deal(1), deal(2, close="2027-02-01")], "history": HISTORY})
        self.assertIn("in 1 deals", text)

    def test_the_sample_flags_the_planted_rep(self):
        text = agent.report(agent.loader.load_company())
        flagged = [line for line in text.splitlines() if "above the high case" in line]
        self.assertEqual(len(flagged), 1)
        self.assertIn("Rep 04", flagged[0])


if __name__ == "__main__":
    unittest.main()
