"""Persistent CSV storage for contact records."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.parser import COLUMNS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "contact_cards.csv"


def empty_contacts_df() -> pd.DataFrame:
    return pd.DataFrame(columns=COLUMNS)


def load_contacts_df() -> pd.DataFrame:
    if not CSV_PATH.exists():
        return empty_contacts_df()

    df = pd.read_csv(CSV_PATH, dtype=str).fillna("")
    for column in COLUMNS:
        if column not in df.columns:
            df[column] = ""
    return df[COLUMNS]


def save_contacts_df(df: pd.DataFrame) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output = df[COLUMNS] if not df.empty else empty_contacts_df()
    output.to_csv(CSV_PATH, index=False)


def append_contacts(rows: list[dict[str, str]]) -> pd.DataFrame:
    existing = load_contacts_df()
    if not rows:
        return existing

    updated = pd.concat([existing, pd.DataFrame(rows)], ignore_index=True)
    save_contacts_df(updated)
    return updated[COLUMNS]
