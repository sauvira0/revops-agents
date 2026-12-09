"""The quarter's numbers, from the deal and rep files. Arithmetic only, no model."""

from __future__ import annotations

import re
from datetime import date
from statistics import median


def quarter_of(day: str) -> str:
    return f"{day[:4]}-Q{(int(day[5:7]) - 1) // 3 + 1}"


def previous(quarter: str) -> str:
    year, q = int(quarter[:4]), int(quarter[-1])
    return f"{year - 1}-Q4" if q == 1 else f"{year}-Q{q - 1}"


def following(quarter: str) -> str:
    year, q = int(quarter[:4]), int(quarter[-1])
    return f"{year + 1}-Q1" if q == 4 else f"{year}-Q{q + 1}"


def _ratio(a: float, b: float) -> float | None:
    return a / b if b else None


def _in(day: str, quarter: str) -> bool:
    return bool(day) and len(day) >= 7 and quarter_of(day) == quarter


def _core(deals: list[dict], quarter: str) -> dict:
    won = [d for d in deals if d["status"] == "won" and _in(d["closed_date"], quarter)]
    lost = [d for d in deals if d["status"] == "lost" and _in(d["closed_date"], quarter)]
    bookings = sum(d["amount"] for d in won)
    cycles = []
    for d in won:
        try:
            cycles.append((date.fromisoformat(d["closed_date"]) - date.fromisoformat(d["created_date"])).days)
        except ValueError:
            pass
    return {"bookings": bookings, "won": len(won), "lost": len(lost),
            "win_rate": _ratio(len(won), len(won) + len(lost)), "avg_deal": _ratio(bookings, len(won)),
            "cycle_days": median(cycles) if cycles else None}


def metrics(deals: list[dict], reps: list[dict], company: dict, quarter: str) -> dict:
    """Targets and quotas are taken as the same every quarter: quarter_target, and annual quota over four."""
    m = _core(deals, quarter)
    target = company.get("quarter_target", 0)
    m.update({"quarter": quarter, "target": target, "attainment": _ratio(m["bookings"], target)})
    prev = previous(quarter)
    m["prev_quarter"] = prev
    m.update({f"prev_{k}": v for k, v in _core(deals, prev).items()})

    nxt = following(quarter)
    closed = sum(d["amount"] for d in deals if d["status"] == "won" and _in(d["closed_date"], nxt))
    pipeline = sum(d["amount"] for d in deals if d["status"] == "open" and _in(d["close_date"], nxt))
    left = target - closed
    m.update({"next_quarter": nxt, "next_closed": closed, "next_pipeline": pipeline,
              "coverage": pipeline / left if left > 0 else None})

    by_rep = []
    for r in reps:
        if r.get("start_date") and quarter_of(r["start_date"]) > quarter:
            continue  # not hired yet
        booked = sum(d["amount"] for d in deals if d["status"] == "won" and d["rep"] == r["rep"] and _in(d["closed_date"], quarter))
        quota = r["quota"] / 4
        by_rep.append({"rep": r["rep"], "bookings": booked, "quota": quota, "attainment": _ratio(booked, quota)})
    m["by_rep"] = sorted(by_rep, key=lambda r: (-(r["attainment"] or 0), r["rep"]))
    return m


def fmt(value, kind: str) -> str:
    if value is None:
        return "n/a"
    if kind == "money":
        if value == 0:
            return "$0"
        return f"${value / 1e6:,.2f}M" if abs(value) >= 1e6 else f"${value / 1000:,.0f}K"
    if kind == "pct":
        return f"{value * 100:.0f}%"
    if kind == "days":
        return f"{value:.0f}"
    if kind == "times":
        return f"{value:.1f} times"
    return f"{value:,.0f}"


def fill(template: str, m: dict) -> str:
    def swap(match):
        key = match.group(1)
        if key not in m:
            raise KeyError(key)
        return str(m[key])
    return re.sub(r"\{\{(\w+)\}\}", swap, template)
