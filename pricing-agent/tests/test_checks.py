"""python3 -m unittest discover tests   (rules only, no model calls)"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import agent  # noqa: E402
import checks  # noqa: E402

POLICY = {"price_band": 0.10, "low_use_units_per_seat": 800}


def account(units=125000.0, seats=100.0, seat_price=50.0, is_new="no", name="A"):
    return {"account": name, "seats": seats, "seat_price": seat_price, "monthly_units": units, "is_new": is_new}


def call(a):
    return checks.verdict(a, checks.compare(a, 0.04), POLICY)


class CompareTest(unittest.TestCase):
    def test_parity(self):
        c = checks.compare(account(), 0.04)
        self.assertEqual((c["seat_bill"], c["use_bill"]), (60000.0, 60000.0))
        self.assertAlmostEqual(c["change"], 0.0)

    def test_nothing_to_compare(self):
        self.assertIsNone(checks.compare(account(seats=0.0), 0.04))
        self.assertIsNone(checks.compare(account(units=0.0), 0.04))

    def test_quote(self):
        self.assertEqual(checks.quote(250000, 0.04), 120000.0)


class VerdictTest(unittest.TestCase):
    def test_a_new_account_always_moves(self):
        self.assertEqual(call(account(units=10000.0, is_new="yes"))[0], "move")

    def test_inside_the_band_moves(self):
        self.assertEqual(call(account(units=131250.0))[0], "move")  # +5%

    def test_much_more_is_for_a_person(self):
        v, why = call(account(units=156250.0))
        self.assertEqual(v, "case by case")
        self.assertIn("25% more", why)

    def test_much_less_holds_and_names_low_use(self):
        v, why = call(account(units=75000.0))  # 750 a seat
        self.assertEqual(v, "hold")
        self.assertIn("40% less", why)
        self.assertIn("low use", why)

    def test_less_but_well_used_holds_without_the_warning(self):
        v, why = call(account(units=100000.0, seat_price=60.0))  # 1,000 a seat, bill -44%
        self.assertEqual(v, "hold")
        self.assertNotIn("low use", why)

    def test_no_seats(self):
        self.assertEqual(call(account(seats=0.0))[0], "cannot compare")


class PortfolioTest(unittest.TestCase):
    def test_only_moved_accounts_change_the_rules_total(self):
        accounts = [account(name="same", units=131250.0), account(name="more", units=156250.0),
                    account(name="less", units=75000.0), account(name="none", units=0.0)]
        f = checks.portfolio(accounts, 0.04, POLICY)
        self.assertEqual(f["arr_now"], 240000.0)
        self.assertEqual(f["arr_if_rules_followed"], 243000.0)
        self.assertEqual(f["arr_if_all_moved"], 63000.0 + 75000.0 + 36000.0 + 60000.0)
        self.assertEqual(f["counts"], {"move": 1, "case by case": 1, "hold": 1, "cannot compare": 1})


class ReportTest(unittest.TestCase):
    CO = {"name": "T", "as_of": "2026-11-02", "unit_price": 0.04, "policy": POLICY}

    def test_no_accounts(self):
        self.assertIn("No accounts", agent.report({"company": self.CO, "accounts": []}))

    def test_an_account_that_cannot_be_compared_is_listed(self):
        text = agent.report({"company": self.CO, "accounts": [account(seats=0.0)]})
        self.assertIn("Cannot compare", text)
        self.assertTrue(text.splitlines()[-1].startswith("A person still decides:"))

    def test_the_sample_finds_what_was_planted(self):
        c = agent.loader.load_company()
        counts = checks.portfolio(c["accounts"], c["company"]["unit_price"], c["company"]["policy"])["counts"]
        self.assertEqual((counts["hold"], counts["case by case"], counts["cannot compare"]), (6, 5, 0))


if __name__ == "__main__":
    unittest.main()
