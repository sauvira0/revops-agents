"""Pipeline hygiene: rules on open deals, no model.

Each check returns findings shaped {"deal_id", "rep", "amount", "rule", "detail"}. A finding is a
question to ask the rep, not a verdict on the deal.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date

DATES = ["created_date", "stage_entered_date", "last_activity_date", "close_date"]


def _day(text: str) -> date | None:
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return None


def _open(deals: list[dict]) -> list[dict]:
    return [d for d in deals if d.get("status") == "open"]


def _finding(d: dict, rule: str, detail: str) -> dict:
    return {"deal_id": d["deal_id"], "rep": d["rep"], "amount": d["amount"], "rule": rule, "detail": detail}


def bad_rows(deals: list[dict]) -> list[dict]:
    out = []
    for d in _open(deals):
        blank = [c for c in DATES if _day(d.get(c, "")) is None]
        if blank:
            out.append(_finding(d, "data problem", "no usable " + ", ".join(blank)))
    return out


def stale(deals: list[dict], as_of: str, days: int) -> list[dict]:
    out, today = [], _day(as_of)
    for d in _open(deals):
        last = _day(d.get("last_activity_date", ""))
        if last and (today - last).days > days:
            out.append(_finding(d, "stale", f"no activity for {(today - last).days} days"))
    return out


def stuck(deals: list[dict], as_of: str, limits: dict[str, int]) -> list[dict]:
    out, today = [], _day(as_of)
    for d in _open(deals):
        entered, limit = _day(d.get("stage_entered_date", "")), limits.get(d["stage"])
        if entered and limit is not None and (today - entered).days > limit:
            out.append(_finding(d, "stuck in stage", f"{(today - entered).days} days in {d['stage']}, limit {limit}"))
    return out


def pushed(deals: list[dict], max_pushes: int) -> list[dict]:
    return [_finding(d, "close date pushed", f"pushed {int(d['close_date_pushes'])} times")
            for d in _open(deals) if d.get("close_date_pushes", 0) >= max_pushes]


def past_due(deals: list[dict], as_of: str) -> list[dict]:
    out, today = [], _day(as_of)
    for d in _open(deals):
        close = _day(d.get("close_date", ""))
        if close and close < today:
            out.append(_finding(d, "close date in the past", f"was due {d['close_date']}"))
    return out


def gate_gaps(deals: list[dict], gates: dict[str, list[str]]) -> list[dict]:
    out = []
    for d in _open(deals):
        blank = [f for f in gates.get(d["stage"], []) if not str(d.get(f, "")).strip()]
        if blank:
            out.append(_finding(d, "stage gate", f"in {d['stage']} with no " + ", ".join(f.replace("_", " ") for f in blank)))
    return out


def run_all(deals: list[dict], company: dict) -> list[dict]:
    p, as_of = company["policy"], company["as_of"]
    return (bad_rows(deals) + past_due(deals, as_of) + gate_gaps(deals, p["stage_gates"])
            + stale(deals, as_of, p["stale_days"]) + pushed(deals, p["max_pushes"])
            + stuck(deals, as_of, p["stage_days_limit"]))


def by_rep(deals: list[dict], findings: list[dict]) -> list[dict]:
    """A deal with two problems counts its dollars once."""
    flagged = {f["deal_id"] for f in findings}
    total, bad = defaultdict(float), defaultdict(float)
    for d in _open(deals):
        total[d["rep"]] += d["amount"]
        if d["deal_id"] in flagged:
            bad[d["rep"]] += d["amount"]
    rows = [{"rep": rep, "open_amount": total[rep], "flagged_amount": bad[rep],
             "share": bad[rep] / total[rep] if total[rep] else None} for rep in total]
    return sorted(rows, key=lambda r: (-(r["share"] or 0), r["rep"]))
