from ecu_phish.features import extract_features


def test_extract_features_returns_correct_keys():
    url = "https://banco-pichincha.verifysafe.xyz/login?user=test"
    feats = extract_features(url)
    required = {"url_length", "num_dots", "num_hyphens", "num_subdomains",
                "has_at_symbol", "has_ip", "is_https", "path_depth"}
    assert required.issubset(feats.keys())
    assert feats["url_length"] == len(url)
    assert feats["num_dots"] == url.count(".")
    assert feats["num_hyphens"] == url.count("-")


def test_path_depth():
    assert extract_features("https://evil.com/a/b/c")["path_depth"] == 3
    assert extract_features("https://evil.com")["path_depth"] == 0


def test_ip_detection():
    assert extract_features("http://192.168.1.1/login")["has_ip"]
    assert not extract_features("https://bancopichincha.com")["has_ip"]


def test_at_symbol_detection():
    assert extract_features("http://legit.com@evil.com")["has_at_symbol"]
    assert not extract_features("https://bancopichincha.com")["has_at_symbol"]


def test_subdomain_count():
    feats = extract_features("https://a.b.c.evil.com/login")
    assert feats["num_subdomains"] == 3


def test_https_flag():
    assert extract_features("http://evil.com")["is_https"] is False
    assert extract_features("https://safe.com")["is_https"] is True
