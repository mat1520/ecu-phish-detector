import math
import re
import socket
from urllib.parse import urlparse

import tldextract

# TLDs frequently abused for phishing (source: APWG eCrime reports)
_RISKY_TLDS = frozenset(
    ["xyz", "tk", "ml", "ga", "cf", "gq", "top", "click",
     "loan", "work", "date", "racing", "win", "download"]
)
_SPECIAL = re.compile(r"[?&=%@#]")


def _entropy(s: str) -> float:
    if not s:
        return 0.0
    freq = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1
    n = len(s)
    return -sum((v / n) * math.log2(v / n) for v in freq.values())


def _has_dns(hostname: str) -> bool:
    try:
        socket.getaddrinfo(hostname, None)
        return True
    except (socket.gaierror, OSError):
        return False


def extract_features(url: str) -> dict:
    parsed = urlparse(url)
    domain = parsed.netloc or parsed.path.split("/")[0]
    hostname = domain.split(":")[0]
    path = parsed.path
    ext = tldextract.extract(url)
    tld = ext.suffix.split(".")[-1] if ext.suffix else ""

    return {
        "url_length": len(url),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_subdomains": max(0, domain.count(".") - 1),
        "has_at_symbol": "@" in url,
        "has_ip": bool(re.search(r"\d+\.\d+\.\d+\.\d+", hostname)),
        "is_https": url.startswith("https"),
        "path_depth": path.count("/"),
        "entropy": _entropy(hostname),
        "special_char_count": len(_SPECIAL.findall(url)),
        "digit_ratio": sum(c.isdigit() for c in hostname) / max(len(hostname), 1),
        "tld_risk": int(tld in _RISKY_TLDS),
        "has_valid_dns": _has_dns(hostname),
    }
