from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from ecu_phish.model import load_model, predict as _predict

_MODEL = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _MODEL
    _MODEL = load_model()
    yield
    _MODEL = None


app = FastAPI(title="Ecuador Phish Detector", version="0.2.0", lifespan=lifespan)


class PredictRequest(BaseModel):
    url: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict_endpoint(req: PredictRequest):
    result = _predict(req.url, _MODEL)
    return {"url": req.url, **result}
