from fastapi import FastAPI

from app.api.routers import upload, jobs

app = FastAPI(
    title="LOGYCA API",
    description="API de carga asíncrona de CSV para LOGYCA",
    version="0.1.0",
)

app.include_router(upload.router)
app.include_router(jobs.router)

# Punto de entrada principal de la API.
# Aquí se inicializa la aplicación y se registran los routers.
