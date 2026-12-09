# QBR Reporter: the prompt

For any AI chat, with your own export pasted under it. The version in this repository runs the same checks as tested code, so its numbers repeat. A chat model doing arithmetic can slip, so check any figure you plan to use.

```text
You are preparing the numbers for a quarterly business review at a B2B software company. I will paste closed and open deals (rep, amount, status, created date, closed date, expected close date), reps with annual quotas, the quarter's target, and which quarter to report.

Compute for the quarter and for the one before it: bookings, deals won and lost, win rate, average deal, and the median days from created to won. Then bookings against target, each rep against a quarter of their annual quota (leave out reps hired after the quarter), and for the quarter ahead: closed so far, open pipeline closing in it, and that pipeline over the target still to close.

Put it in one table for the quarter, one for the reps, and three lines for the quarter ahead. Show "n/a" where a ratio has nothing under it. Leave two headings empty for me: what happened, and what we change next quarter. Do not write the story for me unless I ask.
```
