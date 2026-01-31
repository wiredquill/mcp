"""Configuration management for MCP Home Assistant."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class HomeAssistantSettings(BaseSettings):
    """Home Assistant configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="localhost", alias="HASS_HOST")
    port: int = Field(default=8123, alias="HASS_PORT")
    token: str = Field(default="", alias="HASS_TOKEN")
    ssl: bool = Field(default=False, alias="HASS_SSL")

    @property
    def base_url(self) -> str:
        protocol = "https" if self.ssl else "http"
        return f"{protocol}://{self.host}:{self.port}"

    @property
    def ws_url(self) -> str:
        protocol = "wss" if self.ssl else "ws"
        return f"{protocol}://{self.host}:{self.port}/api/websocket"


class ServerSettings(BaseSettings):
    """Server configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="0.0.0.0", alias="MCP_HOST")
    port: int = Field(default=8080, alias="MCP_PORT")
    debug: bool = Field(default=False, alias="MCP_DEBUG")


class Settings:
    """Combined settings."""

    def __init__(self):
        self.hass = HomeAssistantSettings()
        self.server = ServerSettings()


settings = Settings()
