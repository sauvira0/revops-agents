"""Deal desk first pass: rules only, no model.

    python3 agent.py                 # the invented sample deal
    python3 agent.py my_deal.json    # your own, in the same shape as sample/deal.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import checks
import rollover

HERE = Path(__file__).parent


def money(x: float) -> str:
    return "$0" if x == 0 else f"${x / 1000:,.0f}K"


def report(deal: dict) -> str:
    req, out = deal["request"], []
    r = checks.precheck(req, deal["policy"], deal.get("transcripts", []), deal.get("competitors", []),
                        (deal.get("usage") or {}).get("commit"))
    out.append(f"{req['request_id']}  {req['account_name']}  ({req['segment']})")
    out.append("")
    out.append(f"What the deal gives away: {r['effective_discount']:g}% effective in the first year, against a {req['requested_discount']:g}% headline")
    if r["effective_term"] is not None:
        basis = "weighted by what they buy each year" if deal.get("usage") else "if every year is the same price"
        out.append(f"                          {r['effective_term']:g}% over the {r['term_years']}-year term, {basis}")
    for p in r["parts"]:
        out.append(f"  - {p['label']}: {p['detail']}")

    u = deal.get("usage")
    if u:
        open_rows = rollover.run(u["commit"], u["use"])
        capped = rollover.run(u["commit"], u["use"], u["capped_share"])
        last_use = u["use"][-1]
        out.append("")
        out.append("Rollover, if use stays where it is:")
        out.append("  year  bought   used    banked (no limit)  banked (capped)")
        for a, b in zip(open_rows, capped):
            out.append(f"  {a['year']:>4}  {money(a['bought']):>6}  {money(a['used']):>6}  {money(a['banked']):>17}  {money(b['banked']):>15}")
        out.append(f"  The year after the contract, at {money(last_use)} of use: pays {money(rollover.renewal_bill(open_rows, last_use))} with no limit, "
                   f"{money(rollover.renewal_bill(capped, last_use))} with a {u['capped_share']:.0%} cap.")

    out.append("")
    out.append("Send now, at the same time: " + (", ".join(r["route"]) if r["route"] else "deal desk only"))
    for t in r["terms"]:
        where = "in the request" if t["in_request"] else "NOT in the request"
        quote = f'  Buyer, {t["quote"]["date"]}: "{t["quote"]["text"]}"' if t["quote"] else ""
        out.append(f"  - {t['label']} -> {t['owner']} ({where}){quote}")

    out.append("")
    out.append("The rep's claims against the buyer's words:")
    for c in r["claims"]:
        quote = f' "{c["quote"]["text"]}"' if c["quote"] else ""
        out.append(f"  - {c['claim']}: {c['status'].replace('_', ' ')}{quote}")

    out.append("")
    out.append("Flags:")
    out.extend(f"  ! {f}" for f in r["flags"])
    out.append("")
    out.append("A person still decides: approve, restructure or escalate, and what to ask for in return.")
    return "\n".join(out)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "sample" / "deal.json"
    print(report(json.loads(path.read_text())))
