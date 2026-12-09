"""python3 -m unittest discover tests   (rules only, no model calls)"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import checks  # noqa: E402

CO = {"name": "T", "as_of": "2026-11-02", "quarter": "2026-Q4", "quarter_target": 500000.0}
REPS = [{"rep": "Rep 01", "quota": 800000.0}, {"rep": "Rep 02", "quota": 800000.0}]


def deal(status, amount, closed, rep="Rep 01", created="2026-06-01", close=""):
    return {"status": status, "amount": amount, "closed_date": closed, "rep": rep, "created_date": created,
            "close_date": close or closed}


DEALS = [deal("won", 100000.0, "2026-07-10"), deal("won", 300000.0, "2026-09-28", rep="Rep 02"),
         deal("lost", 50000.0, "2026-08-01"), deal("won", 999000.0, "2026-05-05"),
         deal("won", 60000.0, "2026-10-15"), deal("open", 220000.0, "", close="2026-12-01"),
         deal("open", 80000.0, "", close="2027-02-01")]


class QuarterTest(unittest.TestCase):
    def test_names(self):
        self.assertEqual(checks.quarter_of("2026-11-02"), "2026-Q4")
        self.assertEqual(checks.previous("2026-Q1"), "2025-Q4")
        self.assertEqual(checks.following("2026-Q4"), "2027-Q1")


class MetricsTest(unittest.TestCase):
    def setUp(self):
        self.m = checks.metrics(DEALS, REPS, CO, "2026-Q3")

    def test_the_quarter(self):
        self.assertEqual(self.m["bookings"], 400000.0)
        self.assertAlmostEqual(self.m["win_rate"], 2 / 3)
        self.assertEqual(self.m["avg_deal"], 200000.0)
        self.assertEqual(self.m["attainment"], 0.8)
        self.assertEqual(self.m["cycle_days"], (39 + 119) / 2)

    def test_other_quarters_stay_out(self):
        self.assertEqual(self.m["prev_bookings"], 999000.0)
        self.assertEqual(self.m["won"], 2)

    def test_the_quarter_ahead(self):
        self.assertEqual((self.m["next_closed"], self.m["next_pipeline"]), (60000.0, 220000.0))
        self.assertEqual(self.m["coverage"], 0.5)

    def test_reps_best_first(self):
        self.assertEqual([(r["rep"], r["attainment"]) for r in self.m["by_rep"]], [("Rep 02", 1.5), ("Rep 01", 0.5)])

    def test_a_rep_hired_after_the_quarter_is_left_out(self):
        reps = REPS + [{"rep": "Rep 03", "quota": 800000.0, "start_date": "2026-10-05"}]
        self.assertEqual(len(checks.metrics(DEALS, reps, CO, "2026-Q3")["by_rep"]), 2)

    def test_an_empty_quarter_has_no_ratios(self):
        m = checks.metrics([], [], {**CO, "quarter_target": 0}, "2026-Q3")
        self.assertEqual((m["win_rate"], m["avg_deal"], m["cycle_days"], m["attainment"], m["coverage"]), (None,) * 5)


class FillTest(unittest.TestCase):
    def test_fmt(self):
        self.assertEqual([checks.fmt(None, "money"), checks.fmt(1250000, "money"), checks.fmt(0.667, "pct"), checks.fmt(0, "money")],
                         ["n/a", "$1.25M", "67%", "$0"])

    def test_an_unknown_key_is_named(self):
        with self.assertRaises(KeyError) as e:
            checks.fill("{{nope}}", {})
        self.assertEqual(e.exception.args[0], "nope")

    def test_fill(self):
        self.assertEqual(checks.fill("a {{x}} b {{x}}", {"x": "1"}), "a 1 b 1")


class PackTest(unittest.TestCase):
    def test_an_empty_company_prints_na_not_a_crash(self):
        text = agent.pack({"company": {**CO, "quarter_target": 0}, "deals": [], "reps": []})
        self.assertIn("n/a", text)
        self.assertIn("No reps", text)
        self.assertTrue(text.splitlines()[-1].startswith("A person still decides:"))

    def test_the_sample_reports_the_last_full_quarter_with_nothing_unfilled(self):
        text = agent.pack(agent.loader.load_company())
        self.assertIn("2026-Q3 business review", text)
        self.assertNotIn("{{", text)


if __name__ == "__main__":
    unittest.main()
