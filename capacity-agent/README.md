# Capacity agent

Give it the reps, next year's target and the accounts by territory. It says what the team as it stands can be expected to book, how many hires would close a gap, and which territories are out of balance.

Rules and arithmetic only. There is no model step, so it runs free and gives the same answer every time.

## Run it

```bash
python3 agent.py
```

That runs on the invented company in [`company/`](../company/). It needs Python 3 and nothing else. For your own files, export the same columns into a folder and pass its path.

## What the report looks like

The start of the run on the sample:

```text
Halden Systems (invented)  capacity for 2027, as of 2026-11-02

Target $9.50M   Reps 10   Quota assigned $10.00M

What the team can be expected to book (ramp counted, 80% of quota on average):
  quota after ramp   $9.44M
  expected bookings  $7.55M
  against target     $1.95M short

Still ramping next year:
  Rep 09  started 2026-07-06  carries $812K of $1.00M
  Rep 10  started 2026-10-05  carries $625K of $1.00M

Quota cover: 1.05 times target, below the 1.1 to 1.3 policy

Hires to close the gap, at the average quota of $1.00M:
  starting in Q1: 7
  starting in Q2: 13
  starting in Q3: 39

Territories (flag when more than 25% from the average potential per rep):
  territory  reps  potential  per rep  vs average
```

Every name and number is invented.

## How it works

- **Ramp.** A new rep carries a share of quota that grows each quarter: nothing in the first, then 25%, 50%, 75%, then all of it. Tenure counts in whole quarters.
- **Expected bookings.** Quota after ramp, times the share of quota the team books on average (80% in the sample).
- **Quota cover.** Total quota over target. The sample policy wants 1.1 to 1.3.
- **Hires.** How many reps at the average quota close the gap inside the year, by start quarter. A later start needs many more.
- **Territories.** Potential per rep in each territory against the average. More than 25% away is flagged.

Every setting is in `company/company.json`. Use your own ramp and attainment from past cohorts.

## What a person still has to do

The potential score is whatever the account file says it is, and the result is only as good as that score. The hiring plan, the quotas and which accounts move between territories are decisions for a person.

## Tests

```bash
python3 -m unittest discover tests
```
