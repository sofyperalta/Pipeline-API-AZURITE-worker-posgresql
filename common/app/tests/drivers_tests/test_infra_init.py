import pytest
from app.drivers.infra_init import set_config
from app.drivers.bdd_client import create_schema_from_file

@pytest.mark.asyncio
async def test_set_config():
    """Test successful configuration setup."""
    await set_config()
    # Add assertions to verify the configuration is set correctly
    
