"""Builds synthetic CSVs with the real Kaggle column layouts, trains on them,
and serves the result. Tests check the plumbing, not model quality, so no
Kaggle download (or token) is needed in CI."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from survive_ml import train
from survive_ml.data.hogwarts import generate as generate_hogwarts

N = 300


def _titanic(rng) -> pd.DataFrame:
    return pd.DataFrame({
        "PassengerId": range(N),
        "Pclass": rng.choice([1, 2, 3], N),
        "Name": "x",
        "Sex": rng.choice(["male", "female"], N),
        "Age": np.where(rng.random(N) < 0.2, np.nan, rng.integers(1, 80, N)),
        "SibSp": rng.integers(0, 4, N),
        "Parch": rng.integers(0, 3, N),
        "Fare": rng.uniform(5, 300, N),
        "Embarked": rng.choice(["S", "C", "Q", None], N),
        "Survived": rng.integers(0, 2, N),
    })


def _spaceship(rng) -> pd.DataFrame:
    cabins = [f"{d}/{n}/{s}" for d, n, s in zip(rng.choice(list("ABCDEFGT"), N),
                                               rng.integers(0, 1500, N), rng.choice(["P", "S"], N))]
    df = pd.DataFrame({
        "PassengerId": [f"{i:04d}_01" for i in range(N)],
        "HomePlanet": rng.choice(["Earth", "Europa", "Mars", None], N),
        "CryoSleep": rng.choice(["True", "False", None], N),
        "Cabin": cabins,
        "Destination": rng.choice(["TRAPPIST-1e", "55 Cancri e", "PSO J318.5-22"], N),
        "Age": rng.integers(0, 79, N).astype(float),
        "VIP": rng.choice([True, False], N),
        "Name": "x",
        "Transported": rng.choice([True, False], N),
    })
    for c in ["RoomService", "FoodCourt", "ShoppingMall", "Spa", "VRDeck"]:
        df[c] = rng.uniform(0, 3000, N)
    return df


def _mushroom(rng) -> pd.DataFrame:
    letters = list("abcdefghklmnopsuwyz")
    df = pd.DataFrame({c: rng.choice(letters[:6], N) for c in [
        "odor", "spore-print-color", "gill-color", "cap-color", "ring-type",
        "population", "habitat", "cap-shape"]})
    df["gill-size"] = rng.choice(["b", "n"], N)
    df["bruises"] = rng.choice(["t", "f"], N)
    df["class"] = rng.choice(["e", "p"], N)
    return df


def _got(rng) -> pd.DataFrame:
    df = pd.DataFrame({
        "S.No": range(N), "actual": 0, "pred": 0, "plod": 0.5, "name": "x",
        "male": rng.integers(0, 2, N),
        "house": rng.choice([f"House {i}" for i in range(30)] + [None], N),
        "culture": rng.choice(["Northmen", "Ironborn", "Valyrian", None], N),
        "isNoble": rng.integers(0, 2, N),
        "isMarried": rng.integers(0, 2, N),
        "popularity": rng.random(N),
        "numDeadRelations": rng.integers(0, 10, N),
        "isAlive": rng.integers(0, 2, N),
    })
    for b in ["book1", "book2", "book3", "book4", "book5"]:
        df[b] = rng.integers(0, 2, N)
    return df


@pytest.fixture(scope="session")
def artifacts_dir(tmp_path_factory):
    rng = np.random.default_rng(0)
    data = tmp_path_factory.mktemp("data")
    _titanic(rng).to_csv(data / "titanic.csv", index=False)
    _spaceship(rng).to_csv(data / "spaceship_titanic.csv", index=False)
    _mushroom(rng).to_csv(data / "mushrooms.csv", index=False)
    _got(rng).to_csv(data / "got_characters.csv", index=False)
    generate_hogwarts(N).to_csv(data / "hogwarts.csv", index=False)

    out = tmp_path_factory.mktemp("artifacts")
    assert train.main(["--data-dir", str(data), "--out", str(out)]) == 0
    return out


@pytest.fixture(scope="session")
def client(artifacts_dir):
    import os
    os.environ["ARTIFACTS_DIR"] = str(artifacts_dir)
    from survive_ml.api.main import app
    with TestClient(app) as c:
        yield c


def valid_features(schema: dict) -> dict:
    """Smallest valid input for any game, built from its own schema."""
    out = {}
    for f in schema["fields"]:
        if f["kind"] == "number":
            out[f["name"]] = f["min"]
        elif f["kind"] == "boolean":
            out[f["name"]] = True
        else:
            out[f["name"]] = f["options"][0]["value"]
    return out
