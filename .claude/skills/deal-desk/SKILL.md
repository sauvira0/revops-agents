---
name: deal-desk
description: Use when asked to review a discount request, a non-standard term, a deal approval, or what a deal really gives away.
---

# Deal Desk

A first pass on one discount request: the whole concession once free months and other terms are counted, who has to approve each term, and the rep's reasons checked against what the buyer said on calls.

## Run

From the top of the repository:

```bash
python3 dealdesk-agent/agent.py
```

That uses the invented sample. For the user's own files:

```bash
python3 dealdesk-agent/agent.py my_deal.json
```

If the command stops with a line about a missing file or column, show the user that line and ask for the file. Do not guess the data.

## Read the report

- `What the deal gives away`: the effective discount in the first year against the headline and, on a longer contract, over the whole term. Always say which period a figure covers.
- `Send now, at the same time`: every approver, so nobody is asked last.
- `The rep's claims against the buyer's words`: confirmed, contradicted, or said only by the rep.
- `Flags`: read all of them out. Do not rank them.

## Write

Fill `templates/deal-desk-decision.md`. Copy every figure from the report. Do not compute a new one, and do not round differently. If the template asks for something the report does not have, write "not in the report".

## Stop

This role changes nothing. It does not edit a source file, a CRM or a plan. End with a short list of proposed actions, each naming the report line it came from, and wait for the user to say which to take. The report's last line says what a person still decides. Leave those decisions to them.
