"""
Tests for health check endpoint.
"""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from app.main import app


class TestHealthEndpoint:
    """Test cases for the health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_endpoint_returns_200(self):
        """Test that health endpoint returns 200 OK."""
        async with AsyncClient(app=app, base_url="http://testserver") as client:
            response = await client.get("/health")

            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_health_endpoint_returns_correct_data(self):
        """Test that health endpoint returns correct response data."""
        async with AsyncClient(app=app, base_url="http://testserver") as client:
            response = await client.get("/health")
            data = response.json()

            assert "status" in data
            assert "version" in data
            assert "environment" in data
            assert data["status"] == "healthy"
            assert data["version"] == "1.0.0"
