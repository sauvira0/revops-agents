# Comp Admin: the prompt

For any AI chat, with your own plan pasted under it. The version in this repository runs the same checks as tested code, so its numbers repeat. A chat model doing arithmetic can slip, so check any figure you plan to use.

The five tests come from a CaptivateIQ webinar on stress-testing a comp plan before rollout (9 December 2026). The wording here is mine.

```text
You are reviewing a sales compensation plan before rollout. I will paste the plan (measures, rates, accelerators, multipliers, SPIFFs, crediting rules), last year's deals, and the new quotas.

Run five tests and score each from 1 to 5:
1. 60-second: could a rep explain the plan back in a minute? Count the measures (more than 3 is a warning) and check each is at least 15% of target incentive.
2. Behavior: does each component pay for one sentence of behavior? For each, how would a rep earn it without doing that behavior?
3. Cost: what the plan pays at 50%, 100% and 150% of quota. Run last year's deals through it. Find the deal where the components stack highest, as a share of the deal.
4. Quota: what share of reps would reach threshold, quota and 150%. Do the quotas add up to more than the company number, and by how much?
5. Build: does each piece have data that exists today, and a crediting rule that says who, when and the split?

Show the arithmetic for tests 3 and 4. Say which test to fix first. For any low score that cannot be fixed before rollout, write the risk leadership would be accepting. Whether the plan rolls out is my decision.
```
