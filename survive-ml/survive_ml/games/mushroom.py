import pandas as pd

from .base import Field, Game, require_columns

# Codes from the UCI Mushroom dataset documentation (Kaggle: uciml/mushroom-classification)
COLORS = {"n": "brown", "b": "buff", "c": "cinnamon", "g": "gray", "r": "green", "p": "pink",
          "u": "purple", "e": "red", "w": "white", "y": "yellow", "h": "chocolate",
          "k": "black", "o": "orange"}

FIELDS = [
    Field("odor", "Odor", "category", option_labels={
        "a": "almond", "l": "anise", "c": "creosote", "y": "fishy", "f": "foul",
        "m": "musty", "n": "none", "p": "pungent", "s": "spicy"}),
    Field("spore-print-color", "Spore print color", "category", option_labels=COLORS),
    Field("gill-size", "Gill size", "category", option_labels={"b": "broad", "n": "narrow"}),
    Field("gill-color", "Gill color", "category", option_labels=COLORS),
    Field("cap-color", "Cap color", "category", option_labels=COLORS),
    Field("bruises", "Bruises when touched", "boolean"),
    Field("ring-type", "Ring type", "category", option_labels={
        "c": "cobwebby", "e": "evanescent", "f": "flaring", "l": "large",
        "n": "none", "p": "pendant", "s": "sheathing", "z": "zone"}),
    Field("population", "Population", "category", option_labels={
        "a": "abundant", "c": "clustered", "n": "numerous", "s": "scattered",
        "v": "several", "y": "solitary"}),
    Field("habitat", "Habitat", "category", option_labels={
        "g": "grasses", "l": "leaves", "m": "meadows", "p": "paths",
        "u": "urban", "w": "waste", "d": "woods"}),
]


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    cols = [f.name for f in FIELDS] + ["class"]
    require_columns(df, cols, "mushroom")
    out = df[cols].copy()
    out["bruises"] = out["bruises"].map({"t": 1.0, "f": 0.0}).astype(float)
    out["class"] = out["class"].map({"e": "edible", "p": "poisonous"})
    return out


GAME = Game(
    id="mushroom",
    title="Forage or Perish",
    description="You're lost in the woods and starving. You find a mushroom. Do you eat it?",
    csv="mushrooms.csv",
    target="class",
    fields=FIELDS,
    outcomes={
        "edible": ("Edible", "Earthy, a bit chewy. You live to forage another day."),
        "poisonous": ("Poisonous", "Your last thought: 'it looked so friendly'."),
    },
    prepare=prepare,
)
