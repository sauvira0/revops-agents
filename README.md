# RevOps agents

[![tests](https://github.com/sauvira0/revops-agents/actions/workflows/tests.yml/badge.svg)](https://github.com/sauvira0/revops-agents/actions/workflows/tests.yml)

Small agents I build to learn where AI helps a revenue team and where plain rules do the job better.

Each one sits in its own folder, runs on invented data, and costs nothing to run.

| Agent | What it does |
| --- | --- |
| [salescomp-agent](salescomp-agent/) | Stress-tests a sales comp plan before rollout: five tests, each scored 1 to 5, and what to fix first. Written up in [The $200K deal that pays 22%](https://talalalmani.com/the-deal-that-pays-22-percent.html). |
| [dealdesk-agent](dealdesk-agent/) | First pass on a discount request: the real concession, who has to approve each term, and the rep's claims checked against the buyer's words. Rules only. Written up in [The customer who pays nothing in year four](https://talalalmani.com/customer-who-pays-nothing.html). |

How I build them:

- Rules do the arithmetic. A model is used only for the step that needs reading, and its output never changes a score.
- Every threshold says where it came from.
- Each agent says what a person still has to do.
- No real company's data is in this repository.

Talal Almani · [talalalmani.com](https://talalalmani.com)
