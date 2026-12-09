# RevOps agents

[![tests](https://github.com/sauvira0/revops-agents/actions/workflows/tests.yml/badge.svg)](https://github.com/sauvira0/revops-agents/actions/workflows/tests.yml)

## The Claude RevOps Team

Eight analysts for the person who runs revenue operations. Each one is a Claude Code skill that runs tested code on a set of files and reports what it found. The rules do the arithmetic and Claude writes it up, so the numbers are the same every time.

Nothing is changed, sent or decided without your OK. Every report ends with what a person still decides.

### Try it

1. Clone this repository and open Claude Code in the folder.
2. Say **"run the weekly ops"**.
3. It runs the pipeline check and the forecast on an invented company, writes one note, and asks which of its proposed actions to take.

It needs Python 3 and nothing else. It costs nothing to run beyond your Claude Code session.

### The eight roles

| Role | Say | What comes back |
| --- | --- | --- |
| [Forecast Analyst](forecast-agent/) | "Where will the quarter land?" | A low, middle and high case from 10,000 runs of the open pipeline, and the reps whose commit their stages do not support |
| [Pipeline Hygiene](pipeline-agent/) | "Check the pipeline." | The share of pipeline dollars that needs a question asked, by rep and by rule |
| [Deal Desk](dealdesk-agent/) | "Review this discount request." | What the deal really gives away, who has to approve each term, and the rep's reasons against the buyer's words. Written up in [The customer who pays nothing in year four](https://talalalmani.com/customer-who-pays-nothing.html). |
| [Comp Admin](salescomp-agent/) | "Stress-test the comp plan." | Five tests, each scored 1 to 5, and what to fix first. Written up in [The $200K deal that pays 22%](https://talalalmani.com/the-deal-that-pays-22-percent.html). |
| [Territory and Capacity Planner](capacity-agent/) | "Can we hit next year's number?" | Expected bookings once ramp is counted, hires needed by start quarter, and territories out of balance |
| [Pricing Analyst](pricing-agent/) | "What if we move to consumption pricing?" | Every account priced both ways, sorted into move, hold and case by case |
| [QBR Reporter](qbr-agent/) | "Build the QBR pack." | The quarter's numbers in a pack, with the judgment sections left for you |
| Ops Lead | "Run the weekly ops." | One note for the week and at most five proposed actions |

### What is in here

| Folder | What it holds |
| --- | --- |
| [`CLAUDE.md`](CLAUDE.md) | The operator file: the roles, the weekly rhythm and the rules Claude works under |
| [`.claude/skills/`](.claude/skills/) | One skill per role |
| `*-agent/` | The code behind each role, with its tests and a sample report in its README |
| [`company/`](company/) | The invented company five of the roles read, and how to swap in your own exports |
| [`templates/`](templates/) | The documents the roles fill in |
| [`prompts/`](prompts/) | Each role as one paste for any AI chat, if you do not use Claude Code |

### Your own data

Export the columns listed in [`company/README.md`](company/README.md) into a folder, and tell Claude where it is. If a column is missing, the role says which and stops.

### How I build them

- Rules do the arithmetic. A model is used only for the step that needs reading, and its output never changes a score.
- Every threshold says where it came from.
- Each agent says what a person still has to do.
- No real company's data is in this repository.
- The salescomp-agent and dealdesk-agent READMEs answer five questions: why I built it, which model it uses, what it got wrong, what I changed after testing, and whether I would use the same model again. The same answers are on [my site](https://talalalmani.com/five-questions.html).

Talal Almani · [talalalmani.com](https://talalalmani.com)
