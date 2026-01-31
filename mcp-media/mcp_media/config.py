"""Configuration management for MCP Media."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class SonarrSettings(BaseSettings):
    """Sonarr configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="localhost", alias="SONARR_HOST")
    port: int = Field(default=8989, alias="SONARR_PORT")
    api_key: str = Field(default="", alias="SONARR_API_KEY")
    ssl: bool = Field(default=False, alias="SONARR_SSL")

    @property
    def base_url(self) -> str:
        protocol = "https" if self.ssl else "http"
        return f"{protocol}://{self.host}:{self.port}"


class RadarrSettings(BaseSettings):
    """Radarr configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="localhost", alias="RADARR_HOST")
    port: int = Field(default=7878, alias="RADARR_PORT")
    api_key: str = Field(default="", alias="RADARR_API_KEY")
    ssl: bool = Field(default=False, alias="RADARR_SSL")

    @property
    def base_url(self) -> str:
        protocol = "https" if self.ssl else "http"
        return f"{protocol}://{self.host}:{self.port}"


class PlexSettings(BaseSettings):
    """Plex configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="localhost", alias="PLEX_HOST")
    port: int = Field(default=32400, alias="PLEX_PORT")
    token: str = Field(default="", alias="PLEX_TOKEN")
    ssl: bool = Field(default=False, alias="PLEX_SSL")

    @property
    def base_url(self) -> str:
        protocol = "https" if self.ssl else "http"
        return f"{protocol}://{self.host}:{self.port}"


class TrailarrSettings(BaseSettings):
    """Trailarr configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="localhost", alias="TRAILARR_HOST")
    port: int = Field(default=7889, alias="TRAILARR_PORT")
    api_key: str = Field(default="", alias="TRAILARR_API_KEY")
    ssl: bool = Field(default=False, alias="TRAILARR_SSL")

    @property
    def base_url(self) -> str:
        protocol = "https" if self.ssl else "http"
        return f"{protocol}://{self.host}:{self.port}"


class ServerSettings(BaseSettings):
    """Server configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="0.0.0.0", alias="MCP_HOST")
    port: int = Field(default=8080, alias="MCP_PORT")
    debug: bool = Field(default=False, alias="MCP_DEBUG")


class Settings:
    """Combined settings for all services."""

    def __init__(self):
        self.sonarr = SonarrSettings()
        self.radarr = RadarrSettings()
        self.plex = PlexSettings()
        self.trailarr = TrailarrSettings()
        self.server = ServerSettings()


settings = Settings()
