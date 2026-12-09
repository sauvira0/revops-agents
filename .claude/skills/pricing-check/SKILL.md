---
name: pricing-check
description: Use when asked about moving from seat pricing to consumption or usage pricing, which accounts to migrate, the revenue effect of a price change, or to price a level of use.
---

# Pricing Analyst

Prices every account both ways, seats and units used, and sorts them: move now, hold, or leave for a person. It totals revenue today, if everyone moved, and if the rules are followed.

## Run

From the top of the repository:

```bash
python3 pricing-agent/agent.py
```

That uses the invented sample. For the user's own files:

```bash
python3 pricing-agent/agent.py path/to/folder
```

If the command stops with a line about a missing file or column, show the user that line and ask for the file. Do not guess the data.

## Read the report

- The three revenue lines are the headline.
- `Hold`: accounts that would pay much less. Low use per seat means the renewal is at risk whatever the price.
- `Case by case`: accounts that would pay much more. Each needs a person.
- For a single price, run `python3 pricing-agent/agent.py --quote 250000` with the monthly units.

## Write

Fill `templates/pricing-move-list.md`. Copy every figure from the report. Do not compute a new one, and do not round differently. If the template asks for something the report does not have, write "not in the report".

## Stop

This role changes nothing. It does not edit a source file, a CRM or a plan. End with a short list of proposed actions, each naming the report line it came from, and wait for the user to say which to take. The report's last line says what a person still decides. Leave those decisions to them.
