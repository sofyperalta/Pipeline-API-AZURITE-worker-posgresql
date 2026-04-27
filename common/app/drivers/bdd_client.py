# Cliente de BDD para pruebas con PostgreSQL
import asyncpg
from app.core.config import settings


async def get_db_connection():
    """Establece una conexión a la base de datos PostgreSQL."""
    connection = await asyncpg.connect(
        user=settings.postgres_user,
        password=settings.postgres_password,
        database=settings.postgres_db,
        host=settings.postgres_host,
        port=settings.postgres_port
    )
    return connection

async def excecute_query(query: str):
    """Helper function to execute for example to create a table for testing."""
    connection = await get_db_connection()
    try:
        result = await connection.execute(query)
    finally:
        await connection.close()
    return result

async def create_schema_from_file(sql_file_path: str):
    """Crea el esquema de la base de datos a partir de un archivo SQL."""
    with open(sql_file_path, 'r') as file:
        sql_script = file.read()
    querys = sql_script.split('//')  # Dividir el script en consultas individuales
    print(f"Executing query from file {sql_file_path}:")
    for query in querys:
        if len(query.strip()) == 0:  # Evitar ejecutar consultas vacías
            continue
        print(query)
        await excecute_query(query)
