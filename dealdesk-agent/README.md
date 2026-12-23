# Deal desk agent

Give it a discount request, the rep's reasons and the buyer's own words from calls. Before any model or person looks, it works out what the deal really gives away, sends each unusual term to whoever has to approve it, and checks what the rep wrote against what the buyer said.

It is the rules half of a larger deal desk prototype I built. In the full version a model then writes a brief that compares the deal with past ones and recommends approve, restructure or escalate. This folder has no model step, so it runs free and gives the same answer every time.

Written up in [The customer who pays nothing in year four](https://talalalmani.com/customer-who-pays-nothing.html).

## Run it

```bash
python3 agent.py
```

That runs the invented deal in `sample/deal.json`. It needs Python 3 and nothing else. For your own deal, copy that file's shape and pass its path.

## What the report looks like

```text
EX-301  Northwind Logistics (invented)  (Enterprise)

What the deal gives away: 51.2% effective in the first year, against a 35% headline
                          37.7% over the 3-year term, weighted by what they buy each year
  - Headline discount: 35%
  - 3 free months: worth 25% of the first year by themselves
  - Unused credits roll over: a cost to cash flow or future pricing, not counted in the discount
  - Billing in arrears: a cost to cash flow or future pricing, not counted in the discount

Rollover, if use stays where it is:
  year  bought   used    banked (no limit)  banked (capped)
     1   $150K    $90K               $60K             $38K
     2   $300K   $180K              $180K             $75K
     3   $450K   $260K              $370K               $0
  The year after the contract, at $260K of use: pays $0 with no limit, $260K with a 25% cap.

Send now, at the same time: Finance
  - Unused credits roll over -> Finance (in the request)
  - Billing in arrears -> Finance (NOT in the request)  Buyer, 2026-11-18: "Our finance team wants us to pay at the end of each year."

The rep's claims against the buyer's words:
  - CompetitorX is competing: contradicted "We looked at CompetitorX last year, but we're not looking at anyone else now."
  - Budget is approved: rep only
  - Deadline is real: mentioned "We'd like to sign before the end of the quarter."

Flags:
  ! Raised by the buyer but missing from the request: billing in arrears
  ! Headline 35% is above the 30% maximum; with free months counted it is 51.2% in the first year
  ! More than one concession is being asked for; judge them together, not one at a time
  ! The buyer appears to contradict the rep: competitorX is competing
  ! Only the rep says so: budget is approved

A person still decides: approve, restructure or escalate, and what to ask for in return.
```

Every name and number is invented.

## What it checks

| Check | How |
| --- | --- |
| The whole concession | Headline discount plus free months, priced as a share of the first year. On a longer contract it also shows the share over the whole term, because three free months count for much less across three years. Waived fees, free services and ramps are listed for a person to price. |
| Who has to approve | Nine terms the deal desk cannot grant alone, each sent to Finance or Legal: payment terms, liability, most-favoured pricing, termination for convenience, SLA penalties, data residency, renewal price locks, credit rollover, billing in arrears. |
| Terms left out of the request | A term the buyer raised on a call but the request leaves out is flagged. A term the buyer clearly gave up is not routed. If the line is unclear it is shown for a person to read: "we will not sign without net 90" is a demand, not a no. |
| The rep's claims | Competitor, budget, multi-year and deadline claims are marked contradicted, mentioned, or rep only, with the buyer's line. "Mentioned" is not "confirmed": the line is shown so a person can judge it. |
| Rollover | Year by year, how many unused credits are banked with no limit and with a cap, and what the customer pays the year after the contract. |

The capped rule: at most a set share of each year's new credits can roll, oldest credits are used first, a credit rolls once, and nothing carries past the contract.

## What a person still has to do

Decide. The agent points at what to look at. It does not approve, and it does not price waived fees or free services.

## Five questions about this agent

This folder is the rules half of a larger prototype. The answers cover both.

**Why did you build it?** When a rep asks for a discount outside policy, someone has to work out what the deal really gives away, find the right precedents and check the rep's story against what the buyer said. I wanted to see how much of that first review a tool could do, with a person still making the call.

**Which model does it use?** This folder uses none: every check here is a rule. In the full prototype, Claude Haiku 5.5 then writes the brief, which recommends approve, restructure or escalate and cites past deals and the buyer's words. It calls Anthropic directly when that key is set, so deal text doesn't pass through a second company. I also tested Claude Opus.

**What did it get wrong?** The pre-check read "carry unused credits into next year" as a deal slipping to next year. That was a false alarm, and a test in this folder now guards it. My first test set of 15 cases was too easy: the cases gave away the answer, so everything passed. On the baseline cases Haiku passed every check on 5 of 8 at first, then 6, then 7 as I fixed the prompt. It still misses the right precedent sometimes, finding 57 of 63.

**What did I change after testing?** I used Grok to write harder made-up cases in three batches. In the last batch the rep may not state the answer, and I kept that batch out of tuning. I put this rules pass before the model, added a decision log, and raised the past deals shown in each brief from three to five.

**Would I use the same model again?** Yes, for the brief. On the latest run of 75 cases Haiku passed every check on 71, at about $0.002 a brief and a median of 11 seconds. Opus passed 32 of 40 on an earlier, smaller set at $0.054 a brief, so it cost about 27 times more without doing better. One caveat: I tuned the prompt on the first 55 cases. On the 20 held-out cases Haiku passed 18.

## Tests

```bash
python3 -m unittest discover tests
```

One test checks the written-up example: 35% off plus three free months is an effective 51% of the first year, and uncapped rollover leaves $370K banked so year four pays nothing.
