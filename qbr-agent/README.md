# QBR agent

Give it the deals and the reps. It computes the quarter's numbers and fills a review pack, with the two sections that need judgment left blank.

Rules and arithmetic only. There is no model step, so it runs free and gives the same answer every time.

## Run it

```bash
python3 agent.py
```

That runs on the invented company in [`company/`](../company/). It needs Python 3 and nothing else. For your own files, export the same columns into a folder and pass its path.

## What the report looks like

The start of the run on the sample:

```text
# Halden Systems (invented): 2026-Q3 business review

Numbers as of 2026-11-02. Every figure below was computed from the deal and rep files.

## The quarter

| | 2026-Q3 | 2026-Q2 |
| --- | --- | --- |
| Bookings | $2.18M | $2.19M |
| Target | $2.40M | |
| Attainment | 91% | |
| Deals won | 16 | 18 |
| Deals lost | 14 | 17 |
| Win rate | 53% | 51% |
| Average deal | $136K | $122K |
| Days from created to won (median) | 77 | 79 |

## By rep

| Rep | Bookings | Quota | Attainment |
| --- | --- | --- | --- |
| Rep 01 | $640K | $250K | 256% |
| Rep 03 | $540K | $250K | 216% |
| Rep 07 | $305K | $250K | 122% |
```

Every name and number is invented.

## What it computes

For the quarter and the one before it: bookings, deals won and lost, win rate, average deal, and the median days from created to won. Then bookings against target, each rep against a quarter of their annual quota, and for the quarter ahead the open pipeline over the target still to close.

Reps hired after the quarter are left out. A ratio with nothing under it prints as n/a.

The pack is `templates/qbr-pack.md` with the numbers filled in. Change the template and the agent fills your version. A placeholder it does not know stops the run and names itself.

```bash
python3 agent.py --quarter 2026-Q2 --out pack.md
```

## What a person still has to do

Write what happened and what changes next quarter. The agent treats the target and each rep's quota as the same every quarter, so a team with seasonal targets needs to put its own in.

## Tests

```bash
python3 -m unittest discover tests
```
