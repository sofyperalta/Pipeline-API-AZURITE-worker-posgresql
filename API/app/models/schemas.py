# Pydantic schemas for request and response models
# This module defines the JSON contract used by the API endpoints.

from enum import Enum
from pydantic import BaseModel
from typing import Optional


class JobStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"


class UploadResponse(BaseModel):
    job_id: str
    file_name: str
    date: str
    id_emisor: int
    blob_path: str
    created_at: str


class JobResponse(BaseModel):
    job_id: str
    file_name: str
    status: JobStatus
    date: str
    id_emisor: int
    blob_path: str
    attempts: int
    error_message: Optional[str]
    created_at: str
    updated_at: str


