# survive-ml

Training + **internal** prediction API for the SurviveOrDie mini-games.
Only the Java backend calls this service; it is never exposed outside the cluster.

| Game | Dataset | Type |
|---|---|---|
| `titanic` | Kaggle competition `titanic` | binary |
| `spaceship-titanic` | Kaggle competition `spaceship-titanic` | binary |
| `mushroom` | Kaggle `uciml/mushroom-classification` | binary |
| `got` | Kaggle `mylesoneill/game-of-thrones` (character-predictions) | binary |
| `hogwarts` | synthetic, generated (`survive_ml/data/hogwarts.py`) | 4-class |

## How it fits together

- Each game is one module in `survive_ml/games/`. Its `fields` are both the
  model's input columns and the public input contract, so training and serving
  can't drift apart.
- `python -m survive_ml.train` fits a scikit-learn `Pipeline` per game
  (impute + one-hot + `HistGradientBoostingClassifier`) and writes
  `artifacts/<game>/model.joblib` + `schema.json`.
- `schema.json` drives everything downstream: Java validates against it, Vue
  renders the game form from it. Adding a game = new module, retrain, redeploy.
- `model_version` (hash of the model file) is returned with every prediction,
  so stored results can be traced to the exact model that produced them.

## API

| Method | Path | |
|---|---|---|
| GET | `/healthz` | liveness probe |
| GET | `/readyz` | readiness probe (503 until models are loaded) |
| GET | `/games` | list games |
| GET | `/games/{id}` | schema: fields, options, classes, metrics |
| POST | `/games/{id}/predict` | `{"features": {...}}` → outcome, message, probabilities |

Invalid input → `422` listing **every** bad field. Interactive docs at `/docs`.

## Run locally

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
pytest                                   # synthetic data, no Kaggle needed
./scripts/download_data.sh               # needs a Kaggle token, see the script
python -m survive_ml.train --min-accuracy 0.70
uvicorn survive_ml.api.main:app --reload
```

## Container

```bash
podman build -t survive-ml:dev .         # ./data must be populated
podman run --rm -p 8000:8000 survive-ml:dev
```

Multi-stage: stage 1 trains (and fails the build under `--min-accuracy`),
stage 2 ships only the code and artifacts on UBI 9, running as UID 1001.

## Notes / decisions

- **joblib, not ONNX.** No export step, and no conversion bugs (the old
  RandomForest → ONNX path silently produced wrong probabilities).
  The cost: a pickle is code, so artifacts are built inside the image by our
  own pipeline and never loaded from anywhere else, and they only work on the
  sklearn version they were built with (the image pins that by construction).
- **Kaggle data is never committed** (`.gitignore`). CI will download it with
  `KAGGLE_USERNAME`/`KAGGLE_KEY` secrets.
- **GoT target leakage:** the CSV ships the original author's predictions
  (`pred`, `plod`, `actual`, `alive`). They are never used as features.
