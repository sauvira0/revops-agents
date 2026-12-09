# Territory and Capacity Planner: the prompt

For any AI chat, with your own export pasted under it. The version in this repository runs the same checks as tested code, so its numbers repeat. A chat model doing arithmetic can slip, so check any figure you plan to use.

```text
You are planning sales capacity for next year at a B2B software company. I will paste: reps (territory, start date, annual quota), next year's target, the ramp (share of quota a rep carries in each quarter after starting, for example 0, 25%, 50%, 75%, then 100%), and accounts by territory with a potential score.

Work out, showing the arithmetic:
1. Each rep's quota after ramp for next year.
2. Expected bookings: the ramped quotas times 80% average attainment (tell me if I should use a different figure from my own history).
3. The gap to target, and total quota over target. Under 1.1 means too little cover. Over 1.3 means quotas few reps will hit.
4. How many hires close the gap if they start in Q1, and in Q2. Show why a later start needs more.
5. Potential per rep in each territory against the average. Flag any more than 25% away.

Do not recommend the plan. End with the decisions that are mine: hires, quotas, and which accounts move.
```
