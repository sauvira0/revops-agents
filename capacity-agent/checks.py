"""Capacity and territory checks: arithmetic only, no model.

Two questions before the year starts:
  - Can the team as it stands produce next year's target, once new reps' ramp is counted?
  - Is the potential spread evenly enough that every rep has a fair shot at quota?
"""

from __future__ import annotations

import math
from collections import defaultdict


def _index(quarter: str) -> int:
    year, q = quarter.split("-Q")
    return int(year) * 4 + int(q) - 1


def _quarter_of(day: str) -> str:
    return f"{day[:4]}-Q{(int(day[5:7]) - 1) // 3 + 1}"


def ramp_share(start_date: str, quarter: str, ramp: list[float]) -> float:
    """Share of a full quarter's quota a rep can carry. Tenure is counted in whole quarters."""
    tenure = _index(quarter) - _index(_quarter_of(start_date))
    if tenure < 0:
        return 0.0
    return ramp[tenure] if tenure < len(ramp) else 1.0


def ramped_quota(rep: dict, year: int, ramp: list[float]) -> float:
    return sum(rep["quota"] / 4 * ramp_share(rep["start_date"], f"{year}-Q{q}", ramp) for q in (1, 2, 3, 4))


def rep_capacity(rep: dict, year: int, ramp: list[float], attainment: float) -> float:
    return ramped_quota(rep, year, ramp) * attainment


def plan(reps: list[dict], year: int, target: float, ramp: list[float], attainment: float) -> dict:
    rows = [{"rep": r["rep"], "start_date": r["start_date"], "quota": r["quota"],
             "ramped": ramped_quota(r, year, ramp), "expected": rep_capacity(r, year, ramp, attainment)} for r in reps]
    total_quota = sum(r["quota"] for r in rows)
    expected = sum(r["expected"] for r in rows)
    return {"rows": rows, "total_quota": total_quota, "expected": expected, "gap": target - expected,
            "cover": total_quota / target if target else None}


def hires_needed(gap: float, quota: float, ramp: list[float], attainment: float, start_quarter: str, year: int) -> int | None:
    """Whole reps starting that quarter to close the gap inside the year. None if they cannot."""
    if gap <= 0:
        return 0
    year_s, q = start_quarter.split("-Q")
    hire = {"quota": quota, "start_date": f"{year_s}-{(int(q) - 1) * 3 + 1:02d}-01"}
    each = rep_capacity(hire, year, ramp, attainment)
    return math.ceil(gap / each) if each > 0 else None


def balance(accounts: list[dict], reps: list[dict], band: float) -> list[dict]:
    potential, heads = defaultdict(float), defaultdict(int)
    for a in accounts:
        potential[a["territory"]] += a["potential"]
    for r in reps:
        heads[r["territory"]] += 1
    per_rep = {t: potential[t] / heads[t] for t in potential if heads[t]}
    mean = sum(per_rep.values()) / len(per_rep) if per_rep else 0
    rows = []
    for t in sorted(set(potential) | set(heads)):
        each = per_rep.get(t)
        vs = each / mean if each is not None and mean else None
        rows.append({"territory": t, "potential": potential[t], "reps": heads[t], "potential_per_rep": each,
                     "vs_mean": vs, "flag": vs is None or abs(vs - 1) > band})
    return rows
