"""Writes the invented company's files. Fixed seed, so the files never change between runs.

    python3 make_company.py

Problems are planted on purpose so each role has something to find. They are listed in README.md.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from loader import COLUMNS

HERE = Path(__file__).resolve().parent
AS_OF = date(2026, 11, 2)
STAGES = ["Discovery", "Evaluation", "Proposal", "Negotiation"]
LIMIT = {"Discovery": 30, "Evaluation": 45, "Proposal": 30, "Negotiation": 21}
CATEGORY = {"Discovery": "Pipeline", "Evaluation": "Pipeline", "Proposal": "Best Case", "Negotiation": "Commit"}
TERRITORIES = ["East", "Central", "West", "Canada", "EMEA"]
BASE_RATE = {"Discovery": 0.08, "Evaluation": 0.18, "Proposal": 0.35, "Negotiation": 0.60}
SEASON = {1: 0.9, 2: 1.0, 3: 0.95, 4: 1.25}


def reps() -> list[dict]:
    starts = ["2023-02-01", "2023-06-01", "2023-09-01", "2024-01-15", "2024-04-01",
              "2024-08-01", "2025-01-06", "2026-03-02", "2026-07-06", "2026-10-05"]
    return [{"rep": f"Rep {i + 1:02d}", "territory": TERRITORIES[i % 5], "start_date": s, "quota": 1000000}
            for i, s in enumerate(starts)]


def open_deal(rng: random.Random, n: int, rep: str, close: date) -> dict:
    stage = rng.choices(STAGES, weights=[30, 30, 25, 15])[0]
    in_stage = rng.randint(2, LIMIT[stage] - 5)
    entered = AS_OF - timedelta(days=in_stage)
    return {
        "deal_id": f"D{n:03d}", "account": f"Prospect {n:03d}", "rep": rep, "stage": stage,
        "amount": rng.randrange(30, 131, 5) * 1000,
        "created_date": (entered - timedelta(days=rng.randint(10, 60))).isoformat(),
        "stage_entered_date": entered.isoformat(),
        "last_activity_date": (AS_OF - timedelta(days=rng.randint(0, min(in_stage, 9)))).isoformat(),
        "close_date": close.isoformat(), "close_date_pushes": rng.randint(0, 1),
        "forecast_category": CATEGORY[stage], "champion": "yes", "economic_buyer": "yes",
        "next_step": "Call booked", "status": "open", "closed_date": "",
    }


def deals(rng: random.Random, rep_names: list[str]) -> list[dict]:
    rows, n = [], 0
    for i in range(60):  # open, closing this quarter
        n += 1
        rows.append(open_deal(rng, n, rep_names[i % 10], date(2026, 11, 10) + timedelta(days=rng.randint(0, 50))))
    for i in range(20):  # open, closing next quarter
        n += 1
        rows.append(open_deal(rng, n, rep_names[i % 10], date(2027, 1, 11) + timedelta(days=rng.randint(0, 70))))

    q4 = rows[:60]
    for d in q4[0:8]:  # stale: no activity for three weeks or more
        d["last_activity_date"] = (AS_OF - timedelta(days=rng.randint(21, 60))).isoformat()
        d["stage_entered_date"] = min(d["stage_entered_date"], d["last_activity_date"])
        if d["stage_entered_date"] == d["last_activity_date"]:
            d["created_date"] = (date.fromisoformat(d["stage_entered_date"]) - timedelta(days=20)).isoformat()
    for d in q4[10:13]:  # close date already gone
        d["close_date"] = (AS_OF - timedelta(days=rng.randint(4, 25))).isoformat()
    for d in q4[15:20]:  # pushed again and again
        d["close_date_pushes"] = rng.randint(2, 4)
    gaps = 0
    for d in q4[20:60]:  # late stage with nobody who can sign
        if gaps < 6 and d["stage"] in ("Proposal", "Negotiation"):
            d["economic_buyer"] = ""
            gaps += 1
    for d in [x for x in q4 if x["rep"] == "Rep 04"]:  # one rep commits what the stages do not support
        d["forecast_category"] = "Commit"

    for year_q, (start, end) in {1: (date(2026, 1, 1), date(2026, 3, 31)), 2: (date(2026, 4, 1), date(2026, 6, 30)),
                                 3: (date(2026, 7, 1), date(2026, 9, 30)), 4: (date(2026, 10, 1), AS_OF)}.items():
        won, lost = (5, 6) if year_q == 4 else (rng.randint(15, 18), rng.randint(14, 18))
        for k in range(won + lost):
            n += 1
            closed = start + timedelta(days=rng.randint(0, (end - start).days))
            is_won = k < won
            rows.append({
                "deal_id": f"D{n:03d}", "account": f"Prospect {n:03d}", "rep": rep_names[rng.randrange(8 if year_q < 3 else 10)],
                "stage": "Closed Won" if is_won else "Closed Lost", "amount": rng.randrange(40, 221, 5) * 1000,
                "created_date": (closed - timedelta(days=rng.randint(45, 130))).isoformat(),
                "stage_entered_date": closed.isoformat(), "last_activity_date": closed.isoformat(),
                "close_date": closed.isoformat(), "close_date_pushes": rng.randint(0, 2),
                "forecast_category": "Closed", "champion": "yes", "economic_buyer": "yes", "next_step": "",
                "status": "won" if is_won else "lost", "closed_date": closed.isoformat(),
            })
    return rows


def accounts(rng: random.Random) -> list[dict]:
    weight = {"East": 1.6, "Central": 0.95, "West": 0.9, "Canada": 0.95, "EMEA": 0.6}
    rows = []
    for i in range(40):
        territory = TERRITORIES[i % 5]
        seats = rng.randrange(20, 401, 10)
        seat_price = rng.choice([40, 45, 50, 55, 60])
        if i < 6:
            ratio = rng.uniform(0.30, 0.55)  # pays for seats nobody uses
        elif i < 11:
            ratio = rng.uniform(1.30, 1.80)  # heavy user on a flat seat price
        else:
            ratio = rng.uniform(0.93, 1.08)
        units = round(seats * seat_price * ratio / 0.04 / 100) * 100
        rows.append({
            "account": f"Account {i + 1:03d}", "territory": territory,
            "segment": "Enterprise" if seats >= 200 else "Mid-market",
            "is_new": "yes" if i >= 34 else "no", "seats": seats, "seat_price": seat_price,
            "monthly_units": units, "potential": round(rng.uniform(80, 120) * weight[territory]) * 1000,
        })
    return rows


def history(rng: random.Random) -> list[dict]:
    rows = []
    for year in (2024, 2025, 2026):
        for q in (1, 2, 3, 4):
            if (year, q) == (2026, 4):
                continue
            for stage, size in zip(STAGES, (80, 60, 40, 25)):
                count = size + rng.randint(-8, 8)
                rate = BASE_RATE[stage] * SEASON[q] * rng.uniform(0.92, 1.08)
                rows.append({"quarter": f"{year}-Q{q}", "stage": stage, "deals": count, "won": round(count * rate)})
    return rows


def write(name: str, rows: list[dict]) -> None:
    with open(HERE / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS[name], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    rng = random.Random(7)
    team = reps()
    write("reps", team)
    write("deals", deals(rng, [r["rep"] for r in team]))
    write("accounts", accounts(rng))
    write("history", history(rng))


if __name__ == "__main__":
    main()
