"""Item store (RESEARCH_RULES.md v6 §9.2): one row per value, with the four timestamps.

Columns (ITEM_COLUMNS). 'first_known' (= publication time, UTC) is what engine.pit.information_state reads;
'source' = series name and 'period' = event period are its grouping keys. Parquet per source in data/items/.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ITEMS = Path(__file__).resolve().parents[2] / "data" / "items"
ITEM_COLUMNS = ["item_id", "src_id", "source", "kind", "region", "currency", "period", "value", "unit",
                "first_known", "publication_time_quality", "scheduled_time", "collection_time",
                "vintage", "raw_ref", "parser_version"]
QUALITY = {"exact", "scheduled", "date-only", "conservative", "consensus-as-scraped"}
KINDS = {"first_print", "revision", "nowcast", "consensus", "decision", "event"}


def validate(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in ITEM_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"missing item columns: {missing}")
    if getattr(df["first_known"].dt, "tz", None) is None:
        raise ValueError("first_known must be tz-aware UTC")
    bad = set(df["publication_time_quality"]) - QUALITY
    if bad:
        raise ValueError(f"unknown publication_time_quality {bad}")
    bad = set(df["kind"]) - KINDS
    if bad:
        raise ValueError(f"unknown kind {bad}")
    if df["item_id"].duplicated().any():
        raise ValueError("duplicate item_id")
    return df[ITEM_COLUMNS]


def save(df: pd.DataFrame, name: str, root: Path = ITEMS) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    p = root / f"{name}.parquet"
    validate(df).sort_values("first_known").to_parquet(p, index=False)
    return p


def load(names: list[str] | None = None, root: Path = ITEMS) -> pd.DataFrame:
    files = sorted(root.glob("*.parquet")) if names is None else [root / f"{n}.parquet" for n in names]
    return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True).sort_values("first_known")
