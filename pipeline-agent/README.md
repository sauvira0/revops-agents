# Pipeline agent

Give it the open deals. It checks each one against six rules and shows how much of the pipeline needs a question asked, by rep and by rule.

Rules and arithmetic only. There is no model step, so it runs free and gives the same answer every time.

## Run it

```bash
python3 agent.py
```

That runs on the invented company in [`company/`](../company/). It needs Python 3 and nothing else. For your own files, export the same columns into a folder and pass its path.

## What the report looks like

The start of the run on the sample:

```text
Halden Systems (invented)  pipeline check, as of 2026-11-02

Open pipeline: $6.13M in 80 deals
With at least one flag: $2.02M in 22 deals (33% of the dollars)

By rep, worst first:
  rep       open   flagged  share
  Rep 01   $660K    $365K    55%
  Rep 03   $770K    $405K    53%
  Rep 08   $720K    $300K    42%
  Rep 02   $695K    $275K    40%
  Rep 04   $570K    $150K    26%
  Rep 07   $570K    $145K    25%
  Rep 06   $495K    $105K    21%
  Rep 09   $505K     $95K    19%
  Rep 05   $705K    $115K    16%
  Rep 10   $445K     $65K    15%

Close date in the past: 3 deals, $310K
  D011  Rep 01   $125K  was due 2026-10-25
```

Every name and number is invented.

## The rules

| Rule | Flags a deal when | Sample setting |
| --- | --- | --- |
| Data problem | A date is blank or unreadable | |
| Close date in the past | The deal is open and the date has gone | |
| Stage gate | A late stage has a required field blank | Evaluation needs a champion. Proposal adds an economic buyer. Negotiation adds a next step. |
| Stale | No activity for longer than the limit | 14 days |
| Close date pushed | The date has moved this many times | 2 |
| Stuck in stage | Longer in the stage than its limit | 30, 45, 30 and 21 days |

The settings are in `company/company.json` under `policy`. They are starting points I made up. Set stale days from the usual gap between meetings, and the stage limits from how long won deals sat in each stage.

A deal with two problems counts its dollars once in the totals.

## What a person still has to do

A flag is a question for the rep. Plenty of flagged deals are fine. Someone who knows the deals decides which to close out, and whether a rule that fires too often needs a different threshold.

## Tests

```bash
python3 -m unittest discover tests
```
