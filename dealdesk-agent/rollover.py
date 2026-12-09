"""What a rollover clause does to a usage contract, year by year.

Credits a customer buys but does not use can carry into the next year. With no limit, a customer
that under-uses every year can end the contract holding enough credits to pay nothing at renewal.
"""

from __future__ import annotations


def run(commit: list[float], use: list[float], cap_share: float | None = None) -> list[dict]:
    """One row per contract year.

    cap_share=None: everything unused rolls forward with no limit, and the bank survives the contract.
    cap_share=0.25: at most 25% of that year's new credits roll, oldest credits are used first,
    a credit rolls only once, and nothing carries past the last year.
    """
    rows, carried = [], 0.0
    for year, (bought, used) in enumerate(zip(commit, use), start=1):
        if cap_share is None:
            bank = carried + bought - used
            carried = max(bank, 0.0)
        else:
            from_carried = min(carried, used)              # oldest credits first
            unused_new = bought - (used - from_carried)    # carried credits that are not used expire
            last = year == len(commit)
            carried = 0.0 if last else max(0.0, min(unused_new, cap_share * bought))
        rows.append({"year": year, "bought": bought, "used": used, "banked": round(carried, 2)})
    return rows


def renewal_bill(rows: list[dict], next_year_use: float) -> float:
    """What the customer has to buy in the year after the contract, at the same use as its last year."""
    return max(0.0, next_year_use - rows[-1]["banked"])
