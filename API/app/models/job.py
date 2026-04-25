# Domain model definitions for job entities
# This module will contain models used to persist and query job state.

from dataclasses import dataclass
from enum import Enum


class JobStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"


@dataclass
class Job:
    job_id: str
    file_name: str
    blob_path: str
    sales_date: str
    id_emisor: int
    status: JobStatus

