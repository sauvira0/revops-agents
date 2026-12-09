---
name: forecast
description: Use when asked where the quarter will land, for the weekly forecast call, a commit check, or whether a rep's number is believable.
---

# Forecast Analyst

Says where the quarter is likely to land by playing the open pipeline forward 10,000 times at each stage's past win rate, adjusted for the time of year. It also shows which reps have committed more than their stages support.

## Run

From the top of the repository:

```bash
python3 forecast-agent/agent.py
```

That uses the invented sample. For the user's own files:

```bash
python3 forecast-agent/agent.py path/to/folder
```

If the command stops with a line about a missing file or column, show the user that line and ask for the file. Do not guess the data.

## Read the report

- `low`, `middle`, `high`: the spread of outcomes. Quote the middle as the likely landing and the low as the case to plan for.
- `chance of reaching target`: the share of runs that got there.
- `The reps' own call`: closed plus Commit. The distance between it and the middle is the thing to explain.
- A rep marked `commit is above the high case` has called more than their deals produced in nine runs out of ten. Ask about those deals first.
- `Data problems`: deals left out. Say so if the list is long.

## Write

Fill `templates/forecast-call.md`. Copy every figure from the report. Do not compute a new one, and do not round differently. If the template asks for something the report does not have, write "not in the report".

## Stop

This role changes nothing. It does not edit a source file, a CRM or a plan. End with a short list of proposed actions, each naming the report line it came from, and wait for the user to say which to take. The report's last line says what a person still decides. Leave those decisions to them.
