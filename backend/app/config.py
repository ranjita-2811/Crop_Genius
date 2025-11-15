from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "CropGenius API"
    api_v1_prefix: str = "/api"

    openweather_api_key: str = Field(default="", description="OpenWeatherMap API key")
    google_translate_api_key: str = Field(default="", description="Google Translate API key")
    mongo_url: str = Field(default="mongodb://localhost:27017", description="Mongo connection string")
    mongo_db_name: str = Field(default="cropgenius", description="Mongo database name")
    mongo_collection_scans: str = Field(default="scans")
    mongo_collection_chats: str = Field(default="chats")

    model_path: str = Field(default="models/mobilenet_v2")
    allowed_hosts: List[str] = Field(default_factory=lambda: ["*"])
    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    llm_base_url: str = Field(default="", description="Cursor/LLM base URL")
    llm_api_key: str = Field(default="", description="Cursor/LLM API key")
    llm_model: str = Field(default="cropgenius-assistant", description="LLM model name")

    default_language: str = Field(default="en")
    enable_stub_predictions: bool = Field(default=True)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()

