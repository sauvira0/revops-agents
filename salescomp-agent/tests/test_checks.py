import copy
import csv
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import agent      # noqa: E402
import checks     # noqa: E402
import gaming     # noqa: E402


def component(**changes):
    base = {
        "name": "New ARR", "weight": 1.0, "quota_share": 1.0,
        "filter": {}, "amount_field": "arr",
        "pays_for": "Closing new recurring revenue.",
        "definition": {"text": "ARR on a closed order.", "fields": ["type", "arr"]},
        "eligibility": [], "accelerators": [], "cap_multiple": None, "deal_multipliers": [],
        "data_source": {"system": "CRM", "exists_today": True},
        "crediting": {"who": "Owner", "when": "Close", "split": "100%"},
        "reported_in": "Statement",
    }
    base.update(changes)
    return base


def plan(components=None, **changes):
    base = {"name": "Test plan", "target_incentive": 100_000, "company_number": 1_000_000,
            "threshold": 0.5, "excellence": 1.5, "other_roles_rate": 0.0,
            "large_deal_provision": "Deals over 5x average go to review.",
            "components": components or [component()], "spiffs": []}
    base.update(changes)
    return base


def deal(deal_id, arr, rep="A", date="2026-01-01", **extra):
    row = {"deal_id": deal_id, "rep": rep, "close_date": date, "type": "new",
           "arr": arr, "services": 0, "term_years": 1, "customer_is_new": "yes"}
    row.update(extra)
    return row


REP = [{"rep": "A", "quota_last_year": 1_000_000, "paid_last_year": 100_000, "quota_new": 1_000_000}]


def statuses(findings):
    return [f["status"] for f in findings]


class Curve(unittest.TestCase):
    def test_pays_in_line_up_to_quota(self):
        self.assertAlmostEqual(checks.curve(component(), 0.5), 0.5)

    def test_accelerator_applies_only_above_quota(self):
        c = component(accelerators=[{"above": 1.0, "multiplier": 1.5}])
        self.assertAlmostEqual(checks.curve(c, 1.5), 1.75)

    def test_cap_stops_pay(self):
        c = component(accelerators=[{"above": 1.0, "multiplier": 1.5}], cap_multiple=1.75)
        self.assertAlmostEqual(checks.curve(c, 3.0), 1.75)
        self.assertAlmostEqual(checks.cap_binds_at(c), 1.5)


class Stacking(unittest.TestCase):
    def test_webinar_example_comes_to_21_75_percent(self):
        """$200K deal: 10% base, 1.5x accelerator, 1.25x multi-year, 3% SPIFF."""
        c = component(accelerators=[{"above": 1.0, "multiplier": 1.5}],
                      deal_multipliers=[{"name": "Multi-year", "field": "term_years",
                                         "min": 2, "multiplier": 1.25}])
        p = plan([c], spiffs=[{"name": "SPIFF", "filter": {}, "amount_field": "arr", "rate": 0.03}])
        deals = [deal("D1", 1_000_000, date="2026-01-01"),      # takes the rep to quota
                 deal("D2", 200_000, date="2026-02-01", term_years=3)]
        run = checks.pay_out(p, REP, deals)
        second = [d for d in run["deals"] if d["deal_id"] == "D2"][0]
        self.assertAlmostEqual(second["rep_pay"], 43_500)
        self.assertAlmostEqual(second["rate"], 0.2175)

    def test_stack_over_ceiling_fails_and_other_roles_count(self):
        p = plan(other_roles_rate=0.12)             # 10% rep + 12% others = 22%
        run = checks.pay_out(p, REP, [deal("D1", 100_000)])
        found = checks.test_cost(p, REP, run)
        self.assertIn("fail", statuses(found))

    def test_missing_large_deal_provision_fails(self):
        p = plan(large_deal_provision="")
        run = checks.pay_out(p, REP, [deal("D1", 100_000)])
        self.assertTrue(any("large-deal" in f["text"] and f["status"] == "fail"
                            for f in checks.test_cost(p, REP, run)))


class SixtySeconds(unittest.TestCase):
    def test_three_measures_at_fifteen_percent_or_more_pass(self):
        p = plan([component(name="a", weight=0.5), component(name="b", weight=0.35),
                  component(name="c", weight=0.15)])
        self.assertEqual(statuses(checks.test_sixty_seconds(p)), ["pass"])

    def test_small_weight_fails(self):
        p = plan([component(name="a", weight=0.9), component(name="b", weight=0.1)])
        self.assertIn("fail", statuses(checks.test_sixty_seconds(p)))

    def test_four_measures_warn_six_fail(self):
        four = plan([component(name=str(i), weight=0.25) for i in range(4)])
        self.assertEqual(statuses(checks.test_sixty_seconds(four)), ["warn"])
        six = plan([component(name=str(i), weight=1 / 6) for i in range(6)])
        self.assertEqual(statuses(checks.test_sixty_seconds(six)), ["fail"])


class Behavior(unittest.TestCase):
    def test_single_field_definition_warns(self):
        p = plan([component(definition={"text": "x", "fields": ["customer_is_new"]})])
        run = checks.pay_out(p, REP, [])
        self.assertEqual(statuses(checks.test_behavior(p, run)), ["warn"])

    def test_two_sentences_fail(self):
        p = plan([component(pays_for="Closing deals. Also renewals.")])
        run = checks.pay_out(p, REP, [])
        self.assertIn("fail", statuses(checks.test_behavior(p, run)))

    def test_cap_a_rep_reaches_fails_and_names_the_date(self):
        p = plan([component(cap_multiple=1.0)])
        run = checks.pay_out(p, REP, [deal("D1", 1_200_000, date="2026-03-05")])
        found = checks.test_behavior(p, run)
        self.assertEqual(statuses(found), ["fail"])
        self.assertIn("2026-03-05", found[0]["text"])

    def test_a_cap_out_of_reach_does_not_crash(self):
        p = plan([component(cap_multiple=1.75)])   # no accelerator, so pay stops at 1x
        found = checks.test_behavior(p, checks.pay_out(p, REP, [deal("D1", 2_000_000)]))
        self.assertTrue(any(f["status"] == "pass" and "does not get there" in f["text"] for f in found))

    def test_a_rep_who_hits_one_cap_is_not_counted_on_another(self):
        p = plan([component(name="Low cap", cap_multiple=1.0),
                  component(name="High cap", accelerators=[{"above": 1.0, "multiplier": 1.5}], cap_multiple=9)])
        found = checks.test_behavior(p, checks.pay_out(p, REP, [deal("D1", 1_200_000)]))
        text = {name: f for f in found for name in ("Low cap", "High cap") if f["text"].startswith(name + ": the cap")}
        self.assertEqual((text["Low cap"]["status"], text["High cap"]["status"]), ("fail", "pass"))

    def test_no_reps_or_no_quota_stops_with_a_reason(self):
        with self.assertRaises(SystemExit) as e:
            checks.run_all(plan([component()]), [], [])
        self.assertIn("no reps", str(e.exception))
        with self.assertRaises(SystemExit) as e:
            checks.run_all(plan([component()]), [{**REP[0], "quota_new": "0"}], [])
        self.assertIn("A", str(e.exception))

    def test_money_with_a_sign_and_commas(self):
        self.assertEqual(checks.amount({"arr": "$1,200"}, "arr"), 1200)
        with self.assertRaises(SystemExit) as e:
            checks.amount({"deal_id": "D9", "arr": "TBD"}, "arr")
        self.assertIn("D9", str(e.exception))

    def test_capped_rep_earns_nothing_on_the_next_deal(self):
        p = plan([component(cap_multiple=1.0)])
        run = checks.pay_out(p, REP, [deal("D1", 1_000_000, date="2026-01-01"),
                                      deal("D2", 300_000, date="2026-02-01")])
        self.assertAlmostEqual(run["deals"][1]["rep_pay"], 0)


class Quota(unittest.TestCase):
    def reps(self, attainments):
        reps = [{"rep": f"R{i}", "quota_last_year": 100, "paid_last_year": 0, "quota_new": 100}
                for i, _ in enumerate(attainments)]
        deals = [deal(f"D{i}", a * 100, rep=f"R{i}") for i, a in enumerate(attainments)]
        return reps, deals

    def test_healthy_distribution_passes(self):
        att = [0.4, 0.6, 0.8, 0.9, 1.0, 1.05, 1.1, 1.2, 1.3, 1.6]
        reps, deals = self.reps(att)
        p = plan([component(accelerators=[{"above": 1.0, "multiplier": 2.5}])],
                 target_incentive=100, company_number=970)
        found = checks.test_quota(p, reps, checks.pay_out(p, reps, deals))
        self.assertEqual(statuses(found), ["pass"] * 5)

    def test_few_reps_at_quota_and_heavy_over_assignment_fail(self):
        att = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.1]
        reps, deals = self.reps(att)
        p = plan(target_incentive=100, company_number=800)
        found = checks.test_quota(p, reps, checks.pay_out(p, reps, deals))
        self.assertEqual(found[1]["status"], "fail")      # 10% at quota
        self.assertEqual(found[4]["status"], "fail")      # 25% over-assigned


class Build(unittest.TestCase):
    def test_complete_piece_passes(self):
        self.assertEqual(statuses(checks.test_build(plan())), ["pass"])

    def test_missing_data_rule_and_report_each_fail(self):
        c = component(data_source={"system": "Go-live date", "exists_today": False},
                      crediting={"who": "Owner", "when": "", "split": ""}, reported_in="")
        self.assertEqual(statuses(checks.test_build(plan([c]))), ["fail", "fail", "fail"])


class Scoring(unittest.TestCase):
    def test_score_drops_two_per_fail_one_per_warn_and_stops_at_one(self):
        f = checks.finding
        self.assertEqual(checks.score([f("pass", ""), f("info", "")]), 5)
        self.assertEqual(checks.score([f("fail", ""), f("warn", "")]), 2)
        self.assertEqual(checks.score([f("fail", "")] * 4), 1)

    def test_clean_plan_scores_five_on_the_rule_only_tests(self):
        result = checks.run_all(plan(), REP, [deal("D1", 1_000_000)])
        by_name = {r["test"]: r["score"] for r in result["results"]}
        for name in ("60-second", "Behavior", "Cost", "Build"):
            self.assertEqual(by_name[name], 5, name)


class Gaming(unittest.TestCase):
    def test_parses_ideas_and_none_without_calling_a_model(self):
        replies = iter(["1. Mark an old customer as new\n2. Split one order in two", "NONE"])
        p = plan([component(name="a"), component(name="b")])
        ideas = gaming.ways_to_game(p, ask=lambda prompt: next(replies))
        self.assertEqual(ideas["a"], ["Mark an old customer as new", "Split one order in two"])
        self.assertEqual(ideas["b"], [])

    def test_prompt_carries_the_definition(self):
        seen = []
        gaming.ways_to_game(plan(), ask=lambda prompt: seen.append(prompt) or "NONE")
        self.assertIn("ARR on a closed order.", seen[0])


class Sample(unittest.TestCase):
    def test_sample_plan_runs_and_finds_its_planted_faults(self):
        folder = os.path.join(ROOT, "sample")
        with open(os.path.join(folder, "plan.json")) as f:
            sample = json.load(f)
        result = checks.run_all(sample, agent.read_csv(os.path.join(folder, "reps.csv")),
                                agent.read_csv(os.path.join(folder, "deals.csv")))
        text = agent.report(result, None, "skipped")
        self.assertIn("Services attach is 10%", text)
        self.assertIn("rests on one field (customer_is_new)", text)
        self.assertIn("No large-deal provision", text)
        self.assertIn("does not exist today", text)
        self.assertLess(result["lowest"], 3)


if __name__ == "__main__":
    unittest.main()
