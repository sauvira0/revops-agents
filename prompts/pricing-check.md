# Pricing Analyst: the prompt

For any AI chat, with your own export pasted under it. The version in this repository runs the same checks as tested code, so its numbers repeat. A chat model doing arithmetic can slip, so check any figure you plan to use.

```text
You are analysing a move from a price per seat to a price per unit used, for a B2B software company. I will paste accounts (seats, monthly seat price, monthly units used, new or existing) and the proposed unit price.

For each account work out the yearly bill both ways and the change. Then sort:
- New accounts: move.
- Existing accounts where the bill changes by 10% or less: move.
- Existing accounts that would pay more than 10% more: case by case.
- Existing accounts that would pay more than 10% less: hold. If use per seat is low, say the renewal is at risk whatever the price.

Report total yearly revenue today, if every account moved, and if these rules are followed. List the hold and case-by-case accounts with the largest first. Then tell me what the pattern says about the unit price. The price, the rules and each case-by-case account are my decisions.
```
