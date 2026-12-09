"""Forecast Analyst: where the quarter is likely to land. Rules only, no model.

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


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x * 100:.0f}%"


def quarter_start(quarter: str) -> str:
    year, q = quarter.split("-Q")
    return f"{year}-{(int(q) - 1) * 3 + 1:02d}-01"


def report(c: dict) -> str:
    co = c["company"]
    quarter, target = co["quarter"], co["quarter_target"]
    start, end = quarter_start(quarter), co["quarter_end"]
    closed = sum(d["amount"] for d in c["deals"] if d["status"] == "won" and start <= d["closed_date"] <= end)
    open_deals = [d for d in c["deals"] if d["status"] == "open" and d["close_date"] and d["close_date"] <= end]
    rates = checks.stage_rates(c["history"], int(quarter[-1]))
    index = checks.season_index(c["history"], int(quarter[-1]))

    out = [f"{co['name']}  forecast for {quarter}, as of {co['as_of']}", ""]
    out.append(f"Target {money(target) if target else 'n/a'}   Closed so far {money(closed)}")
    if not open_deals:
        out += ["", "No open deals close this quarter, so the forecast is what has closed.", "",
                "A person still decides: the number to call."]
        return "\n".join(out)

    s = checks.summary(checks.simulate(open_deals, rates), closed, target)
    pipeline = sum(d["amount"] for d in open_deals)
    commit = sum(d["amount"] for d in open_deals if d["forecast_category"] == "Commit")
    out.append(f"Open pipeline closing this quarter: {money(pipeline)} in {len(open_deals)} deals")
    out.append("")
    out.append("Where the quarter lands in 10,000 runs:")
    out.append(f"  low (1 run in 10 is worse)    {money(s['low'])}")
    out.append(f"  middle                        {money(s['mid'])}")
    out.append(f"  high (1 run in 10 is better)  {money(s['high'])}")
    if target:
        out.append(f"  chance of reaching target     {pct(s['chance_of_target'])}")
        side = "short of" if s["gap"] > 0 else "over"
        out.append(f"  the middle is {money(abs(s['gap']))} {side} target")
    else:
        out.append("  chance of reaching target     n/a (no target set)")
    out.append("")
    out.append(f"The reps' own call: closed plus Commit is {money(closed + commit)}.")
    out.append("")
    out.append(f"Win rates used (history, times {index:.2f} for this quarter of the year):")
    for stage in co["stages"]:
        if stage in rates:
            out.append(f"  {stage:<12} {pct(rates[stage])}")
    out.append("")
    out.append("Commit against what each rep's stages support:")
    out.append("  rep      commit    middle    high")
    flagged = []
    for r in checks.by_rep(open_deals, rates):
        mark = "  <- commit is above the high case" if r["flag"] else ""
        out.append(f"  {r['rep']:<7} {money(r['commit']):>7}   {money(r['mid']):>7}  {money(r['high']):>7}{mark}")
        if r["flag"]:
            flagged.append(r["rep"])
    skipped = checks.problems(open_deals, rates)
    if skipped:
        out += ["", "Data problems:"] + [f"  ! {p}" for p in skipped]
    out.append("")
    out.append("What this does not know: anything about a single deal, and pipeline not yet created.")
    out.append("")
    who = f", starting with {', '.join(flagged)}" if flagged else ""
    out.append(f"A person still decides: the number to call, and which deals to inspect first{who}.")
    return "\n".join(out)


if __name__ == "__main__":
    print(report(loader.load_company(sys.argv[1] if len(sys.argv) > 1 else None)))
