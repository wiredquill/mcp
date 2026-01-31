"""Trailarr API client for trailer management."""

import httpx
from typing import Any, Optional
from ..config import settings


class TrailarrClient:
    """Client for Trailarr API."""

    def __init__(self):
        self.base_url = settings.trailarr.base_url
        self.api_key = settings.trailarr.api_key

    def _headers(self) -> dict:
        return {
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
    ) -> Any:
        """Make an API request to Trailarr."""
        url = f"{self.base_url}/api/v1/{endpoint}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=method,
                url=url,
                headers=self._headers(),
                params=params,
                json=json,
            )
            response.raise_for_status()
            if response.content:
                return response.json()
            return None

    # ==================== Health ====================

    async def get_status(self) -> dict:
        """Get server health status."""
        url = f"{self.base_url}/status"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=self._headers())
            response.raise_for_status()
            return response.json()

    # ==================== Media ====================

    async def get_all_media(self) -> list[dict]:
        """Get all media items."""
        return await self._request("GET", "media/all_raw")

    async def get_media(self, media_id: int) -> dict:
        """Get a specific media item by ID."""
        return await self._request("GET", f"media/{media_id}")

    async def search_media(self, query: str) -> list[dict]:
        """Search media by query term."""
        return await self._request("GET", "media/search", params={"query": query})

    async def get_media_downloads(self, media_id: int) -> list[dict]:
        """Get downloads for a specific media item."""
        return await self._request("GET", f"media/{media_id}/downloads")

    async def get_media_files(self, media_id: int) -> dict:
        """Get file structure for a media item."""
        return await self._request("GET", f"media/{media_id}/files")

    async def download_trailer(self, media_id: int) -> dict:
        """Download trailer for a media item."""
        return await self._request("POST", f"media/{media_id}/download")

    async def search_trailer(self, media_id: int) -> dict:
        """Search for a trailer for a media item."""
        return await self._request("POST", f"media/{media_id}/search")

    async def delete_trailer(self, media_id: int) -> None:
        """Delete trailer file for a media item."""
        await self._request("DELETE", f"media/{media_id}/trailer")

    async def set_media_monitored(self, media_id: int, monitored: bool) -> dict:
        """Enable or disable monitoring for a media item."""
        return await self._request("POST", f"media/{media_id}/monitor", json={"monitor": monitored})

    async def update_trailer_id(self, media_id: int, youtube_id: str) -> dict:
        """Update YouTube trailer ID for a media item."""
        return await self._request("POST", f"media/{media_id}/update", json={"yt_id": youtube_id})

    async def rescan_media_files(self, media_id: int) -> dict:
        """Rescan files for a media item."""
        return await self._request("POST", f"media/{media_id}/rescan_files")

    async def batch_update_media(self, updates: list[dict]) -> dict:
        """Bulk update multiple media items."""
        return await self._request("POST", "media/batch_update", json=updates)

    async def get_recent_downloads(self) -> list[dict]:
        """Get recently downloaded media."""
        return await self._request("GET", "media/downloads_raw")

    # ==================== Connections ====================

    async def get_connections(self) -> list[dict]:
        """Get all connections (Radarr/Sonarr)."""
        return await self._request("GET", "connections/")

    async def get_connection(self, connection_id: int) -> dict:
        """Get a specific connection."""
        return await self._request("GET", f"connections/{connection_id}")

    async def create_connection(self, connection_data: dict) -> dict:
        """Create a new connection."""
        return await self._request("POST", "connections/", json=connection_data)

    async def update_connection(self, connection_id: int, connection_data: dict) -> dict:
        """Update a connection."""
        return await self._request("PUT", f"connections/{connection_id}", json=connection_data)

    async def delete_connection(self, connection_id: int) -> None:
        """Delete a connection."""
        await self._request("DELETE", f"connections/{connection_id}")

    async def test_connection(self, connection_data: dict) -> dict:
        """Test connection credentials."""
        return await self._request("POST", "connections/test", json=connection_data)

    async def refresh_connection(self, connection_id: int) -> dict:
        """Refresh data from a connection."""
        return await self._request("GET", f"connections/{connection_id}/refresh")

    async def get_root_folders(self, connection_data: dict) -> list[dict]:
        """Get root folders from a connection."""
        return await self._request("POST", "connections/rootfolders", json=connection_data)

    # ==================== Tasks ====================

    async def get_scheduled_tasks(self) -> list[dict]:
        """Get scheduled tasks."""
        return await self._request("GET", "tasks/schedules")

    async def get_task_queue(self) -> dict:
        """Get current task queue status."""
        return await self._request("GET", "tasks/queue")

    async def run_task(self, task_id: str) -> dict:
        """Execute a task immediately."""
        return await self._request("GET", f"tasks/run/{task_id}")

    # ==================== Settings ====================

    async def get_settings(self) -> dict:
        """Get application settings."""
        return await self._request("GET", "settings/")

    async def get_stats(self) -> dict:
        """Get server statistics."""
        return await self._request("GET", "settings/stats")

    async def update_setting(self, setting_data: dict) -> dict:
        """Update an application setting."""
        return await self._request("PUT", "settings/update", json=setting_data)

    # ==================== Trailer Profiles ====================

    async def get_trailer_profiles(self) -> list[dict]:
        """Get all trailer profiles."""
        return await self._request("GET", "trailerprofiles/")

    async def get_trailer_profile(self, profile_id: int) -> dict:
        """Get a specific trailer profile."""
        return await self._request("GET", f"trailerprofiles/{profile_id}")

    async def create_trailer_profile(self, profile_data: dict) -> dict:
        """Create a new trailer profile."""
        return await self._request("POST", "trailerprofiles/", json=profile_data)

    async def update_trailer_profile(self, profile_id: int, profile_data: dict) -> dict:
        """Update a trailer profile."""
        return await self._request("PUT", f"trailerprofiles/{profile_id}", json=profile_data)

    async def delete_trailer_profile(self, profile_id: int) -> None:
        """Delete a trailer profile."""
        await self._request("DELETE", f"trailerprofiles/{profile_id}")

    # ==================== Custom Filters ====================

    async def get_custom_filters(self) -> list[dict]:
        """Get all custom filters."""
        return await self._request("GET", "customfilters/")

    async def get_movie_filters(self) -> list[dict]:
        """Get movie filters."""
        return await self._request("GET", "customfilters/movie")

    async def get_series_filters(self) -> list[dict]:
        """Get series filters."""
        return await self._request("GET", "customfilters/series")

    async def create_custom_filter(self, filter_data: dict) -> dict:
        """Create or update a custom filter."""
        return await self._request("POST", "customfilters/", json=filter_data)

    async def delete_custom_filter(self, filter_id: int) -> None:
        """Delete a custom filter."""
        await self._request("DELETE", f"customfilters/{filter_id}")

    # ==================== Logs ====================

    async def get_logs(self, level: Optional[str] = None, limit: int = 100) -> list[dict]:
        """Get logs with optional filtering."""
        params = {"limit": limit}
        if level:
            params["level"] = level
        return await self._request("GET", "logs/raw", params=params)

    async def download_logs(self) -> bytes:
        """Download log files."""
        url = f"{self.base_url}/api/v1/logs/download"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=self._headers())
            response.raise_for_status()
            return response.content

    # ==================== Utility ====================

    async def ping(self) -> bool:
        """Check if Trailarr is reachable."""
        try:
            await self.get_status()
            return True
        except Exception:
            return False
