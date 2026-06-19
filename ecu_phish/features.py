from urllib.parse import urlparse
import re


def extract_features(url: str) -> dict:
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path.split("/")[0]
    path = parsed.path

    return {
        "url_length": len(url),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_subdomains": max(0, domain.count(".") - 1),
        "has_at_symbol": "@" in url,
        "has_ip": bool(re.search(r"\d+\.\d+\.\d+\.\d+", domain)),
        "is_https": url.startswith("https"),
        "path_depth": len([p for p in path.split("/") if p]),
    }
