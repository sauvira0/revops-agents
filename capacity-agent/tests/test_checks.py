"""python3 -m unittest discover tests   (rules only, no model calls)"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import checks  # noqa: E402

RAMP = [0, 0.25, 0.5, 0.75, 1.0]


def rep(start, quota=1000000.0, name="Rep 01", territory="East"):
    return {"rep": name, "start_date": start, "quota": quota, "territory": territory}


class RampTest(unittest.TestCase):
    def test_a_rep_starting_in_january_carries_three_eighths(self):
        self.assertEqual(checks.ramped_quota(rep("2027-01-01"), 2027, RAMP), 375000.0)

    def test_a_tenured_rep_carries_everything(self):
        self.assertEqual(checks.ramped_quota(rep("2024-05-01"), 2027, RAMP), 1000000.0)

    def test_a_rep_not_yet_started_carries_nothing(self):
        self.assertEqual(checks.ramp_share("2027-07-01", "2027-Q2", RAMP), 0.0)
        self.assertEqual(checks.ramped_quota(rep("2028-01-01"), 2027, RAMP), 0.0)

    def test_attainment_scales_capacity(self):
        self.assertEqual(checks.rep_capacity(rep("2024-01-01"), 2027, RAMP, 0.8), 800000.0)


class PlanTest(unittest.TestCase):
    def test_gap_and_cover(self):
        p = checks.plan([rep("2024-01-01"), rep("2027-01-01", name="Rep 02")], 2027, 2000000.0, RAMP, 0.8)
        self.assertEqual(p["total_quota"], 2000000.0)
        self.assertEqual(p["expected"], 1100000.0)
        self.assertEqual(p["gap"], 900000.0)
        self.assertEqual(p["cover"], 1.0)

    def test_no_target_has_no_cover(self):
        self.assertIsNone(checks.plan([rep("2024-01-01")], 2027, 0, RAMP, 0.8)["cover"])

    def test_no_gap_needs_no_hires(self):
        self.assertEqual(checks.hires_needed(-5.0, 1000000.0, RAMP, 0.8, "2027-Q1", 2027), 0)

    def test_later_hires_means_more_of_them(self):
        q1 = checks.hires_needed(900000.0, 1000000.0, RAMP, 0.8, "2027-Q1", 2027)
        q2 = checks.hires_needed(900000.0, 1000000.0, RAMP, 0.8, "2027-Q2", 2027)
        self.assertEqual(q1, 3)
        self.assertGreater(q2, q1)

    def test_hires_too_late_to_help(self):
        self.assertIsNone(checks.hires_needed(900000.0, 1000000.0, RAMP, 0.8, "2027-Q4", 2027))


class BalanceTest(unittest.TestCase):
    ACCOUNTS = [{"territory": "East", "potential": 160.0}, {"territory": "West", "potential": 110.0},
                {"territory": "South", "potential": 90.0}, {"territory": "North", "potential": 40.0}]
    REPS = [rep("2024-01-01", name=f"Rep {i}", territory=t) for i, t in enumerate(["East", "West", "South", "North"])]

    def test_only_far_from_average_is_flagged(self):
        rows = {r["territory"]: r for r in checks.balance(self.ACCOUNTS, self.REPS, 0.25)}
        self.assertTrue(rows["East"]["flag"])
        self.assertAlmostEqual(rows["East"]["vs_mean"], 1.6)
        self.assertFalse(rows["West"]["flag"])
        self.assertTrue(rows["North"]["flag"])

    def test_a_territory_with_no_rep_is_flagged(self):
        rows = {r["territory"]: r for r in checks.balance(self.ACCOUNTS, self.REPS[:3], 0.25)}
        self.assertIsNone(rows["North"]["potential_per_rep"])
        self.assertTrue(rows["North"]["flag"])

    def test_no_accounts_does_not_crash(self):
        self.assertTrue(all(r["flag"] for r in checks.balance([], self.REPS, 0.25)))


class ReportTest(unittest.TestCase):
    def test_no_reps_and_no_target(self):
        co = {"name": "T", "as_of": "2026-11-02", "year_target_next": 0, "ramp": RAMP,
              "policy": {"expected_attainment": 0.8, "cover_min": 1.1, "cover_max": 1.3, "territory_band": 0.25}}
        self.assertIn("No reps", agent.report({"company": co, "reps": [], "accounts": []}))
        text = agent.report({"company": co, "reps": [rep("2024-01-01")], "accounts": []})
        self.assertIn("n/a", text)
        self.assertTrue(text.splitlines()[-1].startswith("A person still decides:"))

    def test_the_sample_finds_what_was_planted(self):
        text = agent.report(agent.loader.load_company())
        self.assertIn("below the 1.1 to 1.3 policy", text)
        flagged = [line.split()[0] for line in text.splitlines() if line.endswith("<-")]
        self.assertEqual(flagged, ["EMEA", "East"])


if __name__ == "__main__":
    unittest.main()
