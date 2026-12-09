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

What the deal gives away: 51.2% effective, against a 35% headline
  - Headline discount: 35%
  - 3 free months: worth 25% of a year by themselves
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
  ! Headline 35% is above the 30% maximum; with everything counted it is 51.2%
  ! More than one concession is being asked for; judge them together, not one at a time
  ! The buyer appears to contradict the rep: competitorX is competing
  ! Only the rep says so: budget is approved

A person still decides: approve, restructure or escalate, and what to ask for in return.
```

Every name and number is invented.

## What it checks

| Check | How |
| --- | --- |
| The whole concession | Headline discount plus free months, priced as a share of the first year. Waived fees, free services and ramps are listed for a person to price. |
| Who has to approve | Nine terms the deal desk cannot grant alone, each sent to Finance or Legal: payment terms, liability, most-favoured pricing, termination for convenience, SLA penalties, data residency, renewal price locks, credit rollover, billing in arrears. |
| Terms left out of the request | A term the buyer raised on a call but the request leaves out is flagged. A term the buyer later dropped is not routed. |
| The rep's claims | Competitor, budget, multi-year and deadline claims are marked contradicted, mentioned, or rep only, with the buyer's line. "Mentioned" is not "confirmed": the line is shown so a person can judge it. |
| Rollover | Year by year, how many unused credits are banked with no limit and with a cap, and what the customer pays the year after the contract. |

The capped rule: at most a set share of each year's new credits can roll, oldest credits are used first, a credit rolls once, and nothing carries past the contract.

## What a person still has to do

Decide. The agent points at what to look at. It does not approve, and it does not price waived fees or free services.

## Tests

```bash
python3 -m unittest discover tests
```

One test checks the written-up example: 35% off plus three free months is an effective 51% of the first year, and uncapped rollover leaves $370K banked so year four pays nothing.
