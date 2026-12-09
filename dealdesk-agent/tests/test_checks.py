"""python3 -m unittest discover tests   (rules only, no model calls)"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import checks  # noqa: E402
import rollover  # noqa: E402

POLICY = {"segment_max": 30}
REQ = {"requested_discount": 25, "requested_terms": "Unused credits roll over each year; billed in arrears", "reason_from_rep": ""}


def call(*lines):
    return [{"source": "live_deal", "date": "2026-12-01",
             "turns": [{"speaker": "Buyer", "turn": i, "text": t} for i, t in enumerate(lines, 1)]}]


class TermsTest(unittest.TestCase):
    def test_terms_in_the_request_go_to_finance(self):
        d = checks.precheck(REQ, POLICY, [])
        self.assertEqual({t["label"] for t in d["terms"]}, {"Unused credits roll over", "Billing in arrears"})
        self.assertEqual(d["route"], ["Finance"])
        self.assertTrue(d["stacked"])

    def test_terms_only_on_the_call_are_flagged_as_missing(self):
        d = checks.precheck({**REQ, "requested_terms": ""}, POLICY,
                            call("We'd want to carry over any unused credits into next year.", "And we'd pay at the end of each year."))
        self.assertEqual(len(d["terms"]), 2)
        self.assertTrue(any("missing from the request" in f for f in d["flags"]))

    def test_a_term_the_buyer_dropped_is_not_routed(self):
        d = checks.precheck({**REQ, "requested_terms": "Price lock on renewals"}, POLICY, call("Forget the price lock, we don't need it."))
        self.assertEqual(d["route"], [])
        self.assertTrue(any("appears to have dropped" in f for f in d["flags"]))

    def test_legal_terms_go_to_legal(self):
        d = checks.precheck({**REQ, "requested_terms": "Uncapped liability"}, POLICY, [])
        self.assertEqual(d["route"], ["Legal"])

    def test_standard_billing_is_not_flagged(self):
        d = checks.precheck({**REQ, "requested_terms": "Annual billing in advance"}, POLICY, [])
        self.assertFalse(d["terms"])

    def test_credits_into_next_year_is_not_a_slip(self):
        self.assertNotIn("slip_risk", checks.tag_text("We would want to carry over any unused credits into the next year."))
        self.assertIn("slip_risk", checks.tag_text("We may need to push this to next year."))


class DiscountTest(unittest.TestCase):
    def test_free_months_stack_on_the_discount(self):
        # 35% off plus 3 free months is 1 - 0.65 * 9/12 = 51.25% of the first year
        d = checks.precheck({"requested_discount": 35, "requested_terms": "3 free months", "reason_from_rep": ""}, POLICY, [])
        self.assertAlmostEqual(d["effective_discount"], 51.2, places=1)

    def test_inside_the_maximum_until_free_months_are_counted(self):
        d = checks.precheck({"requested_discount": 25, "requested_terms": "two free months", "reason_from_rep": ""}, POLICY, [])
        self.assertTrue(any("inside the 30% maximum" in f for f in d["flags"]))


class ClaimsTest(unittest.TestCase):
    def test_buyer_contradicts_competitor_claim(self):
        req = {"requested_discount": 20, "requested_terms": "", "reason_from_rep": "CompetitorX is competing."}
        d = checks.precheck(req, POLICY, call("We're not looking at anyone else."), ["CompetitorX"])
        self.assertEqual(d["claims"][0]["status"], "contradicted")

    def test_claim_with_no_buyer_line_is_rep_only(self):
        req = {"requested_discount": 20, "requested_terms": "", "reason_from_rep": "Budget is approved."}
        d = checks.precheck(req, POLICY, call("Let's talk next week."))
        self.assertEqual(d["claims"][0]["status"], "rep_only")

    def test_no_calls_on_file_is_flagged(self):
        d = checks.precheck(REQ, POLICY, [])
        self.assertTrue(any("No call or email" in f for f in d["flags"]))


class RolloverTest(unittest.TestCase):
    COMMIT, USE = [150000, 300000, 450000], [90000, 180000, 260000]

    def test_no_limit_banks_370k_and_year_four_pays_nothing(self):
        rows = rollover.run(self.COMMIT, self.USE)
        self.assertEqual([r["banked"] for r in rows], [60000, 180000, 370000])
        self.assertEqual(rollover.renewal_bill(rows, 260000), 0)

    def test_a_cap_leaves_nothing_banked_past_the_contract(self):
        rows = rollover.run(self.COMMIT, self.USE, 0.25)
        self.assertEqual([r["banked"] for r in rows], [37500, 75000, 0])
        self.assertEqual(rollover.renewal_bill(rows, 260000), 260000)


class SampleTest(unittest.TestCase):
    def test_sample_report_runs_and_finds_the_hidden_term(self):
        text = agent.report(json.loads((HERE / "sample" / "deal.json").read_text()))
        self.assertIn("missing from the request: billing in arrears", text)
        self.assertIn("pays $0 with no limit", text)


if __name__ == "__main__":
    unittest.main()
