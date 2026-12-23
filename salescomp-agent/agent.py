"""Stress-test a sales comp plan before rollout.

    python3 agent.py                      the invented sample plan
    python3 agent.py plan.json reps.csv deals.csv
    python3 agent.py --no-model           skip the model step
    python3 agent.py --json               machine-readable output
"""
import csv
import json
import os
import sys

import checks
import gaming

HERE = os.path.dirname(os.path.abspath(__file__))
MARK = {"pass": "ok  ", "warn": "WARN", "fail": "FAIL", "info": "    "}


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def report(result, ideas, model_note):
    lines = [result["plan"], ""]
    for r in result["results"]:
        lines.append(f"{r['test']} test: {r['score']} out of 5")
        for f in r["findings"]:
            lines.append(f"  {MARK[f['status']]} {f['text']}")
        if r["test"] == "Behavior":
            for name, found in (ideas or {}).items():
                for idea in found:
                    lines.append(f"  idea {name}: {idea}")
            lines.append(f"       ({model_note})")
        lines.append(f"  A person still has to: {r['human_step']}")
        lines.append("")
    first = result["fix_first"]
    if result["lowest"] == 5:
        lines.append("Nothing scored below 5. Leave it alone.")
    elif len(first) == 1:
        lines.append(f"Fix first: {first[0]} ({result['lowest']} out of 5).")
    else:
        lines.append(f"Tied lowest at {result['lowest']} out of 5: {', '.join(first)}. "
                     "Start with the one that affects revenue most.")
    lines.append("If a low score cannot be fixed before rollout, write the risk down "
                 "so leadership accepts it first.")
    lines.append("")
    lines.append("A person still decides: whether the plan rolls out as written.")
    return "\n".join(lines)


def main(argv):
    flags = {a for a in argv if a.startswith("--")}
    paths = [a for a in argv if not a.startswith("--")]
    if len(paths) not in (0, 3):
        sys.exit(__doc__)
    if not paths:
        paths = [os.path.join(HERE, "sample", name) for name in ("plan.json", "reps.csv", "deals.csv")]
    with open(paths[0]) as f:
        plan = json.load(f)
    result = checks.run_all(plan, read_csv(paths[1]), read_csv(paths[2]))

    ideas = None
    if "--no-model" in flags:
        model_note = "model step skipped: --no-model"
    elif not os.environ.get("OPENROUTER_API_KEY"):
        model_note = "model step skipped: no OPENROUTER_API_KEY set"
    else:
        try:
            ideas = gaming.ways_to_game(plan)
            model_note = f"ideas from {gaming.MODEL}; unchecked, and they do not move the score"
        except Exception as error:      # the rules still stand if the model is down
            model_note = f"model step failed: {error}"

    if "--json" in flags:
        print(json.dumps({**result, "ideas": ideas, "model_note": model_note}, indent=2))
    else:
        print(report(result, ideas, model_note))


if __name__ == "__main__":
    main(sys.argv[1:])
