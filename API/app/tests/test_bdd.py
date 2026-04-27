# Test para el cliente de BDD
import pytest
from app.storage.bdd_client import get_db_connection, create_schema_from_file

@pytest.mark.asyncio
async def test_db_connection():
    """Test successful to connect to PostgreSQL database."""
    connection = await get_db_connection()
    assert connection is not None
    await connection.close()

@pytest.mark.asyncio
async def test_create_schema():
    """Test successful to create database schema from SQL file."""
    await create_schema_from_file('app/bdd_schema/job_state.sql')
    # If no exceptions are raised, we assume the schema was created successfully



