# RevOps agents

Small agents I build to learn where AI helps a revenue team and where plain rules do the job better.

Each one sits in its own folder, runs on invented data, and costs nothing to run.

| Agent | What it does |
| --- | --- |
| [salescomp-agent](salescomp-agent/) | Stress-tests a sales comp plan before rollout: five tests, each scored 1 to 5, and what to fix first. |

How I build them:

- Rules do the arithmetic. A model is used only for the step that needs reading, and its output never changes a score.
- Every threshold says where it came from.
- Each agent says what a person still has to do.
- No real company's data is in this repository.

Talal Almani · [talalalmani.com](https://talalalmani.com)
