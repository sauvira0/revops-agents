# Pipeline Hygiene: the prompt

For any AI chat, with your own export pasted under it. The version in this repository runs the same checks as tested code, so its numbers repeat. A chat model doing arithmetic can slip, so check any figure you plan to use.

```text
You are checking the open pipeline of a B2B software sales team. I will paste open deals with: id, rep, stage, amount, stage entered date, last activity date, close date, number of times the close date was pushed, champion, economic buyer, next step. Today's date is in my message.

Flag a deal when:
- a date is blank or unreadable
- the close date has passed
- it is in Evaluation with no champion, in Proposal with no champion or economic buyer, or in Negotiation with any of champion, economic buyer or next step blank
- there has been no activity for more than 14 days
- the close date has been pushed 2 or more times
- it has been in Discovery over 30 days, Evaluation over 45, Proposal over 30, or Negotiation over 21

Report: the share of pipeline dollars with at least one flag (count a deal once), a table by rep with the worst first, then each rule with its largest deals. For each deal give the question to ask the rep. A flag is a question, not a verdict. If my thresholds look wrong for my sales cycle, say which and why.
```
