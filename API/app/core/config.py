# Loads configuration and environment variables
# This module centralizes settings needed by the API.

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    azure_blob_connection_str: str = Field("", env="AZURE_BLOB_CONNECTION_STR")
    azure_queue_connection_str: str = Field("", env="AZURE_QUEUE_CONNECTION_STR")
    azure_blob_container: str = Field("uploads", env="AZURE_BLOB_CONTAINER")
    azure_queue_name: str = Field("jobs", env="AZURE_QUEUE_NAME")
    database_url: str = Field("", env="DATABASE_URL")
    api_version: str = Field("0.1.0", env="API_VERSION")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


