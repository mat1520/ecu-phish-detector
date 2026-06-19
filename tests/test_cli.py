import subprocess
import sys


def test_cli_help():
    result = subprocess.run([sys.executable, "-m", "ecu_phish.cli", "--help"],
                          capture_output=True, text=True)
    assert result.returncode == 0
    assert "classify" in result.stdout


def test_cli_classify_phishing():
    url = "https://banco-pichincha.verifysafe.xyz/login"
    result = subprocess.run([sys.executable, "-m", "ecu_phish.cli", "classify", url],
                          capture_output=True, text=True)
    assert result.returncode == 1
    assert "PHISHING" in result.stdout


def test_cli_classify_legit():
    url = "https://www.bancopichincha.com.ec/"
    result = subprocess.run([sys.executable, "-m", "ecu_phish.cli", "classify", url],
                          capture_output=True, text=True)
    assert result.returncode == 0
    assert "LEGIT" in result.stdout
