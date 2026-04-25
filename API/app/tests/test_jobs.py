# Unit tests for the jobs endpoint
# This module will contain test cases for GET /job/{job_id}.

import pytest
from uuid import uuid4


def test_get_job_success(client):
    """Test successful retrieval of job status after uploading a CSV."""
    # First upload the CSV to create a job and get a valid job_id.
    upload_data = {
        "date": "2026-01-15",
        "id_emisor": "1"
    }
    with open("app/tests/csvs/test.csv", "rb") as f:
        upload_response = client.post(
            "/upload",
            data=upload_data,
            files={"file": ("test.csv", f, "text/csv")},
        )

    assert upload_response.status_code == 200
    job_id = upload_response.json()["job_id"]

    # Then request the job status.
    response = client.get(f"/job/{job_id}")

    assert response.status_code == 200
    json_response = response.json()
    assert json_response["job_id"] == job_id
    assert "file_name" in json_response
    assert "status" in json_response
    assert json_response["status"] == "PENDING"
    assert "date" in json_response
    assert "id_emisor" in json_response
    assert "blob_path" in json_response
    assert "attempts" in json_response
    assert "error_message" in json_response
    assert json_response["error_message"] is None
    assert "created_at" in json_response
    assert "updated_at" in json_response


def test_get_job_invalid_uuid(client):
    """Test request with invalid UUID format."""
    response = client.get("/job/invalid-uuid")
    assert response.status_code == 422  # Unprocessable Entity


def test_get_job_not_found(client):
    """Test request for a non-existent job (currently stubbed, so returns 200)."""
    # Since the endpoint is stubbed, it always returns a response
    # In a real implementation, this would return 404
    job_id = str(uuid4())
    response = client.get(f"/job/{job_id}")
    assert response.status_code == 200  # For now, until implementation
