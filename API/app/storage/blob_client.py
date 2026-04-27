# Azure Blob Storage client wrapper
# This module will encapsulate blob upload and download operations.

from azure.storage.blob import BlobServiceClient
from app.core.config import settings

async def create_container_if_not_exists() -> None:
    """
    Creates a container in Azure Blob Storage if it does not already exist.

    Args:
        container_name: The name of the container to create.
    """
    # Create BlobServiceClient
    blob_service_client = BlobServiceClient.from_connection_string(settings.azure_blob_connection_str)

    # Get container client
    container_client = blob_service_client.get_container_client(settings.azure_blob_container)

    # Create container if it doesn't exist
    try:
        container_client.create_container()
    except Exception:
        # Container might already exist, ignore
        pass

async def upload_file_to_blob(file_content: bytes, blob_name: str) -> str:
    """
    Uploads file content to Azure Blob Storage.

    Args:
        file_content: The binary content of the file.
        blob_name: The name of the blob (file name in storage).

    Returns:
        The blob path (container/blob_name).

    Raises:
        Exception: If upload fails.
    """
    try:
        # Create BlobServiceClient
        blob_service_client = BlobServiceClient.from_connection_string(settings.azure_blob_connection_str)

        # Get container client
        container_client = blob_service_client.get_container_client(settings.azure_blob_container)

        # Upload the blob
        blob_client = container_client.get_blob_client(blob_name)
        blob_client.upload_blob(file_content, overwrite=True)

        # Return the blob path
        return f"{settings.azure_blob_container}/{blob_name}"

    except Exception as e:
        raise Exception(f"Failed to upload file to blob: {str(e)}")


async def delete_file_from_blob(blob_name: str) -> None:
    """
    Deletes a file from Azure Blob Storage.

    Args:
        blob_name: The name of the blob (file name in storage).

    Raises:
        Exception: If deletion fails.
    """
    try:
        # Create BlobServiceClient
        blob_service_client = BlobServiceClient.from_connection_string(settings.azure_blob_connection_str)

        # Get container client
        container_client = blob_service_client.get_container_client(settings.azure_blob_container)

        # Delete the blob
        blob_client = container_client.get_blob_client(blob_name)
        blob_client.delete_blob()

    except Exception as e:
        raise Exception(f"Failed to delete file from blob: {str(e)}")


async def file_exists_in_blob(blob_name: str) -> bool:
    """
    Checks if a file exists in Azure Blob Storage.

    Args:
        blob_name: The name of the blob (file name in storage).

    Returns:
        True if the blob exists, False otherwise.

    Raises:
        Exception: If check fails.
    """
    try:
        # Create BlobServiceClient
        blob_service_client = BlobServiceClient.from_connection_string(settings.azure_blob_connection_str)

        # Get container client
        container_client = blob_service_client.get_container_client(settings.azure_blob_container)

        # Get blob client and check if it exists
        blob_client = container_client.get_blob_client(blob_name)
        return blob_client.exists()

    except Exception as e:
        raise Exception(f"Failed to check if file exists in blob: {str(e)}")
