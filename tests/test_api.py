import pytest
from httpx import AsyncClient, ASGITransport
from api.main import app


@pytest.fixture
def client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_predict_phishing(client):
    resp = await client.post("/predict", json={
        "url": "https://banco-pichincha.verifysafe.xyz/login"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["phishing"] is True
    assert "confidence" in data


@pytest.mark.asyncio
async def test_predict_legit(client):
    resp = await client.post("/predict", json={
        "url": "https://www.bancopichincha.com.ec/"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["phishing"] is False


@pytest.mark.asyncio
async def test_predict_missing_url(client):
    resp = await client.post("/predict", json={})
    assert resp.status_code == 422
