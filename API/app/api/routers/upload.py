# Router inicial para el endpoint POST /upload.
# Aquí se colocará la validación y la llamada al servicio de subida.

from fastapi import APIRouter, File, Form, UploadFile, Depends
from datetime import date
from app.models.schemas import UploadResponse
from app.api.dependencies import get_settings

router = APIRouter(prefix="/upload", tags=["upload"])

@router.post("", response_model=UploadResponse, summary="Upload CSV file")
async def upload_file(
    sales_date: str = Form(...),
    id_emisor: int = Form(...),
    file: UploadFile = File(...),
    settings=Depends(get_settings),
):
    """Recibe un CSV, valida los parámetros y delega el procesamiento al servicio de upload."""
    return UploadResponse(
        job_id="00000000-0000-0000-0000-000000000000",
        file_name=file.filename,
        sales_date=date(2026, 1, 15),
        id_emisor=id_emisor,
        blob_path=f"uploads/{file.filename}",
        created_at="2026-01-01T00:00:00Z",
    )

