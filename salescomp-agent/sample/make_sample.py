"""Writes the invented sample data: reps.csv and deals.csv.

Nothing here comes from a real company. Run it again to get the same files.
"""
import csv
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)

# Last year's attainment for 20 invented reps, as a share of last year's quota.
ATTAINMENT = [0.35, 0.48, 0.61, 0.70, 0.78, 0.84, 0.90, 0.95, 1.01, 1.04,
              1.08, 1.12, 1.17, 1.22, 1.28, 1.36, 1.47, 1.62, 1.85, 2.10]
QUOTA_LAST_YEAR = 1_000_000
QUOTA_NEW = 1_100_000          # last year plus 10%
OLD_RATE = 0.12                # last year's plan: a flat 12% of ARR

reps, deals = [], []
deal_no = 1
for i, att in enumerate(ATTAINMENT, start=1):
    rep = f"Rep {i:02d}"
    total = att * QUOTA_LAST_YEAR
    new_total, exp_total = total * 0.75, total * 0.25
    for kind, pot, count in (("new", new_total, 6), ("expansion", exp_total, 3)):
        cuts = sorted(random.random() for _ in range(count - 1))
        shares = [b - a for a, b in zip([0] + cuts, cuts + [1])]
        for share in shares:
            amount = round(pot * share, -2)
            if amount <= 0:
                continue
            month, day = random.randint(1, 12), random.randint(1, 28)
            deals.append({
                "deal_id": f"D{deal_no:03d}",
                "rep": rep,
                "close_date": f"2026-{month:02d}-{day:02d}",
                "type": kind,
                "arr": int(amount),
                "services": int(round(amount * random.choice([0, 0, 0.05, 0.1]), -2)),
                "term_years": random.choice([1, 1, 2, 3]),
                # One field on the order. Some expansion deals carry "yes" too.
                "customer_is_new": "yes" if kind == "new" or random.random() < 0.3 else "no",
            })
            deal_no += 1
    reps.append({"rep": rep, "quota_last_year": QUOTA_LAST_YEAR,
                 "paid_last_year": int(total * OLD_RATE), "quota_new": QUOTA_NEW})

for name, rows in (("reps.csv", reps), ("deals.csv", deals)):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
print(len(reps), "reps,", len(deals), "deals")
