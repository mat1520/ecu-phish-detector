import pytest
from pathlib import Path
from ecu_phish.model import train, predict, save_model, load_model


def _mini_dataset():
    legit = [
        "https://www.bancopichincha.com.ec/personas/",
        "https://www.produbanco.com.ec/",
        "https://www.sri.gob.ec/",
        "https://www.iess.gob.ec/",
        "https://www.claro.com.ec/",
    ]
    phish = [
        "https://banco-pichincha.verifysafe.xyz/login",
        "https://produbanco-verify.com/cuenta",
        "https://sri-gob-ec.actualizar-datos.xyz/",
        "https://iess-actualizacion.com/datos",
        "https://pay-pichincha-secure.com/pago",
    ]
    return legit + phish, [0] * 5 + [1] * 5


def test_train_returns_pipeline():
    urls, labels = _mini_dataset()
    model = train(urls, labels)
    assert hasattr(model, "predict")
    assert hasattr(model, "predict_proba")


def test_predict_returns_expected_keys():
    urls, labels = _mini_dataset()
    model = train(urls, labels)
    result = predict("https://banco-pichincha.verifysafe.xyz/login", model)
    assert "phishing" in result
    assert "confidence" in result
    assert "probabilities" in result
    assert isinstance(result["phishing"], bool)
    assert 0.0 <= result["confidence"] <= 1.0


def test_predict_distinguishes_phishing():
    urls, labels = _mini_dataset()
    model = train(urls, labels)
    legit = predict("https://www.bancopichincha.com.ec/", model)
    phish = predict("https://banco-pichincha.verifysafe.xyz/login", model)
    assert legit["phishing"] is False
    assert phish["phishing"] is True


def test_save_creates_versioned_file(tmp_path):
    urls, labels = _mini_dataset()
    model = train(urls, labels)
    path = save_model(model, models_dir=tmp_path)
    assert path.exists()
    assert path.suffix == ".joblib"
    assert (tmp_path / "latest.txt").exists()
    assert (tmp_path / "latest.txt").read_text().strip() == path.name


def test_load_model_uses_latest(tmp_path):
    urls, labels = _mini_dataset()
    model = train(urls, labels)
    save_model(model, models_dir=tmp_path)
    loaded = load_model(models_dir=tmp_path)
    result = predict("https://banco-pichincha.verifysafe.xyz/login", loaded)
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
