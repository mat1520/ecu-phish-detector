"""
Train the phishing detector on data/urls.csv.
Saves versioned model to data/models/YYYYMMDD_HHMMSS.joblib
and updates data/models/latest.txt.

Usage: python3 scripts/train.py [--min-auc 0.80]
"""
import argparse
import csv
import sys
from pathlib import Path

from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "urls.csv"


def load_csv(path: Path) -> tuple[list[str], list[int]]:
    with open(path) as f:
        rows = list(csv.DictReader(f))
    urls = [r["url"] for r in rows]
    labels = [int(r["label"]) for r in rows]
    return urls, labels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-auc", type=float, default=0.80,
                        help="Minimum AUC-ROC to accept model (default 0.80)")
    args = parser.parse_args()

    print(f"Loading {CSV_PATH}")
    urls, labels = load_csv(CSV_PATH)
    n_phish = sum(labels)
    n_legit = len(labels) - n_phish
    print(f"  {len(urls)} total: {n_phish} phishing, {n_legit} legit")

    if len(urls) < 100:
        print("ERROR: dataset too small (<100 rows). Run scripts/collect_data.py first.")
        sys.exit(1)

    X_train, X_test, y_train, y_test = train_test_split(
        urls, labels, test_size=0.2, random_state=42, stratify=labels
    )
    print(f"  Train: {len(X_train)}, Test: {len(X_test)}")

    from ecu_phish.model import train, save_model
    print("Training...")
    model = train(X_train, y_train)

    print("\n--- Evaluation on held-out 20% ---")
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    print(classification_report(y_test, y_pred, target_names=["legit", "phishing"]))

    auc = roc_auc_score(y_test, y_proba)
    print(f"AUC-ROC: {auc:.4f}")

    if auc < args.min_auc:
        print(f"ERROR: AUC-ROC {auc:.4f} < {args.min_auc}. Model not saved.")
        sys.exit(1)

    path = save_model(model)
    print(f"\nModel saved → {path}")
    print(f"Latest pointer → data/models/latest.txt")


if __name__ == "__main__":
    main()
