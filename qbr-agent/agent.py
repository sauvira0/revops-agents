"""QBR Reporter: the quarter's numbers in a pack a person finishes. Rules only, no model.

    python3 agent.py                          # last full quarter of the invented company
    python3 agent.py path/to/folder           # your own files, same columns
    python3 agent.py --quarter 2026-Q2        # another quarter
    python3 agent.py --out pack.md            # write the pack to a file
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "company"))

import checks  # noqa: E402
import loader  # noqa: E402

TEMPLATE = HERE.parent / "templates" / "qbr-pack.md"
KINDS = {"bookings": "money", "avg_deal": "money", "win_rate": "pct", "cycle_days": "days", "won": "count", "lost": "count"}
CLOSING = "A person still decides: the story, and what changes next quarter."


def rep_table(rows: list[dict]) -> str:
    if not rows:
        return "No reps in the file."
    lines = ["| Rep | Bookings | Quota | Attainment |", "| --- | --- | --- | --- |"]
    for r in rows:
        lines.append(f"| {r['rep']} | {checks.fmt(r['bookings'], 'money')} | {checks.fmt(r['quota'], 'money')} | {checks.fmt(r['attainment'], 'pct')} |")
    return "\n".join(lines)


def pack(c: dict, quarter: str | None = None, template: str | None = None) -> str:
    co = c["company"]
    quarter = quarter or checks.previous(co["quarter"])
    m = checks.metrics(c["deals"], c["reps"], co, quarter)
    words = {"company": co["name"], "as_of": co["as_of"], "quarter": quarter, "prev_quarter": m["prev_quarter"],
             "next_quarter": m["next_quarter"], "target": checks.fmt(m["target"] or None, "money"),
             "attainment": checks.fmt(m["attainment"], "pct"), "next_closed": checks.fmt(m["next_closed"], "money"),
             "next_pipeline": checks.fmt(m["next_pipeline"], "money"), "coverage": checks.fmt(m["coverage"], "times"),
             "rep_table": rep_table(m["by_rep"])}
    for key, kind in KINDS.items():
        words[key] = checks.fmt(m[key], kind)
        words[f"prev_{key}"] = checks.fmt(m[f"prev_{key}"], kind)
    text = checks.fill(template if template is not None else TEMPLATE.read_text(), words)
    return text.rstrip() + "\n\n" + CLOSING


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--quarter")
    ap.add_argument("--out")
    a = ap.parse_args()
    text = pack(loader.load_company(a.folder), a.quarter)
    if a.out:
        Path(a.out).write_text(text + "\n")
        print(f"Wrote {a.out}")
        print(CLOSING)
    else:
        print(text)
