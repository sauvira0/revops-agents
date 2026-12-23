"""Rule-based checks on a discount request, run before any model call.

Answers the questions an approver otherwise has to chase:
  - What is the whole concession once extras are counted, not just the headline discount?
  - Which terms were raised on a call but left out of the request?
  - Which of the rep's claims did the buyer actually confirm?
  - Who besides the deal desk has to see this, so they can be asked at the same time and not last?

Everything here is pattern matching on the request and this deal's own transcripts. It is
explainable and free, and it is a pointer for the reviewer, not a decision.
"""

from __future__ import annotations

import re

TAG_PATTERNS = [
    ("no_competitor", r"\bno competitor|not (talking|looking) (to|at) any(one|body) else|no other vendor", "competitor"),
    ("no_multi_year", r"no multi-year|not looking at multi-year|only sign one-year|won't sign more than twelve|don't need a multi-year|doesn't allow multi-year", "multi_year"),
    ("budget_risk", r"budget (was|got|is|has been) (cut|frozen|on hold|reduced)|budget cut|budget freeze|budget not approved|no budget", "budget"),
    ("no_sponsor", r"no executive sponsor|no sponsor|sponsor (left|is leaving)|champion (left|is leaving)", "exec_sponsor"),
    # "carry credits into next year" moves money, not the signing date, so it is not a slip
    ("slip_risk", r"delay|(?<!into the )(?<!into )next (?:year|quarter)|push(ed)? (it|this|out|back)|not (sure|certain) (about|on) (the )?tim", None),
    ("competitor", r"competitor", None),
    ("multi_year", r"multi-year|\b[2-5]-year|\b(two|three|four|five)[- ]year", None),
    ("budget", r"budget", None),
    ("timeline", r"timeline|deadline|year-end|end of (the )?(year|month|quarter)|this (week|month|quarter)", None),
    ("price", r"price|pricing|cheaper|discount|\d+ ?%", None),
    ("exec_sponsor", r"\bcfo\b|\bceo\b|board|executive sponsor", None),
    ("procurement", r"procurement", None),
    ("legal_security", r"legal|security review|\bmsa\b|redline", None),
    ("terms", r"net-\d+|payment terms|termination", None),
]


MULTI_YEAR = r"multi-year|\b[2-5]-year|\b(two|three|four|five)[- ]year"


def tag_text(text: str) -> list[str]:
    lowered, tags, blocked = text.lower(), [], set()
    for tag, pattern, blocks in TAG_PATTERNS:
        if tag not in blocked and re.search(pattern, lowered):
            tags.append(tag)
            if blocks:
                blocked.add(blocks)
    return tags


WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
# Terms the deal desk cannot grant by itself: (label, who must sign off, pattern)
TERMS = [
    ("Extended payment terms", "Finance", r"net[- ]?(?:60|75|90|120|sixty|ninety)|payment (?:is )?contingent|pay (?:when|once) (?:we|our)"),
    ("Uncapped liability or indemnity", "Legal", r"uncapped|unlimited (?:liability|indemn)"),
    ("Most-favoured-customer pricing", "Legal", r"most[- ]favou?red|\bmfn\b|best price guarantee"),
    ("Termination for convenience", "Legal", r"terminat\w* for convenience|opt out after|walk away (?:at|after) (?:any|month)|exit (?:clause|ramp)"),
    ("Custom SLA penalties", "Legal", r"sla (?:penalt|credit)|service credits?|uptime penalt"),
    ("Data residency commitment", "Legal", r"data residency|data (?:must|has to) stay|in-country (?:hosting|data)"),
    ("Price lock on renewals", "Finance", r"price lock|lock (?:in )?(?:the )?(?:price|pricing|rate)|renewal cap|no (?:price )?increases? (?:at|on) renewal"),
    # Unused credits that roll forward let a buyer under-use every year and pay little or nothing at renewal
    ("Unused credits roll over", "Finance", r"roll(?:s|ed|ing)?[- ]?over|carr(?:y|ies|ied) (?:\w+ )?(?:over|forward) (?:any |the |our )?(?:unused|remaining|leftover)|(?:unused|leftover|remaining) (?:credits?|commit\w*|balance) (?:carr(?:y|ies)|roll)"),
    # Billing after the period means the service is delivered before any cash comes in
    ("Billing in arrears", "Finance", r"in arrears|(?:bill|invoice|charge|pay)\w* (?:us |you )?(?:at|after) the end of (?:each |every |the )?(?:year|quarter|month|period|term)"),
]
FREE_MONTHS = r"(\d+|one|two|three|four|five|six) (?:free|extra|bonus) months?|(\d+|one|two|three|four|five|six) months? (?:free|at no (?:charge|cost))"
EXTRAS = [
    ("Waived fees", r"waiv\w+ (?:the )?(?:\w+ )?fees?|no (?:implementation|onboarding|setup) fee"),
    ("Free services or add-ons", r"free (?:premium |priority )?(?:support|training|onboarding|services|add-on)|(?:support|training|add-on)s? (?:thrown in|at no (?:charge|cost)|for free)"),
    ("Ramp pricing", r"ramp(?:ed)? (?:pricing|deal|schedule)|first year at (?:half|\d+ ?%)"),
]
# A rep's claim, the tag a buyer line needs to confirm it, and the tag that contradicts it
CLAIMS = [
    ("Budget is approved", r"budget (?:is |was |has been )?(?:approved|confirmed|locked|signed off)|po (?:is )?(?:cut|ready|drafted)", "budget", "budget_risk"),
    ("Buyer will sign multi-year", MULTI_YEAR, "multi_year", "no_multi_year"),
    ("Deadline is real", r"this (?:week|month|quarter)|year[- ]end|end of (?:the )?(?:month|quarter|year)|deadline", "timeline", "slip_risk"),
]


# A buyer line that names a term only to give it up is not a request for it. A bare "no" or "not" is no
# proof of that: "we will not sign without net 90" is a demand. When a line is unclear it counts as a
# request, so a person sees it.
GIVEN_UP = (r"\b(?:don't|doesn't|do not|does not|no longer) (?:\w+ )?(?:need|want|require)|\bnot asking for|\bno need for"
            r"|\b(?:drop\w*|withdr\w+|remov\w+|forget|without|off the table|gave up|giv(?:e|en|ing) up|waive our)\b")
STILL_WANTED = (r"\bunless\b|\bno exceptions?\b|\bnon-negotiable\b|\bnot negotiable\b"
                r"|(?:\bnot|n't|\bnever|\bcannot) (?:\w+ ){0,3}(?:drop|withdr|remov|forget|giv|without|off the table|waiv)"
                r"|\b(?:we|i|they) (?:still |really |do |also )*(?:need|require|want|insist)\b(?! to (?:drop|remove|withdraw|forget))")


def find(pattern: str, text: str):
    return re.search(pattern, (text or "").replace("\u2019", "'"), re.I)


def given_up(term: str, line: str) -> bool:
    """True only if every sentence naming the term clearly lets it go."""
    naming = [s for s in re.split(r"(?<=[.!?;])\s+", line) if find(term, s)]
    return bool(naming) and all(find(GIVEN_UP, s) and not find(STILL_WANTED, s) for s in naming)


CONTRACT_YEARS = r"\b([2-9]|two|three|four|five|six)[- ]years? (?:\w+ ){0,2}(?:contract|deal|term|agreement|commitment|subscription)"


def concession(discount: float, free_months: int, years: list[float]) -> float:
    """Share of the list price given away over these years. Free months come off the front."""
    paid = 0.0
    for i, price in enumerate(years):
        free = min(12, max(0, free_months - 12 * i))
        paid += price * (1 - discount / 100) * (12 - free) / 12
    return round(100 * (1 - paid / sum(years)), 1)


def precheck(req: dict, policy: dict, transcripts: list[dict], competitors: list[str] = (),
             commit: list[float] | None = None) -> dict:
    """`transcripts` is the retrieved list; only this deal's own (source == 'live_deal') are read.
    `commit` is what the customer buys each year, if known; it weights the figure for the whole contract."""
    live = [t for t in transcripts if t["source"] == "live_deal"]
    buyer_lines = [{"text": u["text"], "turn": u["turn"], "date": t["date"]} for t in live for u in t["turns"]
                   if u["speaker"].startswith("Buyer")]
    declared = " ; ".join([req.get("requested_terms") or "", req.get("reason_from_rep") or ""])

    def said(pattern: str) -> dict | None:
        """The most recent buyer line matching the pattern."""
        return next((l for l in reversed(buyer_lines) if find(pattern, l["text"])), None)

    # 1. Terms that need someone other than the deal desk
    terms = []
    for label, owner, pattern in TERMS:
        in_request, line = bool(find(pattern, declared)), said(pattern)
        if line and given_up(pattern, line["text"]):
            if not in_request:
                continue
            line = {**line, "withdrawn": True}  # the request still lists a term the buyer has since given up
        if in_request or line:
            terms.append({"label": label, "owner": owner, "in_request": in_request, "quote": line})

    # 2. The whole concession, not just the headline discount
    stated = req["requested_discount"]
    parts = [{"label": "Headline discount", "detail": f"{stated:g}%"}]
    effective, whole_term = stated, None  # effective is the first year; whole_term is the contract
    years_said = find(CONTRACT_YEARS, req.get("requested_terms"))
    if commit and sum(commit) > 0:
        years = list(commit)
    else:
        said_years = years_said.group(1).lower() if years_said else "1"
        years = [1.0] * (WORD_NUMBERS.get(said_years) or int(said_years))
    months = find(FREE_MONTHS, declared) or next((m for l in buyer_lines if (m := find(FREE_MONTHS, l["text"]))), None)
    if months:
        raw = (months.group(1) or months.group(2)).lower()
        n = WORD_NUMBERS.get(raw) or int(raw)
        effective = concession(stated, n, years[:1] if years[0] else [1.0])
        whole_term = concession(stated, n, years) if len(years) > 1 else None
        parts.append({"label": f"{n} free months", "detail": f"worth {round(100 * n / 12)}% of the first year by themselves"})
    for label, pattern in EXTRAS:
        if find(pattern, declared) or said(pattern):
            parts.append({"label": label, "detail": "not priced here; add its value to the concession"})
    for t in terms:
        if t["owner"] == "Finance":
            parts.append({"label": t["label"], "detail": "a cost to cash flow or future pricing, not counted in the discount"})
    segment_max = policy["segment_max"]
    stacked = len(parts) > 1

    # 3. What the rep claims against what the buyer said
    reason, claims = req.get("reason_from_rep") or "", []
    tagged = [(l, tag_text(l["text"])) for l in buyer_lines]

    def judge(label: str, confirm, contradict) -> None:
        against = next((l for l, tags in reversed(tagged) if contradict(l, tags)), None)
        support = next((l for l, tags in reversed(tagged) if confirm(l, tags)), None)
        # "mentioned" is not "confirmed": the line is shown so the reviewer can judge what the buyer meant
        status = "contradicted" if against else "mentioned" if support else "rep_only"
        claims.append({"claim": label, "status": status, "quote": against or support})

    competitor = next((c for c in competitors if c.lower() in reason.lower()), None)
    if competitor:
        judge(f"{competitor} is competing", lambda l, tags: competitor.lower() in l["text"].lower(),
              lambda l, tags: "no_competitor" in tags or bool(find(rf"(?:dropped|ruled out|not (?:considering|looking at)) {competitor}", l["text"])))
    for label, pattern, yes, no in CLAIMS:
        if find(pattern, reason) and not find(r"no multi-year", reason):
            judge(label, lambda l, tags, yes=yes: yes in tags, lambda l, tags, no=no: no in tags)

    # 4. Who else has to see this, so they can be asked now and in parallel
    active = [t for t in terms if not (t["quote"] or {}).get("withdrawn")]
    route = sorted({t["owner"] for t in active})
    flags = []
    if not live:
        flags.append("No call or email on file for this deal, so nothing the rep says can be checked")
    hidden = [t["label"].lower() for t in active if not t["in_request"]]
    if hidden:
        flags.append("Raised by the buyer but missing from the request: " + ", ".join(hidden))
    if any((t["quote"] or {}).get("withdrawn") for t in terms):
        flags.append("The request lists a term the buyer appears to have dropped: "
                     + ", ".join(t["label"].lower() for t in terms if (t["quote"] or {}).get("withdrawn")))
    if stated > segment_max:
        flags.append(f"Headline {stated:g}% is above the {segment_max:g}% maximum; with free months counted it is {effective:g}% in the first year"
                     if months else f"Headline {stated:g}% is above the {segment_max:g}% maximum")
    elif stated <= segment_max < effective:
        flags.append(f"Headline {stated:g}% is inside the {segment_max:g}% maximum, but with free months the first year is {effective:g}% off")
    if stacked:
        flags.append("More than one concession is being asked for; judge them together, not one at a time")
    for c in claims:
        if c["status"] == "contradicted":
            flags.append(f"The buyer appears to contradict the rep: {c['claim'][0].lower() + c['claim'][1:]}")
        elif c["status"] == "rep_only":
            flags.append(f"Only the rep says so: {c['claim'][0].lower() + c['claim'][1:]}")
    return {"route": route, "flags": flags, "effective_discount": effective, "effective_term": whole_term,
            "term_years": len(years), "stacked": stacked,
            "parts": parts, "terms": terms, "claims": claims}
