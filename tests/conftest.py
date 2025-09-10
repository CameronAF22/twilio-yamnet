"""
Shared test fixtures and configuration.
"""

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from app.main import app


@pytest.fixture
def test_app() -> FastAPI:
    """Return the FastAPI application for testing."""
    return app


@pytest.fixture
async def client(test_app: FastAPI) -> AsyncClient:
    """Return an HTTP client for testing the FastAPI application."""
    async with AsyncClient(app=test_app, base_url="http://testserver") as client:
        yield client
