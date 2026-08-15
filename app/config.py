from __future__ import annotations

import os
from functools import lru_cache

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables.
    """

    # --------------------------------------------------------------
    # Application
    # --------------------------------------------------------------

    app_name: str = "TripAI"

    app_version: str = "0.1.0"

    environment: str = "development"

    tripai_api_only: bool = False

    # --------------------------------------------------------------
    # Database
    # --------------------------------------------------------------

    database_url: str

    # --------------------------------------------------------------
    # Redis
    # --------------------------------------------------------------

    redis_url: str

    # --------------------------------------------------------------
    # Tavily MCP
    # --------------------------------------------------------------

    tavily_mcp_url: str

    tavily_api_key: str

    # --------------------------------------------------------------
    # Flight MCP
    # --------------------------------------------------------------

    flight_mcp_url: str

    # --------------------------------------------------------------
    # Aviationstack
    # --------------------------------------------------------------

    aviationstack_api_key: str

    # --------------------------------------------------------------
    # Hotel MCP
    # --------------------------------------------------------------

    hotel_mcp_url: str

    # --------------------------------------------------------------
    # Hotelbeds
    # --------------------------------------------------------------

    hotelbeds_api_key: str

    hotelbeds_secret: str

    hotelbeds_destination_code_overrides: str = ""

    # --------------------------------------------------------------
    # Groq
    # --------------------------------------------------------------

    groq_api_key: str

    groq_model: str = "openai/gpt-oss-120b"

    groq_base_url: str = (
        "https://api.groq.com/openai/v1"
    )

    # --------------------------------------------------------------
    # LangSmith
    # --------------------------------------------------------------

    langsmith_tracing: bool = False

    langsmith_api_key: str = ""

    langsmith_project: str = "tripAI"

    langsmith_endpoint: str = (
        "https://api.smith.langchain.com"
    )

    # --------------------------------------------------------------
    # Pydantic settings
    # --------------------------------------------------------------

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


# ==================================================================
# SETTINGS FACTORY
# ==================================================================


@lru_cache
def get_settings() -> Settings:
    """
    Return cached application settings.

    LangSmith values are also exposed through os.environ so the
    LangChain/LangSmith tracing runtime can discover them.
    """

    settings = Settings()

    # --------------------------------------------------------------
    # LangSmith environment
    # --------------------------------------------------------------

    os.environ["LANGSMITH_TRACING"] = (
        "true"
        if settings.langsmith_tracing
        else "false"
    )

    if settings.langsmith_api_key:
        os.environ["LANGSMITH_API_KEY"] = (
            settings.langsmith_api_key
        )

    os.environ["LANGSMITH_PROJECT"] = (
        settings.langsmith_project
    )

    os.environ["LANGSMITH_ENDPOINT"] = (
        settings.langsmith_endpoint
    )

    return settings
