"""Internal prediction API. Called by the Java backend only, never exposed publicly.

    uvicorn survive_ml.api.main:app --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from survive_ml.api.store import ModelStore, ValidationFailed

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"),
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")

store = ModelStore()


@asynccontextmanager
async def lifespan(_: FastAPI):
    store.load(Path(os.getenv("ARTIFACTS_DIR", "artifacts")))
    yield


app = FastAPI(title="survive-ml", version="1.0.0", lifespan=lifespan)


class PredictRequest(BaseModel):
    features: dict[str, Any]


def get_game(game_id: str):
    game = store.games.get(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail=f"unknown game '{game_id}'")
    return game


# --- probes (k8s) -----------------------------------------------------------
@app.get("/healthz", include_in_schema=False)
def healthz() -> dict:
    """Liveness: the process is up. Never checks dependencies."""
    return {"status": "ok"}


@app.get("/readyz", include_in_schema=False)
def readyz():
    """Readiness: models are loaded, safe to receive traffic."""
    if not store.ready:
        return JSONResponse(status_code=503, content={"status": "loading"})
    return {"status": "ready", "games": list(store.games)}


# --- API --------------------------------------------------------------------
@app.get("/games")
def list_games() -> list[dict]:
    return [
        {"id": g.schema["id"], "title": g.schema["title"], "description": g.schema["description"],
         "accuracy": g.schema["metrics"]["accuracy"]}
        for g in store.games.values()
    ]


@app.get("/games/{game_id}")
def game_schema(game_id: str) -> dict:
    return get_game(game_id).schema


@app.post("/games/{game_id}/predict")
def predict(game_id: str, body: PredictRequest):
    get_game(game_id)
    try:
        return store.predict(game_id, body.features)
    except ValidationFailed as e:
        return JSONResponse(status_code=422, content={"detail": e.errors})
