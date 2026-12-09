"""Forecast by simulation: rules and arithmetic only, no model.

The method:
  1. From past quarters, work out how often a deal in each stage was won by quarter end.
  2. Adjust for the time of year, because some quarters close better than others.
  3. Play the open pipeline forward thousands of times. In each run every deal is won or lost
     by chance, at its stage's rate. The spread of the totals is the forecast.

It knows stages and history. It knows nothing about any one deal, which is why a person still
makes the call.
"""

from __future__ import annotations

import random
from collections import defaultdict


def _rate(rows: list[dict]) -> float | None:
    deals = sum(r["deals"] for r in rows)
    return sum(r["won"] for r in rows) / deals if deals else None


def season_index(history: list[dict], quarter_of_year: int) -> float:
    """How this quarter of the year converts against the average quarter, all stages pooled."""
    overall = _rate(history)
    same = _rate([r for r in history if r["quarter"].endswith(f"Q{quarter_of_year}")])
    if not overall or same is None:
        return 1.0
    return same / overall


def stage_rates(history: list[dict], quarter_of_year: int) -> dict[str, float]:
    index = season_index(history, quarter_of_year)
    by_stage = defaultdict(list)
    for r in history:
        by_stage[r["stage"]].append(r)
    rates = {}
    for stage, rows in by_stage.items():
        rate = _rate(rows)
        if rate is not None:
            rates[stage] = max(0.0, min(1.0, rate * index))
    return rates


def problems(deals: list[dict], rates: dict[str, float]) -> list[str]:
    return [f"{d['deal_id']}: stage \"{d['stage']}\" has no history, left out" for d in deals if d["stage"] not in rates]


def simulate(deals: list[dict], rates: dict[str, float], runs: int = 10000, seed: int = 7) -> list[float]:
    rng = random.Random(seed)
    book = [(d["amount"], rates[d["stage"]]) for d in deals if d["stage"] in rates]
    return sorted(sum(amount for amount, rate in book if rng.random() < rate) for _ in range(runs))


def percentile(sorted_totals: list[float], share: float) -> float:
    if not sorted_totals:
        return 0.0
    return sorted_totals[int(share * (len(sorted_totals) - 1))]


def summary(totals: list[float], closed_won: float, target: float) -> dict:
    mid = closed_won + percentile(totals, 0.5)
    chance = None
    if target > 0 and totals:
        chance = sum(closed_won + t >= target for t in totals) / len(totals)
    elif target > 0:
        chance = 1.0 if closed_won >= target else 0.0
    return {
        "low": closed_won + percentile(totals, 0.1),
        "mid": mid,
        "high": closed_won + percentile(totals, 0.9),
        "chance_of_target": chance,
        "gap": target - mid,
    }


def by_rep(deals: list[dict], rates: dict[str, float], runs: int = 2000, seed: int = 7) -> list[dict]:
    """A rep's Commit should sit inside what their own deals can produce."""
    mine = defaultdict(list)
    for d in deals:
        mine[d["rep"]].append(d)
    rows = []
    for rep in sorted(mine):
        totals = simulate(mine[rep], rates, runs, seed)
        commit = sum(d["amount"] for d in mine[rep] if d["forecast_category"] == "Commit")
        high = percentile(totals, 0.9)
        rows.append({"rep": rep, "commit": commit, "mid": percentile(totals, 0.5), "high": high, "flag": commit > high})
    return rows
