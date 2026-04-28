# Business logic for file upload jobs
# This module will validate CSV uploads, create job records, upload files and enqueue processing messages.

from datetime import datetime, date
from app.models.job import Job, JobState, JobStatus
from app.drivers.queue_client import send_message
from app.drivers.blob_client import upload_file_to_blob
from app.models.schemas import UploadResponse


async def process_file_upload(sales_date: date, id_emisor: int, file) -> UploadResponse:
    """
    Processes the file upload: validates, uploads to blob, sends to queue.

    Args:
        sales_date: Sales date.
        id_emisor: Emitter ID.
        file: FastAPI UploadFile.

    Returns:
        UploadResponse with job details.
    """
    # Read file content
    file_content = await file.read()

    job = Job(sales_date=sales_date, id_emisor=id_emisor)
    blob_name = job.file_name

    # Upload to blob
    blob_path = await upload_file_to_blob(file_content, blob_name)
    print(f"File uploaded to blob storage at {blob_path}")

    # Send to queue 
    await job.send_to_queue()  # This will set the job ID based on the message ID

    # Send to bdd
    await job.set_state(JobStatus.PENDING)


    # Return response
    return job.to_UploadResponse()
