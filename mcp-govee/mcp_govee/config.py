"""Configuration management for MCP Govee."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class GoveeSettings(BaseSettings):
    """Govee device configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="", alias="GOVEE_HOST")
    discovery_timeout: float = Field(default=3.0, alias="GOVEE_DISCOVERY_TIMEOUT")
    command_timeout: float = Field(default=3.0, alias="GOVEE_COMMAND_TIMEOUT")


class ServerSettings(BaseSettings):
    """MCP server configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="0.0.0.0", alias="MCP_HOST")
    port: int = Field(default=8080, alias="MCP_PORT")
    debug: bool = Field(default=False, alias="MCP_DEBUG")


class Settings:
    """Combined settings."""

    def __init__(self):
        self.govee = GoveeSettings()
        self.server = ServerSettings()


settings = Settings()
