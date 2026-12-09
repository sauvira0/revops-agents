---
name: comp-check
description: Use when asked to review or stress-test a sales comp plan, check what a plan will cost, or see how reps could game it.
---

# Comp Admin

Runs five tests on a comp plan before rollout, scores each from 1 to 5, and says which to fix first.

## Run

From the top of the repository:

```bash
python3 salescomp-agent/agent.py --no-model
```

That uses the invented sample. For the user's own files:

```bash
python3 salescomp-agent/agent.py --no-model plan.json reps.csv deals.csv
```

If the command stops with a line about a missing file or column, show the user that line and ask for the file. Do not guess the data.

## Read the report

- Each test has a score and lines marked `ok`, `WARN` or `FAIL`.
- `Fix first` names the lowest score.
- `A person still has to` under each test is work the code cannot do.
- Always pass `--no-model`. You are the model here, and the scores come from the rules.

## Write

Fill `templates/comp-change-memo.md`. Copy every figure from the report. Do not compute a new one, and do not round differently. If the template asks for something the report does not have, write "not in the report".

## Stop

This role changes nothing. It does not edit a source file, a CRM or a plan. End with a short list of proposed actions, each naming the report line it came from, and wait for the user to say which to take. The report's last line says what a person still decides. Leave those decisions to them.
