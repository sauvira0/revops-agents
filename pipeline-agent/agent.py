"""Pipeline Hygiene: which open deals need a question asked. Rules only, no model.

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

SHOW = 10
ORDER = ["data problem", "close date in the past", "stage gate", "stale", "close date pushed", "stuck in stage"]


def money(x: float) -> str:
    if x == 0:
        return "$0"
    return f"${x / 1e6:,.2f}M" if abs(x) >= 1e6 else f"${x / 1000:,.0f}K"


def report(c: dict) -> str:
    co, deals = c["company"], c["deals"]
    open_deals = [d for d in deals if d["status"] == "open"]
    out = [f"{co['name']}  pipeline check, as of {co['as_of']}", ""]
    if not open_deals:
        out += ["No open deals to check.", "", "A person still decides: whether that is right."]
        return "\n".join(out)

    findings = checks.run_all(deals, co)
    rows = checks.by_rep(deals, findings)
    total = sum(r["open_amount"] for r in rows)
    bad = sum(r["flagged_amount"] for r in rows)
    count = len({f["deal_id"] for f in findings})
    share = f"{bad / total * 100:.0f}%" if total else "n/a"
    out.append(f"Open pipeline: {money(total)} in {len(open_deals)} deals")
    out.append(f"With at least one flag: {money(bad)} in {count} deals ({share} of the dollars)")
    out.append("")
    out.append("By rep, worst first:")
    out.append("  rep       open   flagged  share")
    for r in rows:
        s = "n/a" if r["share"] is None else f"{r['share'] * 100:.0f}%"
        out.append(f"  {r['rep']:<7} {money(r['open_amount']):>6}   {money(r['flagged_amount']):>6}  {s:>5}")
    for rule in ORDER:
        hits = sorted((f for f in findings if f["rule"] == rule), key=lambda f: -f["amount"])
        if not hits:
            continue
        out.append("")
        out.append(f"{rule.capitalize()}: {len(hits)} deals, {money(sum(f['amount'] for f in hits))}")
        for f in hits[:SHOW]:
            out.append(f"  {f['deal_id']}  {f['rep']}  {money(f['amount']):>6}  {f['detail']}")
        if len(hits) > SHOW:
            out.append(f"  and {len(hits) - SHOW} more")
    out.append("")
    out.append("A person still decides: which deals to close out, and which rules to change.")
    return "\n".join(out)


if __name__ == "__main__":
    print(report(loader.load_company(sys.argv[1] if len(sys.argv) > 1 else None)))
