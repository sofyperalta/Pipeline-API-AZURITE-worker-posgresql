# Router inicial para el endpoint GET /job/{job_id}.
# Aquí se colocará la consulta de estado del job en la base de datos.

from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from app.models.job import Job
from app.models.schemas import JobResponse
from app.api.dependencies import get_settings

router = APIRouter(prefix="/job", tags=["jobs"])

@router.get("/{job_id}", response_model=JobResponse, summary="Get job status")
async def get_job(job_id: int, settings=Depends(get_settings)):
    """Devuelve el estado actual de un job de procesamiento."""
    state = await Job.get_job_state(job_id)
    if not state:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    response = state.to_JobResponse()
    return response

