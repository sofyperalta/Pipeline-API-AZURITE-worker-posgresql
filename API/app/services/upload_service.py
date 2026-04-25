# Business logic for file upload jobs
# This module will validate CSV uploads, create job records, upload files and enqueue processing messages.

from datetime import datetime, date
from uuid import uuid4
from app.storage.blob_client import upload_file_to_blob
#from app.storage.queue_client import send_message_to_queue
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

    # Generate blob name (as per spec)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    blob_name = f"SALES_{sales_date.strftime('%Y%m%d')}_{id_emisor}_{timestamp}.csv"

    # Upload to blob
    blob_path = await upload_file_to_blob(file_content, blob_name)
    print(f"File uploaded to blob storage at {blob_path}")
    # Send to queue (placeholder)
    # await send_message_to_queue({"job_id": "placeholder", "blob_path": blob_path})

    # Return response
    return UploadResponse(
        job_id=str(uuid4()),
        file_name=blob_name,
        sales_date=sales_date,
        id_emisor=id_emisor,
        blob_path=blob_path,
        created_at=datetime.now().isoformat() + "Z"
    )
