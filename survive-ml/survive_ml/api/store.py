"""Loads trained artifacts and turns validated input into predictions."""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import sklearn

log = logging.getLogger("survive_ml.api")


@dataclass
class LoadedGame:
    schema: dict
    model: Any  # sklearn Pipeline

    @property
    def fields(self) -> list[dict]:
        return self.schema["fields"]


class ValidationFailed(Exception):
    def __init__(self, errors: list[dict]):
        super().__init__("invalid features")
        self.errors = errors


class ModelStore:
    def __init__(self) -> None:
        self.games: dict[str, LoadedGame] = {}

    def load(self, artifacts_dir: Path) -> None:
        manifest = json.loads((artifacts_dir / "manifest.json").read_text())
        for entry in manifest["games"]:
            game_dir = artifacts_dir / entry["id"]
            schema = json.loads((game_dir / "schema.json").read_text())
            if schema["sklearn_version"] != sklearn.__version__:
                # Pickles are only reliable on the exact sklearn version they were built with.
                log.warning("%s trained with sklearn %s, running %s",
                            entry["id"], schema["sklearn_version"], sklearn.__version__)
            # joblib = pickle = code execution on load. Safe ONLY because artifacts
            # are built into this image by our own pipeline, never user-supplied.
            model = joblib.load(game_dir / "model.joblib")
            self.games[entry["id"]] = LoadedGame(schema=schema, model=model)
            log.info("loaded %s (version %s)", entry["id"], schema["model_version"])

    @property
    def ready(self) -> bool:
        return bool(self.games)

    def predict(self, game_id: str, features: dict[str, Any]) -> dict:
        game = self.games[game_id]
        row = validate(game.fields, features)
        frame = pd.DataFrame([row], columns=[f["name"] for f in game.fields])
        proba = game.model.predict_proba(frame)[0]
        classes = [str(c) for c in game.model.classes_]
        by_value = {c["value"]: c for c in game.schema["classes"]}
        best = max(range(len(classes)), key=lambda i: proba[i])
        outcome = by_value[classes[best]]
        return {
            "game": game_id,
            "model_version": game.schema["model_version"],
            "outcome": outcome["value"],
            "label": outcome["label"],
            "message": outcome["message"],
            "confidence": round(float(proba[best]), 4),
            "probabilities": [
                {"value": c, "label": by_value[c]["label"], "probability": round(float(p), 4)}
                for c, p in zip(classes, proba)
            ],
        }


def validate(fields: list[dict], features: dict[str, Any]) -> dict[str, Any]:
    """Strict validation against the schema. Collects every error, not just the first."""
    errors: list[dict] = []
    known = {f["name"] for f in fields}
    for name in features:
        if name not in known:
            errors.append({"field": name, "error": "unknown field"})

    row: dict[str, Any] = {}
    for f in fields:
        name = f["name"]
        if name not in features or features[name] is None:
            errors.append({"field": name, "error": "required"})
            continue
        value = features[name]
        kind = f["kind"]

        if kind == "boolean":
            if not isinstance(value, bool):
                errors.append({"field": name, "error": "must be true or false"})
                continue
            row[name] = 1.0 if value else 0.0

        elif kind == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors.append({"field": name, "error": "must be a number"})
                continue
            if f.get("min") is not None and value < f["min"]:
                errors.append({"field": name, "error": f"must be >= {f['min']}"})
                continue
            if f.get("max") is not None and value > f["max"]:
                errors.append({"field": name, "error": f"must be <= {f['max']}"})
                continue
            row[name] = float(value)

        elif kind == "category":
            allowed = [o["value"] for o in f["options"]]
            if str(value) not in allowed:
                errors.append({"field": name, "error": f"must be one of {allowed}"})
                continue
            row[name] = str(value)

    if errors:
        raise ValidationFailed(errors)
    return row
