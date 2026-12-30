from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Literal
import joblib
import os

app = FastAPI(title="PhishDetect Backend", version="0.1.0")
cors_origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://127.0.0.1:8080,http://localhost:8080").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class AnalyzeRequest(BaseModel):
    text: str
    type: Literal["url", "email"]


class AnalyzeResponse(BaseModel):
    score: int
    indicators: List[str]
    recommendation: str
    level: Literal["safe", "suspicious", "dangerous"]


MODEL_PATH = os.getenv("MODEL_PATH", os.path.join(os.path.dirname(__file__), "model.joblib"))


def simple_features(text: str) -> List[float]:
    t = text.lower()
    features = [
        float("http://" in t),
        float("https://" in t),
        float("@" in t),
        float(".zip" in t or ".exe" in t or ".scr" in t),
        float(any(k in t for k in ["urgent", "verify", "suspended", "confirm", "prize", "winner"])),
        float(any(tld in t for tld in [".tk", ".ml", ".ga", ".cf", ".gq"])),
        float(sum(c.isdigit() for c in t) > 5),
        float("paypal" in t or "apple" in t or "amazon" in t or "microsoft" in t or "google" in t or "facebook" in t),
    ]
    return features


def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None


model = load_model()


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    indicators: List[str] = []

    # Heuristic baseline
    t = req.text
    score = 0
    if "http://" in t:
        indicators.append("Uses unsecure HTTP protocol")
        score += 30
    if "@" in t:
        indicators.append("Contains @ symbol (obfuscation)")
        score += 20
    if any(ext in t.lower() for ext in [".zip", ".exe", ".scr"]):
        indicators.append("Potentially dangerous attachment or extension")
        score += 30
    if any(k in t.lower() for k in ["urgent", "verify", "suspended", "confirm", "prize", "winner"]):
        indicators.append("Pressure/too-good-to-be-true language")
        score += 25

    # ML augmentation (if model present)
    if model is not None:
        x = [simple_features(t)]
        prob = float(model.predict_proba(x)[0][1])
        score = max(score, int(round(prob * 100)))
        if prob > 0.7:
            indicators.append("Model: high phishing likelihood")
        elif prob > 0.4:
            indicators.append("Model: moderate phishing likelihood")
        else:
            indicators.append("Model: low phishing likelihood")

    score = min(100, score)
    if score >= 80:
        level = "dangerous"
        recommendation = "High risk detected. Do not interact. Report immediately."
    elif score >= 40:
        level = "suspicious"
        recommendation = "Suspicious indicators found. Verify before proceeding."
    else:
        level = "safe"
        recommendation = "No immediate threats detected. Stay vigilant."

    return AnalyzeResponse(score=score, indicators=indicators, recommendation=recommendation, level=level)


