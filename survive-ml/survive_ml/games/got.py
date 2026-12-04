import pandas as pd

from .base import Field, Game, collapse_rare, require_columns

BOOKS = ["book1", "book2", "book3", "book4", "book5"]
BOOK_TITLES = ["A Game of Thrones", "A Clash of Kings", "A Storm of Swords",
               "A Feast for Crows", "A Dance with Dragons"]


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    # character-predictions.csv also has 'actual', 'pred', 'plod', 'alive':
    # those are the original author's predictions/labels -> target leakage, never use them.
    cols = ["male", "house", "culture", "isNoble", "isMarried", "popularity",
            "numDeadRelations", *BOOKS, "isAlive"]
    require_columns(df, cols, "got")
    out = df[cols].copy()
    out["house"] = collapse_rare(out["house"], top_n=15)
    out["culture"] = collapse_rare(out["culture"], top_n=12)
    for c in ["male", "isNoble", "isMarried", *BOOKS]:
        out[c] = out[c].astype(float)
    out["isAlive"] = out["isAlive"].astype(int).astype(str)
    return out


GAME = Game(
    id="got",
    title="Valar Morghulis",
    description="Westeros. Winter is coming. Will you survive the game of thrones?",
    csv="got_characters.csv",
    target="isAlive",
    fields=[
        Field("male", "Male", "boolean"),
        Field("house", "House", "category", help="Rare houses are grouped as 'Other'"),
        Field("culture", "Culture", "category"),
        Field("isNoble", "Noble", "boolean"),
        Field("isMarried", "Married", "boolean"),
        Field("popularity", "Popularity (0-1)", "number", min=0, max=1, step=0.01),
        Field("numDeadRelations", "Dead relatives", "number", min=0, max=20, step=1),
        *[Field(b, f"Appears in {t}", "boolean") for b, t in zip(BOOKS, BOOK_TITLES)],
    ],
    outcomes={
        "1": ("Alive", "You survive. For now. The books aren't finished."),
        "0": ("Dead", "What is dead may never die... but you definitely did."),
    },
    prepare=prepare,
)
