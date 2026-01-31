"""Configuration management for MCP Apple TV."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class AppleTVSettings(BaseSettings):
    """Apple TV configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    # Can specify device by IP, name, or identifier
    host: Optional[str] = Field(default=None, alias="APPLETV_HOST")
    name: Optional[str] = Field(default=None, alias="APPLETV_NAME")
    identifier: Optional[str] = Field(default=None, alias="APPLETV_IDENTIFIER")

    # Pairing credentials (stored after initial pairing)
    airplay_credentials: Optional[str] = Field(default=None, alias="APPLETV_AIRPLAY_CREDENTIALS")
    companion_credentials: Optional[str] = Field(default=None, alias="APPLETV_COMPANION_CREDENTIALS")
    mrp_credentials: Optional[str] = Field(default=None, alias="APPLETV_MRP_CREDENTIALS")


class ServerSettings(BaseSettings):
    """Server configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="0.0.0.0", alias="MCP_HOST")
    port: int = Field(default=8080, alias="MCP_PORT")
    debug: bool = Field(default=False, alias="MCP_DEBUG")


class Settings:
    """Combined settings."""

    def __init__(self):
        self.appletv = AppleTVSettings()
        self.server = ServerSettings()


settings = Settings()
