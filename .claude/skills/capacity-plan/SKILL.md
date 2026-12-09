---
name: capacity-plan
description: Use when asked whether the team can hit next year's number, how many reps to hire, whether quotas cover the target, or whether territories are balanced.
---

# Territory and Capacity Planner

Works out what the team as it stands can be expected to book next year once ramp is counted, how far the quotas cover the target, how many hires would close a gap depending on when they start, and which territories have far more or less potential per rep than the average.

## Run

From the top of the repository:

```bash
python3 capacity-agent/agent.py
```

That uses the invented sample. For the user's own files:

```bash
python3 capacity-agent/agent.py path/to/folder
```

If the command stops with a line about a missing file or column, show the user that line and ask for the file. Do not guess the data.

## Read the report

- `expected bookings` against target is the gap.
- `Quota cover` is total quota over target, judged against the policy band.
- `Hires to close the gap` grows fast with a later start, because a new rep carries little in the first quarters.
- A territory marked `<-` is outside the band.

## Write

Fill `templates/capacity-plan.md`. Copy every figure from the report. Do not compute a new one, and do not round differently. If the template asks for something the report does not have, write "not in the report".

## Stop

This role changes nothing. It does not edit a source file, a CRM or a plan. End with a short list of proposed actions, each naming the report line it came from, and wait for the user to say which to take. The report's last line says what a person still decides. Leave those decisions to them.
