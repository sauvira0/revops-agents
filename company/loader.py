"""Reads the company's files for every agent. Swap in your own exports with the same columns."""

from __future__ import annotations

import csv
import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent

COLUMNS = {
    "deals": ["deal_id", "account", "rep", "stage", "amount", "created_date", "stage_entered_date",
              "last_activity_date", "close_date", "close_date_pushes", "forecast_category",
              "champion", "economic_buyer", "next_step", "status", "closed_date"],
    "reps": ["rep", "territory", "start_date", "quota"],
    "accounts": ["account", "territory", "segment", "is_new", "seats", "seat_price", "monthly_units", "potential"],
    "history": ["quarter", "stage", "deals", "won"],
}
NUMBERS = {"amount", "quota", "seats", "seat_price", "monthly_units", "potential", "close_date_pushes", "deals", "won"}
DATES = {"created_date", "stage_entered_date", "last_activity_date", "close_date", "closed_date", "start_date"}
STATUSES = {"open": "open", "won": "won", "closed won": "won", "lost": "lost", "closed lost": "lost"}
MAX_PROBLEMS = 5


# Every reader below raises ValueError on something it cannot read. Guessing, or counting it as zero,
# would give a report that looks fine and is wrong.

def number(text: str) -> float:
    """1200, 1,200.50, $1,200, US$1,200 and ($300) for a negative. A blank is 0."""
    raw = (text or "").strip()
    if not raw:
        return 0.0
    negative = raw.startswith("(") and raw.endswith(")")
    plain = re.sub(r"^(-?)(?:[A-Z]{1,3}(?=[ $€£]))? ?[$€£]? ?", r"\1", raw.strip("()"))
    if not re.fullmatch(r"-?(?:\d{1,3}(?:,\d{3})+|\d+)?(?:\.\d+)?", plain) or not re.search(r"\d", plain):
        raise ValueError(f'cannot read "{raw}" as a number')
    value = float(plain.replace(",", ""))
    return -value if negative else value


def day(text: str) -> str:
    """YYYY-MM-DD, with or without a time after it. 03/04/2026 could be March or April, so it stops."""
    raw = (text or "").strip()
    if not raw:
        return ""
    try:
        if not re.match(r"\d{4}-\d{2}-\d{2}(?:[T ]|$)", raw):
            raise ValueError
        return date.fromisoformat(raw[:10]).isoformat()
    except ValueError:
        raise ValueError(f'"{raw}" is not a date written as YYYY-MM-DD') from None


def status(text: str) -> str:
    key = re.sub(r"[\s_-]+", " ", (text or "").strip().lower())
    if key not in STATUSES:
        raise ValueError(f'unknown status "{text}"; use open, won or lost')
    return STATUSES[key]


def read_row(row: dict) -> list[str]:
    """Cleans one row in place. Returns what it could not read."""
    problems = []
    for key in row:
        read = number if key in NUMBERS else day if key in DATES else status if key == "status" else None
        if read:
            try:
                row[key] = read(row[key])
            except ValueError as e:
                problems.append(f"{key}: {e}")
    if row.get("status") in ("won", "lost") and row.get("closed_date") == "":
        problems.append(f"closed_date: blank on a {row['status']} deal")
    return problems


def load_csv(path: Path, required: list[str]) -> list[dict]:
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"{path.name}: file not found in {path.parent}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        have = reader.fieldnames or []
        for col in required:
            if col not in have:
                raise SystemExit(f"{path.name}: missing column {col}")
        rows = list(reader)
    problems = [f"  row {line}, {p}" for line, row in enumerate(rows, start=2) for p in read_row(row)]
    if problems:
        more = len(problems) - MAX_PROBLEMS
        raise SystemExit("\n".join([f"{path.name}: {len(problems)} value(s) to fix before this can run", *problems[:MAX_PROBLEMS]]
                                   + ([f"  and {more} more"] if more > 0 else [])))
    return rows


def load_company(folder: Path | None = None) -> dict:
    folder = Path(folder) if folder else HERE
    out = {"company": json.loads((folder / "company.json").read_text())}
    for name, cols in COLUMNS.items():
        out[name] = load_csv(folder / f"{name}.csv", cols)
    return out
