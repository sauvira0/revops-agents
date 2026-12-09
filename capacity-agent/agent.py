"""Territory and Capacity Planner: can this team hit next year's number. Rules only, no model.

    python3 agent.py                  # the invented company in ../company
    python3 agent.py path/to/folder   # your own files, same columns
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "company"))

import checks  # noqa: E402
import loader  # noqa: E402


def money(x: float) -> str:
    if x == 0:
        return "$0"
    return f"${x / 1e6:,.2f}M" if abs(x) >= 1e6 else f"${x / 1000:,.0f}K"


def report(c: dict) -> str:
    co, reps, p = c["company"], c["reps"], c["company"]["policy"]
    year = int(co["as_of"][:4]) + 1
    target, ramp, att = co["year_target_next"], co["ramp"], p["expected_attainment"]
    out = [f"{co['name']}  capacity for {year}, as of {co['as_of']}", ""]
    if not reps:
        out += ["No reps in the file.", "", "A person still decides: the hiring plan."]
        return "\n".join(out)

    plan = checks.plan(reps, year, target, ramp, att)
    out.append(f"Target {money(target) if target else 'n/a'}   Reps {len(reps)}   Quota assigned {money(plan['total_quota'])}")
    out.append("")
    out.append(f"What the team can be expected to book (ramp counted, {att * 100:.0f}% of quota on average):")
    out.append(f"  quota after ramp   {money(sum(r['ramped'] for r in plan['rows']))}")
    out.append(f"  expected bookings  {money(plan['expected'])}")
    if target:
        gap = plan["gap"]
        out.append(f"  against target     {money(abs(gap))} {'short' if gap > 0 else 'over'}")
    ramping = [r for r in plan["rows"] if r["ramped"] < r["quota"]]
    if ramping:
        out.append("")
        out.append("Still ramping next year:")
        for r in ramping:
            out.append(f"  {r['rep']}  started {r['start_date']}  carries {money(r['ramped'])} of {money(r['quota'])}")
    out.append("")
    if plan["cover"] is None:
        out.append("Quota cover: n/a (no target set)")
    else:
        lo, hi = p["cover_min"], p["cover_max"]
        verdict = "inside" if lo <= plan["cover"] <= hi else ("below" if plan["cover"] < lo else "above")
        out.append(f"Quota cover: {plan['cover']:.2f} times target, {verdict} the {lo:g} to {hi:g} policy")
    if target and plan["gap"] > 0:
        quota = sum(r["quota"] for r in reps) / len(reps)
        out.append("")
        out.append(f"Hires to close the gap, at the average quota of {money(quota)}:")
        for q in (1, 2, 3):
            n = checks.hires_needed(plan["gap"], quota, ramp, att, f"{year}-Q{q}", year)
            out.append(f"  starting in Q{q}: {'cannot be closed by hiring' if n is None else n}")
    rows = checks.balance(c["accounts"], reps, p["territory_band"])
    out.append("")
    out.append(f"Territories (flag when more than {p['territory_band'] * 100:.0f}% from the average potential per rep):")
    out.append("  territory  reps  potential  per rep  vs average")
    for r in rows:
        each = "n/a" if r["potential_per_rep"] is None else money(r["potential_per_rep"])
        vs = "n/a" if r["vs_mean"] is None else f"{r['vs_mean']:.2f}"
        out.append(f"  {r['territory']:<9} {r['reps']:>4}  {money(r['potential']):>9}  {each:>7}  {vs:>10}{'  <-' if r['flag'] else ''}")
    out.append("")
    out.append("A person still decides: the hiring plan, the quotas, and which accounts move.")
    return "\n".join(out)


if __name__ == "__main__":
    print(report(loader.load_company(sys.argv[1] if len(sys.argv) > 1 else None)))
