import pytest
from fastapi.testclient import TestClient
from app.main import app, DBUser, DBConfig, SessionLocal, engine
import os
import io

client = TestClient(app)

def test_login_success():
    response = client.post(
        "/api/login",
        json={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "token" in data
    assert data["role"] == "admin"

def test_login_failure():
    response = client.post(
        "/api/login",
        json={"username": "admin", "password": "wrongpassword"}
    )
    assert response.status_code == 401

def test_config_endpoints():
    # Test GET config
    response = client.get("/api/config")
    assert response.status_code == 200
    data = response.json()
    assert "max_payload_mb" in data
    assert "burstiness_trap" in data

    # Test POST config updates
    new_config = {
        "max_payload_mb": 100,
        "burstiness_trap": 10.5
    }
    post_resp = client.post("/api/config", json=new_config)
    assert post_resp.status_code == 200

    # Verify changes stuck
    get_resp = client.get("/api/config")
    assert get_resp.json()["max_payload_mb"] == 100
    assert get_resp.json()["burstiness_trap"] == 10.5

def test_reports_list():
    response = client.get("/api/reports")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_scan_document():
    # Create a dummy text file in memory
    file_content = b"This is a perfectly normal sentence that humans usually write when they are trying to demonstrate simple texts without triggering AI detection. It contains enough variation and standard vocabulary to hopefully bypass the burstiness traps."
    
    response = client.post(
        "/api/scan",
        files={"file": ("test_doc.txt", io.BytesIO(file_content), "text/plain")}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "aiScore" in data
    assert "plagiarismScore" in data
    assert data["filename"] == "test_doc.txt"
    assert "status" in data

