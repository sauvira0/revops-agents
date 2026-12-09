# Pricing agent

Give it the accounts with their seats and their monthly use, and a price per unit. It prices every account both ways and says which to move to the new price now, which to hold, and which need a person.

Rules and arithmetic only. There is no model step, so it runs free and gives the same answer every time.

## Run it

```bash
python3 agent.py
```

That runs on the invented company in [`company/`](../company/). It needs Python 3 and nothing else. For your own files, export the same columns into a folder and pass its path.

## What the report looks like

The start of the run on the sample:

```text
Halden Systems (invented)  seat price against $0.04 a unit, as of 2026-11-02

Revenue a year across 40 accounts:
  today, on seats            $4.82M
  if every account moved     $4.65M  (-3.5%)
  if the rules are followed  $4.80M  (-0.3%)

The rules: new accounts move. Existing accounts move when the bill changes by 10% or less.
Above that a person decides. Below that the account holds until the use problem is worked.

  move: 29   case by case: 5   hold: 6   cannot compare: 0

Hold (would pay much less):
  Account 004   $200K ->   $92K  would pay 54% less; low use per seat is a renewal risk to work first
  Account 001   $168K ->   $58K  would pay 65% less; low use per seat is a renewal risk to work first
  Account 006   $120K ->   $49K  would pay 60% less; low use per seat is a renewal risk to work first
  Account 005    $79K ->   $38K  would pay 53% less; low use per seat is a renewal risk to work first
  Account 002    $72K ->   $36K  would pay 50% less; low use per seat is a renewal risk to work first
  Account 003    $40K ->   $13K  would pay 68% less; low use per seat is a renewal risk to work first

Case by case (would pay much more):
  Account 007   $228K ->  $344K  would pay 51% more
```

Every name and number is invented.

## The rules

- A new account starts on the new price.
- An existing account moves when its bill changes by 10% or less.
- An existing account that would pay more than that is left for a person, case by case.
- An existing account that would pay less than that holds. If its use per seat is low, the report says the renewal is at risk whatever the price.

The report totals revenue three ways: today, if every account moved, and if the rules are followed.

The band, the low-use floor and the unit price are in `company/company.json`.

## The calculator

```bash
python3 agent.py --quote 250000
```

prints a year's price at 250,000 units a month.

## What a person still has to do

The unit price itself, the rules, and every case-by-case account. The agent prices one unit price at a time, so compare prices by running it once for each.

## Tests

```bash
python3 -m unittest discover tests
```
