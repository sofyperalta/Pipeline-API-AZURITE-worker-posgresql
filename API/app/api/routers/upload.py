# Router inicial para el endpoint POST /upload.
# Aquí se colocará la validación y la llamada al servicio de subida.

from fastapi import APIRouter, File, Form, UploadFile, Depends
from datetime import date
from app.models.schemas import UploadResponse
from app.api.dependencies import get_settings
from app.services.upload_service import process_file_upload

router = APIRouter(prefix="/upload", tags=["upload"])

@router.post("", response_model=UploadResponse, summary="Upload CSV file")
async def upload_file(
    sales_date: date = Form(...),
    id_emisor: int = Form(...),
    file: UploadFile = File(...),
    settings=Depends(get_settings),
):
    """Recibe un CSV, valida los parámetros y delega el procesamiento al servicio de upload."""
    return await process_file_upload(sales_date, id_emisor, file)

