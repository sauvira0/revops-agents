"""The five tests for a sales comp plan, as plain rules.

Every threshold below is named and says where it came from:
"slide" or "speech" is the CaptivateIQ webinar of 2026-12-09,
"mine" is a tolerance I had to pick to turn a guideline into a pass or fail.
"""
import re
from collections import defaultdict

# Test 1: can a rep explain it in 60 seconds?
MAX_MEASURES = 3            # slide: "no more than three measures"
MAX_MEASURES_SPOKEN = 5     # speech: three to five
MIN_WEIGHT = 0.15           # slide: each measure at least 15% of target incentive
MAX_ELIGIBILITY_RULES = 2   # mine: more than this counts as "heavy eligibility rules"

# Test 3: what does it cost?
STACK_BEST_PRACTICE = 0.18  # speech: 12 to 18% of a deal across all roles
STACK_MAX = 0.20            # speech: 15 to 20% at most
LARGE_DEAL_MULTIPLE = 5     # speech: the example was a deal 5x the average

# Test 4: are the quotas reachable?
AT_THRESHOLD = 0.90         # slide: about 90% of reps reach threshold
AT_QUOTA = (0.60, 0.70)     # slide: 60 to 70% reach quota
AT_EXCELLENCE = 0.10        # slide: about 10% reach the excellence point
TOP_PAY = (2.0, 3.0)        # slide: top 10% earn 2 to 3 times target incentive
OVER_ASSIGNMENT = (0.05, 0.10)  # slide: usually kept under 5 to 10%
SLACK = 0.05                # mine: how far from "about" still passes

PASS, WARN, FAIL, INFO = "pass", "warn", "fail", "info"


def finding(status, text):
    return {"status": status, "text": text}


def score(findings):
    """5 with nothing wrong. Each fail costs 2, each warning 1. Never below 1. (mine)"""
    cost = sum({FAIL: 2, WARN: 1}.get(f["status"], 0) for f in findings)
    return max(1, 5 - cost)


# ---------- paying a plan out ----------

def matches(deal, rule):
    return all(str(deal.get(field)) == str(value) for field, value in rule.items())


def to_number(value, where):
    """1200, "1,200" and "$1,200" all read as 1200. Blank is 0. Anything else stops and says where."""
    text = str(value if value is not None else "").strip()
    if not text:
        return 0.0
    if not re.fullmatch(r"-?\$?(\d{1,3}(,\d{3})+|\d+)?(\.\d+)?", text) or not re.search(r"\d", text):
        raise SystemExit(f'{where}: cannot read "{text}" as a number')
    return float(text.replace("$", "").replace(",", ""))


def amount(deal, field):
    return to_number(deal.get(field), f"deal {deal.get('deal_id')}, {field}")


def check_reps(reps, quota_field="quota_new"):
    """Attainment is a share of quota, so a rep without one cannot be tested."""
    if not reps:
        raise SystemExit("There are no reps to test the plan on.")
    for rep in reps:
        if to_number(rep.get(quota_field), f"rep {rep['rep']}, {quota_field}") <= 0:
            raise SystemExit(f"rep {rep['rep']}: {quota_field} must be more than zero")


def component_quota(component, rep_quota):
    if "quota" in component:
        return float(component["quota"])
    return rep_quota * component["quota_share"]


def curve(component, attainment):
    """Pay for a component, as a multiple of its target, at a given attainment."""
    pay = min(attainment, 1.0)
    tiers = sorted(component.get("accelerators") or [], key=lambda t: t["above"])
    for i, tier in enumerate(tiers):
        top = tiers[i + 1]["above"] if i + 1 < len(tiers) else float("inf")
        pay += max(0.0, min(attainment, top) - tier["above"]) * tier["multiplier"]
    cap = component.get("cap_multiple")
    return min(pay, cap) if cap else pay


def cap_binds_at(component):
    """The attainment at which the cap stops further pay, or None."""
    cap = component.get("cap_multiple")
    if not cap:
        return None
    step, attainment = 0.01, 0.0
    while attainment < 10:
        if curve(component, attainment) >= cap:
            return round(attainment, 2)
        attainment += step
    return None


def deal_multiplier(component, deal):
    result = 1.0
    for rule in component.get("deal_multipliers") or []:
        if amount(deal, rule["field"]) >= rule["min"]:
            result *= rule["multiplier"]
    return result


def pay_out(plan, reps, deals, quota_field="quota_new"):
    """Run deals through the plan in date order.

    Returns per-rep pay and attainment, and per-deal pay with the rate it works out to.
    """
    ti = plan["target_incentive"]
    quotas = {r["rep"]: to_number(r[quota_field], f"rep {r['rep']}, {quota_field}") for r in reps}
    credit = defaultdict(float)             # (rep, component name) -> credit so far
    rep_pay = defaultdict(float)
    capped = defaultdict(dict)              # component name -> {rep: date its cap first stopped pay}
    deal_rows = []
    for deal in sorted(deals, key=lambda d: (d["close_date"], d["deal_id"])):
        rep = deal["rep"]
        if rep not in quotas:
            continue
        paid, parts = 0.0, []
        for comp in plan["components"]:
            if not matches(deal, comp.get("filter") or {}):
                continue
            value = amount(deal, comp["amount_field"])
            if value <= 0:
                continue
            quota = component_quota(comp, quotas[rep])
            target = comp["weight"] * ti
            before = credit[(rep, comp["name"])]
            after = before + value
            credit[(rep, comp["name"])] = after
            base = target * (curve(comp, after / quota) - curve(comp, before / quota))
            cap = comp.get("cap_multiple")
            if cap and curve(comp, after / quota) >= cap and rep not in capped[comp["name"]]:
                capped[comp["name"]][rep] = deal["close_date"]
            mult = deal_multiplier(comp, deal)
            paid += base * mult
            if base:
                parts.append(comp["name"] + (" x%.2f" % mult if mult != 1 else ""))
        for spiff in plan.get("spiffs") or []:
            if matches(deal, spiff.get("filter") or {}):
                paid += spiff["rate"] * amount(deal, spiff["amount_field"])
                parts.append(spiff["name"])
        rep_pay[rep] += paid
        size = amount(deal, "arr")
        others = plan.get("other_roles_rate", 0) * size
        deal_rows.append({
            "deal_id": deal["deal_id"], "rep": rep, "arr": size, "rep_pay": paid,
            "all_roles_pay": paid + others,
            "rate": (paid + others) / size if size else 0.0,
            "parts": parts,
        })
    attainment = {}
    for rep, quota in quotas.items():
        total = sum(amount(d, "arr") for d in deals if d["rep"] == rep)
        attainment[rep] = total / quota if quota else 0.0
    return {"rep_pay": dict(rep_pay), "attainment": attainment,
            "deals": deal_rows, "capped": dict(capped)}


def pieces(plan):
    """Every component and SPIFF, with a label saying which it is."""
    return ([("component", c) for c in plan["components"]]
            + [("SPIFF", s) for s in plan.get("spiffs") or []])


# ---------- Test 1 ----------

def test_sixty_seconds(plan):
    out = []
    comps = plan["components"]
    n = len(comps)
    if n <= MAX_MEASURES:
        out.append(finding(PASS, f"{n} measures. The slide's limit is {MAX_MEASURES}."))
    elif n <= MAX_MEASURES_SPOKEN:
        out.append(finding(WARN, f"{n} measures. The slide says no more than {MAX_MEASURES}; "
                                 f"the speaker allowed up to {MAX_MEASURES_SPOKEN}."))
    else:
        out.append(finding(FAIL, f"{n} measures. That is more than the speaker's limit of "
                                 f"{MAX_MEASURES_SPOKEN}."))
    total = sum(c["weight"] for c in comps)
    if abs(total - 1.0) > 0.001:
        out.append(finding(FAIL, f"Weights add up to {total:.0%}, not 100%."))
    for c in comps:
        if c["weight"] < MIN_WEIGHT:
            out.append(finding(FAIL, f"{c['name']} is {c['weight']:.0%} of target incentive. "
                                     f"Below {MIN_WEIGHT:.0%} it is not worth a rep's attention."))
        rules = c.get("eligibility") or []
        if len(rules) > MAX_ELIGIBILITY_RULES:
            out.append(finding(WARN, f"{c['name']} has {len(rules)} eligibility rules. "
                                     "Heavy rules make a small plan hard to explain."))
    return out


# ---------- Test 2 ----------

def one_sentence(text):
    text = (text or "").strip()
    return bool(text) and sum(text.count(mark) for mark in ".!?") <= 1


def test_behavior(plan, run):
    out = []
    for kind, piece in pieces(plan):
        name = piece["name"]
        if not one_sentence(piece.get("pays_for")):
            out.append(finding(FAIL, f"{name}: no single sentence saying what it pays for."))
        fields = (piece.get("definition") or {}).get("fields") or []
        if not fields:
            out.append(finding(FAIL, f"{name}: no written definition of what counts."))
        elif len(fields) == 1:
            out.append(finding(WARN, f"{name}: what counts rests on one field ({fields[0]}). "
                                     "Whoever fills in that field decides who gets paid."))
        if kind == "component" and piece.get("cap_multiple"):
            at = cap_binds_at(piece)
            hit = sorted(run["capped"].get(name, {}).items(), key=lambda item: item[1])
            if at is None:
                out.append(finding(PASS, f"{name}: the cap is {piece['cap_multiple']:g}x target pay, and pay on this "
                                         "measure does not get there even at 10 times quota. It does nothing."))
            elif hit:
                first_rep, first_date = hit[0]
                out.append(finding(FAIL, f"{name}: the cap stops pay at {at:.0%} of quota. "
                                         f"On last year's deals {len(hit)} reps reach it, the first "
                                         f"({first_rep}) on {first_date}. After that date a deal pays "
                                         "them nothing on this measure."))
            else:
                out.append(finding(PASS, f"{name}: the cap stops pay at {at:.0%} of quota and "
                                         "no rep reaches it on last year's deals."))
    if not out:
        out.append(finding(PASS, "Every piece has one sentence, a definition on more than one "
                                 "field, and no cap a rep reaches."))
    return out


# ---------- Test 3 ----------

def test_cost(plan, reps, run):
    out = []
    ti = plan["target_incentive"]
    points = []
    for level in (0.5, 1.0, 1.5):
        pay = sum(c["weight"] * ti * curve(c, level) for c in plan["components"])
        points.append(f"{level:.0%} of quota pays ${pay:,.0f}")
    out.append(finding(INFO, "One rep, before deal multipliers and SPIFFs: " + "; ".join(points) + "."))

    priced = ti * len(reps)
    actual = sum(run["rep_pay"].values())
    out.append(finding(INFO, f"Priced with everyone at 100%: ${priced:,.0f}. "
                             f"Last year's deals through this plan: ${actual:,.0f} "
                             f"({actual / priced:.0%} of that)."))

    rows = [d for d in run["deals"] if d["arr"] > 0]
    if rows:
        worst = max(rows, key=lambda d: d["rate"])
        text = (f"Most stacked deal: {worst['deal_id']} (${worst['arr']:,.0f}) pays "
                f"{worst['rate']:.1%} across all roles ({', '.join(worst['parts'])}).")
        if worst["rate"] > STACK_MAX:
            out.append(finding(FAIL, text + f" The speaker's ceiling is {STACK_MAX:.0%}."))
        elif worst["rate"] > STACK_BEST_PRACTICE:
            out.append(finding(WARN, text + f" Best practice tops out at {STACK_BEST_PRACTICE:.0%}."))
        else:
            out.append(finding(PASS, text))
        average = sum(d["arr"] for d in rows) / len(rows)
        big = [d for d in rows if d["arr"] >= LARGE_DEAL_MULTIPLE * average]
        if (plan.get("large_deal_provision") or "").strip():
            out.append(finding(PASS, "The plan has a large-deal provision."))
        else:
            out.append(finding(FAIL, "No large-deal provision. Deals last year at "
                                     f"{LARGE_DEAL_MULTIPLE}x the average (${average:,.0f}) or more: "
                                     f"{len(big)}. Write the rule before one arrives."))

    changes = []
    for rep in reps:
        old = to_number(rep.get("paid_last_year"), f"rep {rep['rep']}, paid_last_year")
        new = run["rep_pay"].get(rep["rep"], 0.0)
        if old:
            changes.append((new / old - 1, rep["rep"]))
    if changes:
        changes.sort()
        down = [c for c in changes if c[0] < 0]
        out.append(finding(INFO, f"Same results, new plan: {len(down)} of {len(changes)} reps earn less. "
                                 f"The range runs from {changes[0][1]} ({changes[0][0]:+.0%}) "
                                 f"to {changes[-1][1]} ({changes[-1][0]:+.0%})."))
    return out


# ---------- Test 4 ----------

def share(values, at_least):
    return sum(1 for v in values if v >= at_least) / len(values) if values else 0.0


def test_quota(plan, reps, run):
    out = []
    att = list(run["attainment"].values())
    threshold, excellence = plan["threshold"], plan["excellence"]

    s = share(att, threshold)
    status = PASS if s >= AT_THRESHOLD - SLACK else FAIL
    out.append(finding(status, f"{s:.0%} of reps reach threshold ({threshold:.0%} of quota). "
                               f"The guide is about {AT_THRESHOLD:.0%}."))

    s = share(att, 1.0)
    low, high = AT_QUOTA
    if low <= s <= high:
        status = PASS
    elif low - 2 * SLACK <= s <= high + 2 * SLACK:
        status = WARN
    else:
        status = FAIL
    out.append(finding(status, f"{s:.0%} of reps reach quota. The guide is {low:.0%} to {high:.0%}."))

    s = share(att, excellence)
    status = PASS if abs(s - AT_EXCELLENCE) <= SLACK else WARN
    out.append(finding(status, f"{s:.0%} of reps reach the excellence point ({excellence:.0%}). "
                               f"The guide is about {AT_EXCELLENCE:.0%}."))

    pays = sorted(run["rep_pay"].get(r["rep"], 0.0) for r in reps)
    top_n = max(1, round(len(pays) * 0.10))
    multiple = sum(pays[-top_n:]) / top_n / plan["target_incentive"]
    low, high = TOP_PAY
    status = PASS if low <= multiple <= high else WARN
    out.append(finding(status, f"The top 10% earn {multiple:.1f}x target incentive. "
                               f"The guide is {low:.0f}x to {high:.0f}x."))

    assigned = sum(to_number(r["quota_new"], f"rep {r['rep']}, quota_new") for r in reps)
    over = assigned / plan["company_number"] - 1
    low, high = OVER_ASSIGNMENT
    if over < 0:
        status = FAIL
    elif over <= low:
        status = PASS
    elif over <= high:
        status = WARN
    else:
        status = FAIL
    out.append(finding(status, f"Quotas add up to {over:+.0%} against the company number. "
                               f"The guide is to keep it under {low:.0%} to {high:.0%}."))
    return out


# ---------- Test 5 ----------

def test_build(plan):
    out = []
    for kind, piece in pieces(plan):
        name = piece["name"]
        source = piece.get("data_source") or {}
        if not source.get("exists_today"):
            out.append(finding(FAIL, f"{name}: the data it needs "
                                     f"({source.get('system') or 'not named'}) does not exist today."))
        crediting = piece.get("crediting") or {}
        missing = [key for key in ("who", "when", "split") if not (crediting.get(key) or "").strip()]
        if missing:
            out.append(finding(FAIL, f"{name}: the crediting rule does not say {' or '.join(missing)}."))
        if not (piece.get("reported_in") or "").strip():
            out.append(finding(FAIL, f"{name}: nowhere a rep can see their number."))
    if not out:
        out.append(finding(PASS, "Every piece has data today, a full crediting rule and a place "
                                 "a rep sees the number."))
    return out


# ---------- all five ----------

HUMAN_STEPS = {
    "60-second": "Ask a rep who did not build the plan how they earn money next year, without the document.",
    "Behavior": "Spend five minutes on each piece asking how you would earn it without doing the behavior.",
    "Cost": "Take the most stacked deal to finance and agree it is what you meant to pay.",
    "Quota": "If attainment is broadly low, decide which it is: quotas, management, or the market.",
    "Build": "Have whoever builds the plan read each crediting rule and say if they could code it as written.",
}


def run_all(plan, reps, deals):
    check_reps(reps)
    run = pay_out(plan, reps, deals)
    tests = [
        ("60-second", test_sixty_seconds(plan)),
        ("Behavior", test_behavior(plan, run)),
        ("Cost", test_cost(plan, reps, run)),
        ("Quota", test_quota(plan, reps, run)),
        ("Build", test_build(plan)),
    ]
    results = [{"test": name, "score": score(found), "findings": found,
                "human_step": HUMAN_STEPS[name]} for name, found in tests]
    lowest = min(r["score"] for r in results)
    return {"plan": plan["name"], "results": results, "lowest": lowest,
            "fix_first": [r["test"] for r in results if r["score"] == lowest]}
