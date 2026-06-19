import csv
from pathlib import Path
from ecu_phish.model import train, save_model

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "urls.csv"


def load_csv(path):
    with open(path) as f:
        reader = csv.DictReader(f)
        urls, labels = [], []
        for row in reader:
            urls.append(row["url"])
            labels.append(int(row["label"]))
    return urls, labels


def main():
    print(f"Loading data from {CSV_PATH}")
    urls, labels = load_csv(CSV_PATH)
    print(f"Loaded {len(urls)} URLs ({sum(labels)} phishing, {len(labels) - sum(labels)} legit)")

    model = train(urls, labels)
    save_path = DATA_DIR / "model.joblib"
    save_model(model, save_path)
    print(f"Model saved to {save_path}")

    from ecu_phish.model import predict
    ok = sum(1 for u, label in zip(urls, labels) if predict(u, model)["phishing"] == bool(label))
    print(f"Training accuracy: {ok}/{len(urls)} ({ok/len(urls):.1%})")


if __name__ == "__main__":
    main()
