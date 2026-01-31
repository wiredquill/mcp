"""Configuration management for MCP Hue."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class HueSettings(BaseSettings):
    """Philips Hue Bridge configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="localhost", alias="HUE_HOST")
    api_key: str = Field(default="", alias="HUE_API_KEY")
    ssl: bool = Field(default=True, alias="HUE_SSL")

    @property
    def base_url(self) -> str:
        """Get the base URL for the Hue Bridge API v2."""
        protocol = "https" if self.ssl else "http"
        return f"{protocol}://{self.host}"

    @property
    def api_url(self) -> str:
        """Get the API URL for Hue API v2 (CLIP)."""
        return f"{self.base_url}/clip/v2"


class ServerSettings(BaseSettings):
    """Server configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="0.0.0.0", alias="MCP_HOST")
    port: int = Field(default=8080, alias="MCP_PORT")
    debug: bool = Field(default=False, alias="MCP_DEBUG")


class Settings:
    """Combined settings."""

    def __init__(self):
        self.hue = HueSettings()
        self.server = ServerSettings()


settings = Settings()
