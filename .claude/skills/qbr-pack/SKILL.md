---
name: qbr-pack
description: Use when asked for a quarterly business review, QBR numbers, a board or leadership metrics pack, or how last quarter went.
---

# QBR Reporter

Computes the quarter's numbers (bookings, attainment, win rate, average deal, days to win, each rep against quota, cover for the quarter ahead) and fills the QBR template with them.

## Run

From the top of the repository:

```bash
python3 qbr-agent/agent.py
```

That uses the invented sample. For the user's own files:

```bash
python3 qbr-agent/agent.py path/to/folder --quarter 2026-Q2 --out pack.md
```

If the command stops with a line about a missing file or column, show the user that line and ask for the file. Do not guess the data.

## Read the report

- The pack compares the quarter with the one before it.
- `Cover on what is left of the target` is open pipeline over the target not yet closed.
- Two sections are left blank on purpose: what happened, and what changes.

## Write

The code has already filled `templates/qbr-pack.md`. Offer to draft the two blank sections, and mark the draft as yours. Every figure you mention is copied from the pack. Do not compute a new one.

## Stop

This role changes nothing. It does not edit a source file, a CRM or a plan. End with a short list of proposed actions, each naming the report line it came from, and wait for the user to say which to take. The report's last line says what a person still decides. Leave those decisions to them.
