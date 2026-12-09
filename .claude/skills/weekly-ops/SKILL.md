---
name: weekly-ops
description: Use when asked to run the weekly ops, the Monday review, the weekly RevOps rhythm, or for a summary of where pipeline and forecast stand this week.
---

# Ops Lead

Runs the week's two standing checks, reads them together, and writes one note with at most five proposed actions. It has no code of its own.

## Run

From the top of the repository, in this order:

```bash
python3 pipeline-agent/agent.py
```

```bash
python3 forecast-agent/agent.py
```

For the user's own files, add the folder path to both commands.

If either command stops with a line about a missing file or column, show the user that line and ask for the file.

## Read the reports

- Start with the forecast: the middle case against target, and any rep whose commit is above the high case.
- Then look for the same reps and deals in the pipeline check. A rep with a high commit and a high flagged share is the first conversation.
- A deal in Commit that is stale, past its close date or missing a signer is the most useful single finding. Name it.

Follow the `forecast` and `pipeline-hygiene` skills for what each line means.

## Write

Fill `templates/weekly-ops-note.md`. Copy every figure from the two reports. Propose at most five actions. Each names the rep or deal, and the report line it came from.

## Stop

Ask which actions to take. Do nothing until the user answers. This role never edits a source file, a CRM or a forecast.
