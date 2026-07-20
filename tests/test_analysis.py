import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.database import SessionLocal

client = TestClient(app)


def test_health():
    """Test health check"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_start_analysis():
    """Test analysis endpoint"""
    response = client.post(
        "/api/analyze",
        json={
            "niche": "emagrecimento",
            "product": "suplemento natural",
            "target_country": "Brasil"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "analysis_id" in data
    assert "project_id" in data


def test_analysis_request_validation():
    """Test request validation"""
    # Missing required field
    response = client.post(
        "/api/analyze",
        json={"niche": "test"}
    )
    assert response.status_code == 422  # Validation error
