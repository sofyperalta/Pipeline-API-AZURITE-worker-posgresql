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
    message = await send_message(blob_name)
    job.set_id(message.id)  # Use message ID as job ID
    print(f"Message sent to queue with ID {message.id}")

    job_state = JobState(job, JobStatus.PENDING)
    await job_state.send_to_db()  # Save initial state to DB
    print(f"Job state saved to database with ID {job_state.id}")


    # Return response
    return job.to_UploadResponse()
