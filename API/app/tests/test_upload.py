# Unit tests for the upload endpoint
# This module will contain test cases for POST /upload.

import pytest
from app.drivers.blob_client import upload_file_to_blob, delete_file_from_blob, file_exists_in_blob

@pytest.mark.asyncio
async def test_upload_csv_success(client):
    """Test successful upload of a valid CSV file."""
    # Prepare form data
    data = {
        "sales_date": "2026-01-15",
        "id_emisor": "1"
    }
    # Open the test CSV file
    with open("app/tests/csvs/test.csv", "rb") as f:
        files = {"file": ("test.csv", f, "text/csv")}

        # Make the request
        response = client.post("/upload", data=data, files=files)

    # Assert response
    assert response.status_code == 200
    json_response = response.json()
    assert "job_id" in json_response
    assert "blob_path" in json_response
    assert "file_name" in json_response
    assert json_response["sales_date"] == "2026-01-15"
    assert json_response["id_emisor"] == 1
    assert "blob_path" in json_response
    assert "created_at" in json_response
        # Verify file exists after upload
    exists = await file_exists_in_blob(json_response["file_name"] )
    assert exists is True, "File should exist after upload"
    
    # Cleanup: Delete the file to ensure test independence
    await delete_file_from_blob(json_response["file_name"] )


def test_upload_missing_date(client):
    """Test upload fails when date parameter is missing."""
    data = {"id_emisor": "1"}
    with open("app/tests/csvs/test.csv", "rb") as f:
        files = {"file": ("test.csv", f, "text/csv")}
        response = client.post("/upload", data=data, files=files)
    assert response.status_code == 422  # Unprocessable Entity for missing required field


def test_upload_missing_id_emisor(client):
    """Test upload fails when id_emisor parameter is missing."""
    data = {"sales_date": "2026-01-15"}
    with open("app/tests/csvs/test.csv", "rb") as f:
        files = {"file": ("test.csv", f, "text/csv")}
        response = client.post("/upload", data=data, files=files)
    assert response.status_code == 422


def test_upload_missing_file(client):
    """Test upload fails when file is missing."""
    data = {"sales_date": "2026-01-15", "id_emisor": "1"}

    response = client.post("/upload", data=data)
    assert response.status_code == 422
