# Sales comp agent

Give it a comp plan, last year's deals and the new quotas. It runs five tests, scores each from 1 to 5, and says which to fix first.

The five tests come from a CaptivateIQ webinar on stress-testing a 2027 comp plan before rollout (9 December 2026, presented by Saxton Archer). The tests and the guideline numbers are theirs. The code, the scoring and the sample data are mine, and CaptivateIQ has not reviewed any of it.

## Run it

```bash
python3 agent.py
```

That runs the invented sample plan in `sample/`. It needs Python 3 and nothing else.

Your own plan:

```bash
python3 agent.py plan.json reps.csv deals.csv
```

Copy the shape of the three files in `sample/`.

## The five tests

| Test | What the agent checks | Where the number comes from |
| --- | --- | --- |
| 60-second | No more than 3 measures. Each at least 15% of target incentive. | Slides. The speaker allowed 3 to 5 measures, so 4 or 5 is a warning. |
| Behavior | Each component and SPIFF pays for one sentence of behavior. What counts does not rest on one field. No rep reaches a cap on last year's deals. | Slides |
| Cost | Pay at 50%, 100% and 150% of quota. Last year's deals run through the new plan. The most stacked deal against 18% and 20% of deal value. A large-deal rule exists. | 50/100/150 from a slide. 18% and 20% were spoken only. |
| Quota | About 90% of reps reach threshold, 60 to 70% reach quota, about 10% reach the excellence point. The top 10% earn 2 to 3 times target incentive. Quotas add up to no more than 5 to 10% over the company number. | Slide |
| Build | Each piece has data that exists today, a crediting rule that says who, when and the split, and a place the rep sees the number. | Slide |

## What is mine, not the webinar's

- The scoring. A test starts at 5, loses 2 for each fail and 1 for each warning, and stops at 1. The webinar described what a 1, a 3 and a 5 look like; it gave no formula.
- The tolerances that turn "about 90%" into a pass or a fail. They are named at the top of `checks.py`.
- "More than two eligibility rules" as the meaning of heavy eligibility.

## The model step

One test needs reading. For each component and SPIFF the agent asks a free model on OpenRouter how a rep could earn the pay without doing the behavior. The answers print as ideas for a person to check. They never move a score.

Set `OPENROUTER_API_KEY` to turn it on. Without a key, or with `--no-model`, the agent skips the step and says so.

## What a person still has to do

The agent cannot ask a rep to explain the plan back, and that is the first test. Each section of the report ends with the step that stays with a person.

## Tests

```bash
python3 -m unittest discover tests
```

One of them checks the webinar's worked example: a $200K deal at a 10% base rate, with a 1.5x accelerator, a 1.25x multi-year multiplier and a 3% SPIFF, pays $43,500, which is 21.75%.

## Sample data

`sample/make_sample.py` writes 20 invented reps and their deals. The sample plan has faults planted in it so each test has something to find.
