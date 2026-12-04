import pandas as pd

from .base import Field, Game, require_columns, to_bool

SPEND = ["RoomService", "FoodCourt", "ShoppingMall", "Spa", "VRDeck"]


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["HomePlanet", "CryoSleep", "Cabin", "Destination", "Age", "VIP", *SPEND, "Transported"]
    require_columns(df, cols, "spaceship-titanic")
    out = df[cols].copy()
    cabin = out.pop("Cabin").str.split("/", expand=True)  # Deck/Num/Side
    out["Deck"] = cabin[0]
    out["Side"] = cabin[2]
    out["CryoSleep"] = to_bool(out["CryoSleep"])
    out["VIP"] = to_bool(out["VIP"])
    out["Transported"] = to_bool(out["Transported"]).astype("Int64").astype(str)
    return out


def spend(name: str, label: str) -> Field:
    return Field(name, label, "number", min=0, max=30000, step=10)


GAME = Game(
    id="spaceship-titanic",
    title="Spaceship Titanic",
    description="Year 2912. A spacetime anomaly hits the ship. Do you stay, or get transported to another dimension?",
    csv="spaceship_titanic.csv",
    target="Transported",
    fields=[
        Field("HomePlanet", "Home planet", "category"),
        Field("CryoSleep", "In cryosleep", "boolean"),
        Field("Deck", "Cabin deck", "category"),
        Field("Side", "Cabin side", "category", option_labels={"P": "Port", "S": "Starboard"}),
        Field("Destination", "Destination", "category"),
        Field("Age", "Age", "number", min=0, max=100, step=1),
        Field("VIP", "VIP service", "boolean"),
        spend("RoomService", "Room service spend"),
        spend("FoodCourt", "Food court spend"),
        spend("ShoppingMall", "Shopping mall spend"),
        spend("Spa", "Spa spend"),
        spend("VRDeck", "VR deck spend"),
    ],
    outcomes={
        "1": ("Transported", "You blink. The stars are different. So is everything else."),
        "0": ("Stayed aboard", "The anomaly passes you by. Back to the buffet."),
    },
    prepare=prepare,
)
