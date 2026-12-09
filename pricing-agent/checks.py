"""Seat price against consumption price, account by account. Arithmetic only, no model.

Moving from a price per seat to a price per unit used changes every customer's bill by a
different amount. These checks say who would pay more, who would pay less, and which accounts
the rules would move now, hold, or leave for a person.
"""

from __future__ import annotations


def quote(monthly_units: float, unit_price: float) -> float:
    """The calculator: a year's price at this level of use."""
    return monthly_units * 12 * unit_price


def compare(account: dict, unit_price: float) -> dict | None:
    if account["seats"] <= 0 or account["monthly_units"] <= 0 or account["seat_price"] <= 0:
        return None
    seat_bill = account["seats"] * account["seat_price"] * 12
    use_bill = quote(account["monthly_units"], unit_price)
    return {"seat_bill": seat_bill, "use_bill": use_bill, "change": use_bill / seat_bill - 1}


def verdict(account: dict, cmp: dict | None, policy: dict) -> tuple[str, str]:
    if cmp is None:
        return "cannot compare", "no seats or no use on record"
    if str(account.get("is_new", "")).lower() == "yes":
        return "move", "new account, starts on the new price"
    change, band = cmp["change"], policy["price_band"]
    if abs(change) <= band:
        return "move", f"bill changes {change * 100:+.0f}%, inside the band"
    if change > band:
        return "case by case", f"would pay {change * 100:.0f}% more"
    reason = f"would pay {-change * 100:.0f}% less"
    if account["monthly_units"] / account["seats"] < policy["low_use_units_per_seat"]:
        reason += "; low use per seat is a renewal risk to work first"
    return "hold", reason


def portfolio(accounts: list[dict], unit_price: float, policy: dict) -> dict:
    rows, counts = [], {"move": 0, "case by case": 0, "hold": 0, "cannot compare": 0}
    arr_now = arr_all = arr_rules = 0.0
    for a in accounts:
        cmp = compare(a, unit_price)
        call, reason = verdict(a, cmp, policy)
        counts[call] += 1
        now = a["seats"] * a["seat_price"] * 12
        new = cmp["use_bill"] if cmp else now
        arr_now += now
        arr_all += new
        arr_rules += new if call == "move" else now
        rows.append({"account": a["account"], "verdict": call, "reason": reason, "seat_bill": now,
                     "use_bill": cmp["use_bill"] if cmp else None, "change": cmp["change"] if cmp else None})
    return {"rows": rows, "counts": counts, "arr_now": arr_now, "arr_if_all_moved": arr_all,
            "arr_if_rules_followed": arr_rules}
