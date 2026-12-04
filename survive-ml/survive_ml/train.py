"""Train every game and write artifacts the API serves.

    python -m survive_ml.train --data-dir data --out artifacts
    python -m survive_ml.train --games titanic mushroom --min-accuracy 0.75

Per game it writes:
    artifacts/<game>/model.joblib   sklearn Pipeline (preprocessing + model)
    artifacts/<game>/schema.json    the public contract: fields, options, classes, metrics
plus artifacts/manifest.json listing what was trained.

--min-accuracy turns this into a CI quality gate: exit code 1 if any model is worse.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from survive_ml.games import GAMES, Game

log = logging.getLogger("survive_ml.train")
SEED = 42


def build_pipeline(game: Game) -> Pipeline:
    cats = game.by_kind("category")
    nums = game.by_kind("number") + game.by_kind("boolean")
    pre = ColumnTransformer([
        ("cat", Pipeline([
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), cats),
        ("num", SimpleImputer(strategy="median"), nums),
    ], sparse_threshold=0)
    return Pipeline([
        ("pre", pre),
        ("model", HistGradientBoostingClassifier(random_state=SEED)),
    ])


def load_xy(game: Game, data_dir: Path) -> tuple[pd.DataFrame, pd.Series]:
    raw = pd.read_csv(data_dir / game.csv)
    df = game.prepare(raw)
    df = df[df[game.target].notna() & (df[game.target].astype(str) != "<NA>")]
    X = df[game.feature_names].copy()
    for c in game.by_kind("category"):
        X[c] = X[c].where(X[c].isna(), X[c].astype(str)).astype(object)
    y = df[game.target].astype(str)
    return X, y


def build_schema(game: Game, X: pd.DataFrame, classes: list[str], metrics: dict, model_hash: str) -> dict:
    fields = []
    for f in game.fields:
        entry = {"name": f.name, "label": f.label, "kind": f.kind}
        if f.kind == "number":
            entry.update({"min": f.min, "max": f.max, "step": f.step})
        if f.kind == "category":
            values = f.options or sorted(X[f.name].dropna().unique().tolist())
            entry["options"] = [{"value": v, "label": f.option_labels.get(v, v)} for v in values]
        if f.help:
            entry["help"] = f.help
        fields.append(entry)
    unknown = set(classes) - set(game.outcomes)
    if unknown:
        raise ValueError(f"[{game.id}] classes {unknown} have no entry in Game.outcomes")
    return {
        "id": game.id,
        "title": game.title,
        "description": game.description,
        "fields": fields,
        "classes": [
            {"value": c, "label": game.outcomes[c][0], "message": game.outcomes[c][1]}
            for c in classes
        ],
        "metrics": metrics,
        "model_version": model_hash,
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sklearn_version": sklearn.__version__,
    }


def train_game(game: Game, data_dir: Path, out_dir: Path) -> dict:
    X, y = load_xy(game, data_dir)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y)

    pipe = build_pipeline(game).fit(X_tr, y_tr)
    pred = pipe.predict(X_te)
    metrics = {
        "accuracy": round(float(accuracy_score(y_te, pred)), 4),
        "f1_macro": round(float(f1_score(y_te, pred, average="macro")), 4),
        "n_train": len(X_tr),
        "n_test": len(X_te),
    }

    # Holdout gave us honest metrics; now refit on everything for the served model.
    final = build_pipeline(game).fit(X, y)

    game_dir = out_dir / game.id
    game_dir.mkdir(parents=True, exist_ok=True)
    model_path = game_dir / "model.joblib"
    joblib.dump(final, model_path)
    model_hash = hashlib.sha256(model_path.read_bytes()).hexdigest()[:12]

    classes = [str(c) for c in final.classes_]
    schema = build_schema(game, X, classes, metrics, model_hash)
    (game_dir / "schema.json").write_text(json.dumps(schema, indent=2))
    log.info("%-18s acc=%.3f f1=%.3f n=%d version=%s",
             game.id, metrics["accuracy"], metrics["f1_macro"], len(X), model_hash)
    return {"id": game.id, "model_version": model_hash, **metrics}


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("artifacts"))
    parser.add_argument("--games", nargs="*", default=list(GAMES), choices=list(GAMES))
    parser.add_argument("--min-accuracy", type=float, default=0.0)
    args = parser.parse_args(argv)

    args.out.mkdir(parents=True, exist_ok=True)
    results = [train_game(GAMES[g], args.data_dir, args.out) for g in args.games]
    (args.out / "manifest.json").write_text(json.dumps({"games": results}, indent=2))

    failed = [r["id"] for r in results if r["accuracy"] < args.min_accuracy]
    if failed:
        log.error("Below --min-accuracy %.2f: %s", args.min_accuracy, failed)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
