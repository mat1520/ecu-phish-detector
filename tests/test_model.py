import pytest
from ecu_phish.model import train, predict, save_model, load_model


def test_train_returns_pipeline(sample_urls):
    urls = [sample_urls["legit"], sample_urls["phishing"]]
    labels = [0, 1]
    model = train(urls, labels)
    assert hasattr(model, "predict")
    assert hasattr(model, "predict_proba")


def test_predict_returns_expected_keys(sample_urls):
    urls = [sample_urls["legit"], sample_urls["phishing"]]
    model = train(urls, [0, 1])
    result = predict(sample_urls["phishing"], model)
    assert "phishing" in result
    assert "confidence" in result
    assert "probabilities" in result
    assert isinstance(result["phishing"], bool)


def test_predict_distinguishes_phishing(sample_urls):
    urls = [sample_urls["legit"], sample_urls["phishing"]] * 5
    model = train(urls, [0, 1] * 5)
    legit_result = predict(sample_urls["legit"], model)
    phish_result = predict(sample_urls["phishing"], model)
    assert legit_result["phishing"] is False
    assert phish_result["phishing"] is True
    assert phish_result["confidence"] > legit_result["confidence"]


def test_save_and_load(tmp_path):
    urls = ["https://example.com", "https://phishing.xyz"]
    model = train(urls, [0, 1])
    path = tmp_path / "model.joblib"
    save_model(model, path)
    loaded = load_model(path)
    result = predict("https://phishing.xyz", loaded)
    assert result["phishing"] is True


def test_train_empty_raises():
    with pytest.raises(ValueError, match="empty"):
        train([], [])


def test_train_mismatched_lengths():
    with pytest.raises(ValueError, match="length mismatch"):
        train(["https://a.com"], [0, 1])


def test_train_single_class():
    with pytest.raises(ValueError, match="at least 2 classes"):
        train(["https://a.com", "https://b.com"], [0, 0])
