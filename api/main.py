from fastapi import FastAPI
from pydantic import BaseModel
from ecu_phish.model import predict

app = FastAPI(title="Ecuador Phish Detector", version="0.1.0")


class PredictRequest(BaseModel):
    url: str


class PredictResponse(BaseModel):
    url: str
    phishing: bool
    confidence: float
    probabilities: dict


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictResponse)
def predict_endpoint(req: PredictRequest):
    result = predict(req.url)
    return {
        "url": req.url,
        "phishing": result["phishing"],
        "confidence": result["confidence"],
        "probabilities": result["probabilities"],
    }
