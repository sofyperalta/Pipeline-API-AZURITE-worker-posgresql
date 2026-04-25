# Pytest fixtures and test configuration
# This module will define shared fixtures for API tests.

import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Fixture to provide a TestClient for FastAPI app."""
    return TestClient(app)
