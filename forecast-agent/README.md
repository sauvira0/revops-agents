# Forecast agent

Give it the open pipeline and a few years of history. It says where the quarter is likely to land, with a low and a high case, and which reps have committed more than their stages support.

Rules and arithmetic only. There is no model step, so it runs free and gives the same answer every time.

## Run it

```bash
python3 agent.py
```

That runs on the invented company in [`company/`](../company/). It needs Python 3 and nothing else. For your own files, export the same columns into a folder and pass its path.

## What the report looks like

The start of the run on the sample:

```text
Halden Systems (invented)  forecast for 2026-Q4, as of 2026-11-02

Target $2.40M   Closed so far $580K
Open pipeline closing this quarter: $4.74M in 60 deals

Where the quarter lands in 10,000 runs:
  low (1 run in 10 is worse)    $1.88M
  middle                        $2.23M
  high (1 run in 10 is better)  $2.58M
  chance of reaching target     27%
  the middle is $175K short of target

The reps' own call: closed plus Commit is $1.55M.
```

Every name and number is invented.

## How it works

1. From past quarters it works out how often a deal in each stage was won by quarter end.
2. It adjusts those rates for the time of year, because some quarters close better than others.
3. It plays the open pipeline forward 10,000 times. In each run every deal is won or lost by chance, at its stage's rate. The spread of the totals is the forecast.
4. It runs the same thing for each rep and compares the result with what the rep marked Commit.

The runs use a fixed seed, so the report is the same every time.

## What a person still has to do

The simulation knows stages and history. It knows nothing about any single deal, or about pipeline that has not been created yet. So the number to call stays with a person, and the report's best use is to show which deals to ask about first.

Stage rates from history assume the stages mean today what they meant then. If the stage definitions changed, use only the quarters since.

## Tests

```bash
python3 -m unittest discover tests
```
