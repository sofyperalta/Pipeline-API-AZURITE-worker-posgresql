# Router inicial para el endpoint GET /job/{job_id}.
# Aquí se colocará la consulta de estado del job en la base de datos.

from fastapi import APIRouter, Depends
from uuid import UUID
from app.models.schemas import JobResponse, JobStatus
from app.api.dependencies import get_settings

router = APIRouter(prefix="/job", tags=["jobs"])

@router.get("/{job_id}", response_model=JobResponse, summary="Get job status")
async def get_job(job_id: UUID, settings=Depends(get_settings)):
    """Devuelve el estado actual de un job de procesamiento."""
    return JobResponse(
        job_id=str(job_id),
        file_name="SALES_20260115_1_20260124_143052.csv",
        status=JobStatus.PENDING,
        date="2026-01-15",
        id_emisor=1,
        blob_path="uploads/SALES_20260115_1_20260124_143052.csv",
        attempts=0,
        error_message=None,
        created_at="2026-01-24T14:30:52Z",
        updated_at="2026-01-24T14:30:52Z",
    )

