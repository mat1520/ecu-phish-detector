"""
Fetch real phishing and legitimate URLs for Ecuador-focused training.

Sources:
  Phishing : URLhaus bulk CSV (abuse.ch) + OpenPhish feed
  Legitimate: Tranco top-1M CSV filtered for .ec + known Ecuadorian domains

Run: python3 scripts/collect_data.py
Output: data/urls.csv (appends, deduplicates)
"""
import csv
import io
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CSV_PATH = DATA_DIR / "urls.csv"

ECUADOR_KEYWORDS = [
    "pichincha", "produbanco", "guayaquil", "bolivariano", "pacifico",
    "biess", "iess", "sri", "claro", "movistar", "cnt", "jardinazuayo",
    "ecuador", "ecuavisa", "eluniverso", "gob.ec", "fin.ec", "com.ec", ".ec",
]

LEGIT_EC_DOMAINS = [
    "bancopichincha.com.ec", "produbanco.com.ec", "bancoguayaquil.com",
    "bolivariano.com.ec", "bancodelpacifico.com.ec", "bancointernacional.com.ec",
    "biess.fin.ec", "sri.gob.ec", "iess.gob.ec", "claro.com.ec",
    "movistar.com.ec", "cnt.com.ec", "jardinazuayo.fin.ec", "eluniverso.com",
    "elcomercio.com", "primicias.ec", "ecuavisa.com", "gob.ec",
    "registrocivil.gob.ec", "ant.gob.ec", "cancilleria.gob.ec",
    "mineduc.gob.ec", "msp.gob.ec", "senescyt.gob.ec", "ces.gob.ec",
    "superbancos.gob.ec", "correosdelecuador.com.ec", "petroecuador.com.ec",
]


def _is_ecuador(url: str) -> bool:
    u = url.lower()
    return any(kw in u for kw in ECUADOR_KEYWORDS)


def _load_existing(path: Path) -> set[str]:
    if not path.exists():
        return set()
    with open(path) as f:
        return {row["url"] for row in csv.DictReader(f) if "url" in row}


def _write_rows(path: Path, rows: list[tuple[str, int]], existing: set[str]) -> int:
    new_rows = [(url, label) for url, label in rows if url not in existing]
    if not new_rows:
        return 0
    write_header = not path.exists() or path.stat().st_size == 0
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if write_header:
            w.writerow(["url", "label"])
        w.writerows(new_rows)
    return len(new_rows)


def fetch_urlhaus() -> list[str]:
    """URLhaus online URLs — free bulk CSV, no key needed."""
    url = "https://urlhaus.abuse.ch/downloads/csv_online/"
    print("  Fetching URLhaus bulk CSV...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ecu-phish-research/1.0"})
        resp = urllib.request.urlopen(req, timeout=30)
        text = resp.read().decode("utf-8", errors="ignore")
        results = []
        for line in text.splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split('","')
            if len(parts) < 3:
                continue
            entry_url = parts[2].strip('"')
            if entry_url.startswith("http") and _is_ecuador(entry_url):
                results.append(entry_url)
        return results
    except Exception as e:
        print(f"  URLhaus error: {e}")
        return []


def fetch_openphish() -> list[str]:
    """OpenPhish free feed — ~1K active phishing URLs."""
    print("  Fetching OpenPhish feed...")
    try:
        req = urllib.request.Request(
            "https://openphish.com/feed.txt",
            headers={"User-Agent": "ecu-phish-research/1.0"},
        )
        resp = urllib.request.urlopen(req, timeout=15)
        lines = resp.read().decode().strip().splitlines()
        return [ln for ln in lines if ln.startswith("http") and _is_ecuador(ln)]
    except Exception as e:
        print(f"  OpenPhish error: {e}")
        return []


def fetch_tranco_legitimates(limit: int = 3000) -> list[str]:
    """Tranco top-1M list filtered for .ec domains. Falls back to seed list."""
    print("  Fetching Tranco top-1M...")
    try:
        import zipfile
        req = urllib.request.Request(
            "https://tranco-list.eu/top-1m.csv.zip",
            headers={"User-Agent": "ecu-phish-research/1.0"},
        )
        resp = urllib.request.urlopen(req, timeout=60)
        with zipfile.ZipFile(io.BytesIO(resp.read())) as zf:
            with zf.open(zf.namelist()[0]) as f:
                reader = csv.reader(io.TextIOWrapper(f))
                results = []
                for row in reader:  # ponytail: scan full list — .ec domains are sparse
                    if len(row) >= 2 and (row[1].endswith(".ec") or _is_ecuador(row[1])):
                        results.append(f"https://{row[1]}/")
                    if len(results) >= limit:
                        break
                return results
    except Exception as e:
        print(f"  Tranco error: {e} — using hardcoded seed")
        return [f"https://{d}/" for d in LEGIT_EC_DOMAINS]


def main():
    DATA_DIR.mkdir(exist_ok=True)
    existing = _load_existing(CSV_PATH)
    print(f"Existing dataset: {len(existing)} URLs")

    print("Fetching phishing sources...")
    phishing_urls = list(set(fetch_urlhaus() + fetch_openphish()))
    phishing_rows = [(u, 1) for u in phishing_urls]

    print("Fetching legitimate sources...")
    legit_urls = fetch_tranco_legitimates()
    legit_rows = [(u, 0) for u in legit_urls]

    added_phish = _write_rows(CSV_PATH, phishing_rows, existing)
    added_legit = _write_rows(CSV_PATH, legit_rows, existing)

    total = _load_existing(CSV_PATH)
    print(f"\nAdded: {added_phish} phishing, {added_legit} legit")
    print(f"Total dataset: {len(total)} URLs")


if __name__ == "__main__":
    main()
