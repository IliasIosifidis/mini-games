"""Game definitions: one Game per Kaggle dataset.

A Game declares the user-facing input fields. Those fields are exactly the
model's input columns, so the API and training share one contract and no
feature engineering is duplicated between them. `prepare()` only turns the
raw CSV into those columns at training time (e.g. splitting Cabin into
Deck/Side).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Literal

import pandas as pd

FieldKind = Literal["number", "category", "boolean"]


@dataclass(frozen=True)
class Field:
    name: str
    label: str
    kind: FieldKind
    # number
    min: float | None = None
    max: float | None = None
    step: float | None = None
    # category: allowed values. None = derive from the training data.
    options: list[str] | None = None
    # category: optional pretty names for raw codes (e.g. mushroom "a" -> "almond")
    option_labels: dict[str, str] = field(default_factory=dict)
    help: str | None = None


@dataclass(frozen=True)
class Game:
    id: str
    title: str
    description: str
    csv: str  # file name inside the data directory
    target: str  # column in the prepared frame
    fields: list[Field]
    # class value (as str) -> (display label, message shown to the player)
    outcomes: dict[str, tuple[str, str]]
    prepare: Callable[[pd.DataFrame], pd.DataFrame] = lambda df: df

    @property
    def feature_names(self) -> list[str]:
        return [f.name for f in self.fields]

    def by_kind(self, kind: FieldKind) -> list[str]:
        return [f.name for f in self.fields if f.kind == kind]


def require_columns(df: pd.DataFrame, columns: list[str], game_id: str) -> None:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(
            f"[{game_id}] CSV is missing columns {missing}. "
            f"Found: {list(df.columns)}"
        )


def to_bool(series: pd.Series) -> pd.Series:
    """'True'/'False'/1/0/NaN -> 1.0/0.0/NaN (numeric, so imputers work)."""
    mapping = {"true": 1.0, "false": 0.0, "1": 1.0, "0": 0.0, "1.0": 1.0, "0.0": 0.0}
    return series.map(lambda v: mapping.get(str(v).strip().lower()) if pd.notna(v) else None).astype(float)


def collapse_rare(series: pd.Series, top_n: int, other: str = "Other") -> pd.Series:
    keep = series.value_counts().nlargest(top_n).index
    return series.where(series.isin(keep), other).fillna(other)
