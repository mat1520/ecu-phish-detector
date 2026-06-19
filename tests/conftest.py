import pytest


@pytest.fixture
def sample_urls():
    return {
        "legit": "https://www.bancopichincha.com.ec/personas/",
        "phishing": "https://banco-pichincha.verifysafe.xyz/login",
    }
