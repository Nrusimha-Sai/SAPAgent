"""
Application settings using pydantic-settings.

All configuration is loaded from environment variables or a .env file.
No hardcoded URLs, credentials, timeouts, or limits anywhere else in
the codebase.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class SAPSettings(BaseSettings):
    """SAP S/4HANA OData connection settings."""

    model_config = SettingsConfigDict(
        env_prefix="SAP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    sales_order_url: str = Field(
        default="https://yawss4hsbx.sapyash.com:44301/sap/opu/odata4/sap/api_salesorder/srvd_a2x/sap/salesorder/0001",
        description="SAP S/4HANA Sales Order OData base URL",
    )
    purchase_order_url: str = Field(
        default="https://yawss4hsbx.sapyash.com:44301/sap/opu/odata4/sap/api_purchaseorder_2/srvd_a2x/sap/purchaseorder/0001",
        description="SAP S/4HANA Purchase Order OData base URL",
    )
    username: str = Field(default="", description="SAP username for Basic Auth")
    password: str = Field(default="", description="SAP password for Basic Auth")
    client: str = Field(default="", description="SAP Client ID (e.g., 100)")
    timeout: float = Field(
        default=30.0, description="HTTP request timeout in seconds"
    )
    retry_count: int = Field(
        default=3, description="Number of retries for transient failures"
    )
    retry_backoff: float = Field(
        default=1.0, description="Base backoff delay between retries (seconds)"
    )
    max_page_size: int = Field(
        default=1000, description="Maximum records per page"
    )
    max_pages: int = Field(
        default=10, description="Maximum pages to fetch via pagination"
    )
    verify_ssl: bool = Field(
        default=True, description="Verify SSL certificates"
    )


class LLMSettings(BaseSettings):
    """LLM (OpenAI) configuration settings."""

    model_config = SettingsConfigDict(
        env_prefix="LLM_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_key: str = Field(default="", description="OpenAI API key")
    model: str = Field(
        default="gpt-4o-mini",
        description="OpenAI model name",
    )
    temperature: float = Field(
        default=0.1,
        description="LLM temperature (low for deterministic intent parsing)",
    )
    max_tokens: int = Field(
        default=1024, description="Maximum tokens in LLM response"
    )
    intent_temperature: float = Field(
        default=0.0,
        description="Temperature for intent parsing (should be 0 for determinism)",
    )
    response_temperature: float = Field(
        default=0.3,
        description="Temperature for response generation (slightly creative)",
    )
    timeout: float = Field(
        default=30.0, description="LLM API timeout in seconds"
    )
    retry_count: int = Field(
        default=2, description="Number of retries for LLM API failures"
    )


class AppSettings(BaseSettings):
    """Application-level settings."""

    model_config = SettingsConfigDict(
        env_prefix="APP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    name: str = Field(
        default="SAP Analytical AI",
        description="Application name",
    )
    version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(
        default="json", description="Log format: json or console"
    )
    cors_origins: list[str] = Field(
        default=["*"], description="CORS allowed origins"
    )
    enable_docs: bool = Field(
        default=True, description="Enable OpenAPI docs"
    )


class Settings(BaseSettings):
    """Root settings container aggregating all configuration sections."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    sap: SAPSettings = Field(default_factory=SAPSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    app: AppSettings = Field(default_factory=AppSettings)


@lru_cache
def get_settings() -> Settings:
    """Get cached application settings.

    Returns the singleton Settings instance. Uses lru_cache so the .env
    file and environment variables are read only once.
    """
    return Settings()
