"""
Tests for the main FastAPI application.
"""

import pytest
from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    """Test the health check endpoint."""
    response = client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"
    assert data["service"] == "python-to-pdf-converter"
    assert data["version"] == "1.0.0"
    assert "environment" in data


def test_cors_headers(client: TestClient):
    """Test CORS headers are present."""
    response = client.options("/health")
    
    # CORS headers should be present
    assert "access-control-allow-origin" in response.headers


def test_request_id_header(client: TestClient):
    """Test that request ID header is added."""
    response = client.get("/health")
    
    assert "X-Request-ID" in response.headers
    assert len(response.headers["X-Request-ID"]) > 0


def test_docs_endpoint(client: TestClient):
    """Test that API docs are accessible in development."""
    response = client.get("/docs")
    
    # Should be accessible in development mode
    assert response.status_code == 200


def test_invalid_endpoint(client: TestClient):
    """Test handling of invalid endpoints."""
    response = client.get("/invalid-endpoint")
    
    assert response.status_code == 404