# Pytest fixtures and test configuration
# This module will define shared fixtures for API tests.


import asyncio
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pytest
from fastapi.testclient import TestClient
from main import app
from app.storage.bdd_client import create_schema_from_file
from app.storage.blob_client import create_container_if_not_exists
from app.storage.queue_client import create_queue

async def set_config():
    await create_schema_from_file('app/bdd_schema/job_state.sql')
    await create_queue()
    await create_container_if_not_exists()
    
@pytest.fixture(scope="session", autouse=True)
def client():
    """Fixture to provide a TestClient for FastAPI app."""
    client = TestClient(app)
    asyncio.run(set_config())
    r = client.get("/config")
    print(f"Set config response: {r.status_code} - {r.json()}")
    yield client
    client.close()







