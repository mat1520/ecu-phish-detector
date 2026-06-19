"""
Fetch phishing URLs from PhishTank and OpenPhish,
filter for Ecuador-related domains, and update urls.csv.
"""
import csv
import json
import re
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "urls.csv"

ECUADOR_KEYWORDS = [
    "pichincha", "produbanco", "guayaquil", "bolivariano",
    "pacifico", "biess", "iess", "sri", "claro", "movistar",
    "cnt", "jardinazuayo", "ecuador", "ecuavisa", "eluniverso",
    "gob.ec", "fin.ec", "com.ec", ".ec",
]


def is_ecuador_related(url: str) -> bool:
    url_lower = url.lower()
    return any(kw in url_lower for kw in ECUADOR_KEYWORDS)


def fetch_phishtank() -> list[str]:
    url = "http://data.phishtank.com/data/online-valid.json"
    try:
        resp = urllib.request.urlopen(url, timeout=15)
        data = json.loads(resp.read())
        return [entry["url"] for entry in data if is_ecuador_related(entry["url"])]
    except Exception as e:
        print(f"PhishTank error: {e}")
        return []


def fetch_openphish() -> list[str]:
    url = "https://openphish.com/feed.txt"
    try:
        resp = urllib.request.urlopen(url, timeout=15)
        lines = resp.read().decode().strip().splitlines()
        return [line for line in lines if is_ecuador_related(line)]
    except Exception as e:
        print(f"OpenPhish error: {e}")
        return []


def load_existing(path) -> set:
    if not path.exists():
        return set()
    with open(path) as f:
        return {row["url"] for row in csv.DictReader(f)}


def append_urls(path, urls, label: int):
    existing = load_existing(path)
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        if not existing:
            writer.writerow(["url", "label"])
        for url in urls:
            if url not in existing:
                writer.writerow([url, label])


def main():
    print("Fetching PhishTank...")
    phish = fetch_phishtank()
    print(f"  Found {len(phish)} Ecuador-related phishing URLs")

    print("Fetching OpenPhish...")
    openphish = fetch_openphish()
    print(f"  Found {len(openphish)} Ecuador-related phishing URLs")

    all_phish = list(set(phish + openphish))
    append_urls(CSV_PATH, all_phish, label=1)
    print(f"Added {len(all_phish)} new phishing URLs to {CSV_PATH}")


if __name__ == "__main__":
    main()
