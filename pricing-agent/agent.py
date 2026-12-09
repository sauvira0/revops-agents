"""Pricing Analyst: what a move from seat price to consumption price does. Rules only, no model.

    python3 agent.py                  # the invented company in ../company
    python3 agent.py path/to/folder   # your own files, same columns
    python3 agent.py --quote 250000   # a year's price at 250,000 units a month
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "company"))

import checks  # noqa: E402
import loader  # noqa: E402

SHOW = 10


def money(x: float) -> str:
    if x == 0:
        return "$0"
    return f"${x / 1e6:,.2f}M" if abs(x) >= 1e6 else f"${x / 1000:,.0f}K"


def delta(new: float, old: float) -> str:
    return "n/a" if not old else f"{(new / old - 1) * 100:+.1f}%"


def report(c: dict) -> str:
    co, p = c["company"], c["company"]["policy"]
    price = co["unit_price"]
    out = [f"{co['name']}  seat price against ${price:g} a unit, as of {co['as_of']}", ""]
    if not c["accounts"]:
        out += ["No accounts in the file.", "", "A person still decides: the unit price."]
        return "\n".join(out)

    f = checks.portfolio(c["accounts"], price, p)
    out.append(f"Revenue a year across {len(c['accounts'])} accounts:")
    out.append(f"  today, on seats            {money(f['arr_now'])}")
    out.append(f"  if every account moved     {money(f['arr_if_all_moved'])}  ({delta(f['arr_if_all_moved'], f['arr_now'])})")
    out.append(f"  if the rules are followed  {money(f['arr_if_rules_followed'])}  ({delta(f['arr_if_rules_followed'], f['arr_now'])})")
    out.append("")
    out.append(f"The rules: new accounts move. Existing accounts move when the bill changes by {p['price_band'] * 100:.0f}% or less.")
    out.append("Above that a person decides. Below that the account holds until the use problem is worked.")
    out.append("")
    out.append("  " + "   ".join(f"{name}: {n}" for name, n in f["counts"].items()))
    for call, title in (("hold", "Hold (would pay much less)"), ("case by case", "Case by case (would pay much more)"),
                        ("cannot compare", "Cannot compare")):
        rows = sorted((r for r in f["rows"] if r["verdict"] == call), key=lambda r: -r["seat_bill"])
        if not rows:
            continue
        out.append("")
        out.append(f"{title}:")
        for r in rows[:SHOW]:
            bills = f"{money(r['seat_bill']):>6} -> {money(r['use_bill']):>6}" if r["use_bill"] is not None else f"{money(r['seat_bill']):>6}"
            out.append(f"  {r['account']}  {bills}  {r['reason']}")
        if len(rows) > SHOW:
            out.append(f"  and {len(rows) - SHOW} more")
    out.append("")
    out.append("A person still decides: the unit price, the rules, and each case-by-case account.")
    return "\n".join(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--quote"]:
        co = loader.load_company(args[2] if len(args) > 2 else None)["company"]
        units = float(args[1])
        print(f"{units:,.0f} units a month at ${co['unit_price']:g} a unit: {money(checks.quote(units, co['unit_price']))} a year")
    else:
        print(report(loader.load_company(args[0] if args else None)))
