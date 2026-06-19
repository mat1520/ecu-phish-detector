from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.utils.class_weight import compute_sample_weight

from .features import extract_features

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
MODELS_DIR = DATA_DIR / "models"


def _url_to_feature_vector(urls):
    rows = [list(extract_features(u).values()) for u in urls]
    return np.array(rows, dtype=float)


def train(urls, labels):
    if not urls or not labels:
        raise ValueError("urls and labels must not be empty")
    if len(urls) != len(labels):
        raise ValueError(f"urls ({len(urls)}) and labels ({len(labels)}) length mismatch")
    if len(set(labels)) < 2:
        raise ValueError(f"need at least 2 classes, got {set(labels)}")

    tfidf = TfidfVectorizer(analyzer="char", ngram_range=(2, 5), max_features=20_000)
    hand = FunctionTransformer(_url_to_feature_vector, validate=False)

    model = Pipeline([
        ("features", FeatureUnion([("tfidf", tfidf), ("hand", hand)])),
        ("clf", GradientBoostingClassifier(
            n_estimators=200,
            max_depth=4,
            learning_rate=0.1,
            subsample=0.8,
            random_state=42,
        )),
    ])

    sample_weight = compute_sample_weight("balanced", labels)
    model.fit(urls, labels, clf__sample_weight=sample_weight)
    return model


def save_model(model, models_dir: Path | None = None) -> Path:
    models_dir = Path(models_dir or MODELS_DIR)
    models_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = models_dir / f"{ts}.joblib"
    joblib.dump(model, path)
    (models_dir / "latest.txt").write_text(path.name)
    return path


def load_model(models_dir: Path | None = None):
    models_dir = Path(models_dir or MODELS_DIR)
    latest = (models_dir / "latest.txt").read_text().strip()
    return joblib.load(models_dir / latest)


def predict(url: str, model=None) -> dict:
    if model is None:
        model = load_model()
    proba = model.predict_proba([url])[0]
    pred = model.predict([url])[0]
    return {
        "phishing": bool(pred),
        "confidence": float(max(proba)),
        "probabilities": {"legit": float(proba[0]), "phishing": float(proba[1])},
    }
