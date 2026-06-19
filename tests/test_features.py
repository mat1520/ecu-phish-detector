from ecu_phish.features import extract_features


def test_returns_all_keys():
    url = "https://banco-pichincha.verifysafe.xyz/login?user=test"
    feats = extract_features(url)
    required = {
        "url_length", "num_dots", "num_hyphens", "num_subdomains",
        "has_at_symbol", "has_ip", "is_https", "path_depth",
        # new
        "entropy", "special_char_count", "has_valid_dns",
        "tld_risk", "digit_ratio",
    }
    assert required.issubset(feats.keys())


def test_entropy_high_for_random_subdomain():
    feats = extract_features("http://x7k2mq9p.evil.com/login")
    assert feats["entropy"] > 2.5


def test_entropy_low_for_dictionary_word():
    feats = extract_features("https://banco.com/login")
    assert feats["entropy"] < 3.5


def test_special_char_count():
    # ?a=1&b=2 → ?, =, &, = → 4 total occurrences (= appears twice)
    assert extract_features("https://evil.com/path?a=1&b=2")["special_char_count"] == 4
    assert extract_features("https://clean.com/path")["special_char_count"] == 0


def test_tld_risk_high_for_suspicious_tlds():
    assert extract_features("http://bank.xyz/login")["tld_risk"] == 1
    assert extract_features("http://bank.tk/login")["tld_risk"] == 1


def test_tld_risk_low_for_known_tlds():
    assert extract_features("https://example.com/")["tld_risk"] == 0
    assert extract_features("https://example.com.ec/")["tld_risk"] == 0


def test_digit_ratio():
    feats = extract_features("http://192abc123.com/")
    assert 0.0 < feats["digit_ratio"] < 1.0
    assert extract_features("https://abcdef.com/")["digit_ratio"] == 0.0


def test_has_valid_dns_returns_bool():
    feats = extract_features("https://www.google.com/")
    assert isinstance(feats["has_valid_dns"], bool)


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


def test_path_depth():
    assert extract_features("https://evil.com/a/b/c")["path_depth"] == 3
    assert extract_features("https://evil.com")["path_depth"] == 0
