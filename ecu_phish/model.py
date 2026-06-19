from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def train(urls, labels):
    if not urls or not labels:
        raise ValueError("urls and labels must not be empty")
    if len(urls) != len(labels):
        raise ValueError(f"urls ({len(urls)}) and labels ({len(labels)}) length mismatch")
    if len(set(labels)) < 2:
        raise ValueError(f"need at least 2 classes, got {set(labels)}")
    model = Pipeline([
        ("tfidf", TfidfVectorizer(analyzer="char", ngram_range=(2, 5))),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=1000)),
    ])
    model.fit(urls, labels)
    return model


def save_model(model, path=None):
    path = path or DATA_DIR / "model.joblib"
    joblib.dump(model, path)


def load_model(path=None):
    path = path or DATA_DIR / "model.joblib"
    return joblib.load(path)


def predict(url, model=None):
    if model is None:
        model = load_model()
    proba = model.predict_proba([url])[0]
    pred = model.predict([url])[0]
    return {
        "phishing": bool(pred),
        "confidence": float(max(proba)),
        "probabilities": {"legit": float(proba[0]), "phishing": float(proba[1])},
    }
