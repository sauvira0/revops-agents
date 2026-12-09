"""Reads the company's files for every agent. Swap in your own exports with the same columns."""

from __future__ import annotations

import csv
import json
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


def number(text: str) -> float:
    try:
        return float(text or 0)
    except ValueError:
        return 0.0


def load_csv(path: Path, required: list[str]) -> list[dict]:
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"{path.name}: file not found in {path.parent}")
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        have = reader.fieldnames or []
        for col in required:
            if col not in have:
                raise SystemExit(f"{path.name}: missing column {col}")
        rows = list(reader)
    for row in rows:
        for key in row:
            if key in NUMBERS:
                row[key] = number(row[key])
    return rows


def load_company(folder: Path | None = None) -> dict:
    folder = Path(folder) if folder else HERE
    out = {"company": json.loads((folder / "company.json").read_text())}
    for name, cols in COLUMNS.items():
        out[name] = load_csv(folder / f"{name}.csv", cols)
    return out
