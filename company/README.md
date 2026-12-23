# The company

Halden Systems is invented. It sells software to other businesses, has ten reps in five territories, and is five weeks into its fourth quarter. Five of the roles read these files.

| File | What is in it |
| --- | --- |
| `company.json` | The date the reports run as of, the targets, the ramp, the unit price and every threshold the checks use |
| `deals.csv` | Open deals for this quarter and next, and the deals closed so far this year |
| `reps.csv` | Each rep's territory, start date and annual quota |
| `accounts.csv` | Customers: seats, seat price, monthly use and a score for how much more they could buy |
| `history.csv` | By quarter and stage, how many deals were open and how many of them were won |

`python3 make_company.py` writes the four CSV files from a fixed seed, so they are the same every time.

## Problems I planted

A clean sample would give the checks nothing to find, so these are in the data on purpose:

- One rep has early-stage deals marked Commit.
- Eight open deals have had no activity for three weeks or more. Three have a close date that has passed, five have been pushed at least twice, and six late-stage deals name no one who can sign.
- The quotas add up to 1.05 times next year's target, under the 1.1 the policy asks for.
- One territory has about 1.6 times the average potential per rep and another has about 0.6.
- Six accounts pay for seats they hardly use, and five use far more than their seat price covers.

## Using your own files

Export the same columns from your CRM into a folder with a `company.json`, and pass that folder to any agent:

```bash
python3 forecast-agent/agent.py path/to/your/folder
```

What it reads:

- Money as `1200`, `1,200` or `$1,200`. A blank counts as 0.
- Dates as `YYYY-MM-DD`, with or without a time. `03/04/2026` could be March or April, so it stops.
- Status as open, won or lost, or `Closed Won` and `Closed Lost`.

If a column is missing or a value can't be read, the agent names the file, row and value, and stops. It never counts a bad value as zero.

The thresholds under `policy` are starting points I made up. A real team would set each from its own history: stale days from the usual gap between meetings, the stage limits from how long won deals sat in each stage.
