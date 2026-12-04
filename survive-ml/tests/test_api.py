import pytest

from survive_ml.games import GAMES

from .conftest import valid_features


def test_probes(client):
    assert client.get("/healthz").json() == {"status": "ok"}
    ready = client.get("/readyz")
    assert ready.status_code == 200
    assert set(ready.json()["games"]) == set(GAMES)


def test_list_games(client):
    games = client.get("/games").json()
    assert {g["id"] for g in games} == set(GAMES)


@pytest.mark.parametrize("game_id", list(GAMES))
def test_schema_and_predict(client, game_id):
    schema = client.get(f"/games/{game_id}").json()
    assert schema["fields"] and schema["classes"] and schema["model_version"]

    r = client.post(f"/games/{game_id}/predict", json={"features": valid_features(schema)})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["outcome"] in {c["value"] for c in schema["classes"]}
    assert body["message"]
    assert abs(sum(p["probability"] for p in body["probabilities"]) - 1) < 1e-3


def test_unknown_game_is_404(client):
    assert client.get("/games/nope").status_code == 404
    assert client.post("/games/nope/predict", json={"features": {}}).status_code == 404


def test_validation_reports_every_error(client):
    schema = client.get("/games/titanic").json()
    features = valid_features(schema)
    features["Age"] = 500            # out of range
    features["Sex"] = "robot"        # not an option
    del features["Fare"]             # missing
    features["Shoes"] = "red"        # unknown
    r = client.post("/games/titanic/predict", json={"features": features})
    assert r.status_code == 422
    errors = {e["field"]: e["error"] for e in r.json()["detail"]}
    assert set(errors) == {"Age", "Sex", "Fare", "Shoes"}


def test_boolean_is_strict(client):
    schema = client.get("/games/spaceship-titanic").json()
    features = valid_features(schema)
    features["VIP"] = "yes"
    r = client.post("/games/spaceship-titanic/predict", json={"features": features})
    assert r.status_code == 422
    assert r.json()["detail"][0]["field"] == "VIP"


def test_got_never_trains_on_leaky_columns():
    assert not {"actual", "pred", "plod", "alive"} & set(GAMES["got"].feature_names)
