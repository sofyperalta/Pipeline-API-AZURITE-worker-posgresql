# Pytest fixtures and test configuration
# This module will define shared fixtures for API tests.


import asyncio
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pytest
from app.drivers.infra_init import set_config
    
@pytest.fixture(scope="session", autouse=True)
def client():
    """Fixture to provide a TestClient for FastAPI app."""
    asyncio.run(set_config())








