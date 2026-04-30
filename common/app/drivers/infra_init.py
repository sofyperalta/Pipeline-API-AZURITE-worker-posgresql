from app.drivers.bdd_client import create_schema_from_file
from app.drivers.blob_client import create_container_if_not_exists
from app.drivers.queue_client import create_queue

async def set_config():
    await create_schema_from_file('app/bdd_schema/job_state.sql')
    await create_queue()
    await create_container_if_not_exists()
    await create_schema_from_file('app/bdd_schema/sales.sql')