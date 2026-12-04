import pandas as pd

from .base import Field, Game, require_columns


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked", "Survived"]
    require_columns(df, cols, "titanic")
    out = df[cols].copy()
    out["Pclass"] = out["Pclass"].astype(str)
    return out


GAME = Game(
    id="titanic",
    title="Titanic",
    description="April 1912. The ship is sinking. Would you make it to a lifeboat?",
    csv="titanic.csv",
    target="Survived",
    fields=[
        Field("Pclass", "Ticket class", "category", options=["1", "2", "3"],
              option_labels={"1": "First", "2": "Second", "3": "Third"}),
        Field("Sex", "Sex", "category", options=["female", "male"]),
        Field("Age", "Age", "number", min=0, max=100, step=1),
        Field("SibSp", "Siblings / spouses aboard", "number", min=0, max=10, step=1),
        Field("Parch", "Parents / children aboard", "number", min=0, max=10, step=1),
        Field("Fare", "Fare paid (£)", "number", min=0, max=600, step=0.5),
        Field("Embarked", "Port of embarkation", "category", options=["S", "C", "Q"],
              option_labels={"S": "Southampton", "C": "Cherbourg", "Q": "Queenstown"}),
    ],
    outcomes={
        "1": ("Survived", "You found a seat in a lifeboat. Cold, wet, alive."),
        "0": ("Did not survive", "The Atlantic was not kind tonight."),
    },
    prepare=prepare,
)
