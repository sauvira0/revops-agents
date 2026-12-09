"""python3 -m unittest discover tests"""
import sys
import tempfile
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import loader  # noqa: E402
import make_company  # noqa: E402

FILES = ["deals.csv", "reps.csv", "accounts.csv", "history.csv"]


def days(a: str, b: str) -> int:
    return (date.fromisoformat(a) - date.fromisoformat(b)).days


class LoaderTest(unittest.TestCase):
    def test_a_missing_column_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "deals.csv"
            p.write_text("deal_id,rep\nD1,Rep 01\n")
            with self.assertRaises(SystemExit) as e:
                loader.load_csv(p, ["deal_id", "amount"])
            self.assertIn("deals.csv: missing column amount", str(e.exception))

    def test_a_missing_file_is_named(self):
        with self.assertRaises(SystemExit) as e:
            loader.load_csv(Path("/nowhere/reps.csv"), ["rep"])
        self.assertIn("reps.csv", str(e.exception))

    def test_company_loads_with_numbers(self):
        c = loader.load_company()
        self.assertEqual(set(c), {"company", "deals", "reps", "accounts", "history"})
        self.assertIsInstance(c["deals"][0]["amount"], float)
        self.assertIsInstance(c["reps"][0]["quota"], float)


class SampleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = loader.load_company()
        cls.as_of = cls.c["company"]["as_of"]
        cls.open = [d for d in cls.c["deals"] if d["status"] == "open"]

    def test_the_files_on_disk_are_what_the_script_writes(self):
        before = {f: (HERE / f).read_bytes() for f in FILES}
        make_company.main()
        self.assertEqual(before, {f: (HERE / f).read_bytes() for f in FILES})

    def test_planted_pipeline_problems(self):
        self.assertEqual(sum(days(self.as_of, d["last_activity_date"]) > 14 for d in self.open), 8)
        self.assertEqual(sum(d["close_date"] < self.as_of for d in self.open), 3)
        self.assertEqual(sum(d["close_date_pushes"] >= 2 for d in self.open), 5)
        self.assertEqual(sum(not d["economic_buyer"] for d in self.open), 6)

    def test_one_rep_commits_early_stage_deals(self):
        early = [d for d in self.open if d["forecast_category"] == "Commit" and d["stage"] in ("Discovery", "Evaluation")]
        self.assertTrue(early)
        self.assertEqual({d["rep"] for d in early}, {"Rep 04"})

    def test_quota_cover_is_below_the_policy(self):
        cover = sum(r["quota"] for r in self.c["reps"]) / self.c["company"]["year_target_next"]
        self.assertLess(cover, self.c["company"]["policy"]["cover_min"])

    def test_territories_are_out_of_balance(self):
        potential = defaultdict(float)
        for a in self.c["accounts"]:
            potential[a["territory"]] += a["potential"]
        mean = sum(potential.values()) / len(potential)
        self.assertGreater(potential["East"] / mean, 1.4)
        self.assertLess(potential["EMEA"] / mean, 0.7)

    def test_pricing_has_both_kinds_of_account(self):
        price = self.c["company"]["unit_price"]
        change = [a["monthly_units"] * price / (a["seats"] * a["seat_price"]) - 1 for a in self.c["accounts"]]
        self.assertEqual(sum(c < -0.4 for c in change), 6)
        self.assertEqual(sum(c > 0.25 for c in change), 5)

    def test_fourth_quarter_converts_better_in_the_history(self):
        def rate(rows):
            return sum(r["won"] for r in rows) / sum(r["deals"] for r in rows)
        h = self.c["history"]
        self.assertGreater(rate([r for r in h if r["quarter"].endswith("Q4")]), rate(h))


if __name__ == "__main__":
    unittest.main()
