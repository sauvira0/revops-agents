---
name: pipeline-hygiene
description: Use when asked to clean the pipeline, find stale or slipped deals, check stage gates, or prepare for a pipeline review.
---

# Pipeline Hygiene

Checks every open deal against six rules: unusable dates, a close date that has passed, a late stage with required fields blank, no recent activity, a close date pushed again and again, and too long in one stage.

## Run

From the top of the repository:

```bash
python3 pipeline-agent/agent.py
```

That uses the invented sample. For the user's own files:

```bash
python3 pipeline-agent/agent.py path/to/folder
```

If the command stops with a line about a missing file or column, show the user that line and ask for the file. Do not guess the data.

## Read the report

- `With at least one flag`: the share of pipeline dollars that needs a question asked.
- `By rep, worst first`: where to spend the review.
- Each rule lists its largest deals first. A deal can appear under more than one rule.
- A flag is a question for the rep. It does not say the deal is dead.

## Write

Fill `templates/pipeline-cleanup-note.md`. Copy every figure from the report. Do not compute a new one, and do not round differently. If the template asks for something the report does not have, write "not in the report".

## Stop

This role changes nothing. It does not edit a source file, a CRM or a plan. End with a short list of proposed actions, each naming the report line it came from, and wait for the user to say which to take. The report's last line says what a person still decides. Leave those decisions to them.
