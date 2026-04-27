# Unit tests for blob client functions
# This module tests the Azure Blob Storage operations.

import pytest
from app.drivers.blob_client import upload_file_to_blob, delete_file_from_blob, file_exists_in_blob


@pytest.mark.asyncio
async def test_upload_file_to_blob_success():
    """Test successful file upload to blob storage."""
    # Read test data from file
    with open("app/tests/csvs/test.csv", "rb") as f:
        file_content = f.read()
        blob_name = "test_success.csv"

        # Call the function 
        result = await upload_file_to_blob(file_content, blob_name)

    # Assertions
    assert result == "uploads/test_success.csv"
    # Note: In a real test, you might verify the blob exists, but for now, just check return value
    
    # Verify file exists after upload
    exists = await file_exists_in_blob(blob_name)
    assert exists is True, "File should exist after upload"
    
    # Cleanup: Delete the file to ensure test independence
    await delete_file_from_blob(blob_name)
    
    # Verify file is deleted
    exists_after_delete = await file_exists_in_blob(blob_name)
    assert exists_after_delete is False, "File should not exist after deletion"