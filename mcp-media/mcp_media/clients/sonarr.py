"""Sonarr API client with full API support."""

import httpx
from typing import Any, Optional
from ..config import settings


class SonarrClient:
    """Client for Sonarr API v3."""

    def __init__(self):
        self.base_url = settings.sonarr.base_url
        self.api_key = settings.sonarr.api_key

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
        """Make an API request to Sonarr."""
        url = f"{self.base_url}/api/v3/{endpoint}"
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

    # ==================== Series ====================

    async def get_series(self, include_season_images: bool = False) -> list[dict]:
        """Get all series."""
        params = {"includeSeasonImages": include_season_images}
        return await self._request("GET", "series", params=params)

    async def get_series_by_id(self, series_id: int, include_season_images: bool = False) -> dict:
        """Get a specific series by ID."""
        params = {"includeSeasonImages": include_season_images}
        return await self._request("GET", f"series/{series_id}", params=params)

    async def add_series(self, series_data: dict) -> dict:
        """Add a new series."""
        return await self._request("POST", "series", json=series_data)

    async def update_series(self, series_id: int, series_data: dict) -> dict:
        """Update an existing series."""
        return await self._request("PUT", f"series/{series_id}", json=series_data)

    async def delete_series(
        self, series_id: int, delete_files: bool = False, add_import_exclusion: bool = False
    ) -> None:
        """Delete a series."""
        params = {"deleteFiles": delete_files, "addImportListExclusion": add_import_exclusion}
        await self._request("DELETE", f"series/{series_id}", params=params)

    async def lookup_series(self, term: str) -> list[dict]:
        """Search for series to add."""
        return await self._request("GET", "series/lookup", params={"term": term})

    # ==================== Episodes ====================

    async def get_episodes(self, series_id: Optional[int] = None, season_number: Optional[int] = None) -> list[dict]:
        """Get episodes, optionally filtered by series and season."""
        params = {}
        if series_id is not None:
            params["seriesId"] = series_id
        if season_number is not None:
            params["seasonNumber"] = season_number
        return await self._request("GET", "episode", params=params)

    async def get_episode_by_id(self, episode_id: int) -> dict:
        """Get a specific episode by ID."""
        return await self._request("GET", f"episode/{episode_id}")

    async def update_episode(self, episode_id: int, episode_data: dict) -> dict:
        """Update an episode."""
        return await self._request("PUT", f"episode/{episode_id}", json=episode_data)

    async def set_episode_monitored(self, episode_ids: list[int], monitored: bool) -> list[dict]:
        """Set monitoring status for episodes."""
        return await self._request(
            "PUT", "episode/monitor", json={"episodeIds": episode_ids, "monitored": monitored}
        )

    # ==================== Episode Files ====================

    async def get_episode_files(self, series_id: int) -> list[dict]:
        """Get episode files for a series."""
        return await self._request("GET", "episodefile", params={"seriesId": series_id})

    async def get_episode_file_by_id(self, file_id: int) -> dict:
        """Get a specific episode file."""
        return await self._request("GET", f"episodefile/{file_id}")

    async def delete_episode_file(self, file_id: int) -> None:
        """Delete an episode file."""
        await self._request("DELETE", f"episodefile/{file_id}")

    # ==================== Calendar ====================

    async def get_calendar(
        self,
        start: Optional[str] = None,
        end: Optional[str] = None,
        unmonitored: bool = False,
        include_series: bool = False,
    ) -> list[dict]:
        """Get calendar episodes."""
        params = {"unmonitored": unmonitored, "includeSeries": include_series}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        return await self._request("GET", "calendar", params=params)

    # ==================== History ====================

    async def get_history(
        self,
        page: int = 1,
        page_size: int = 20,
        sort_key: str = "date",
        sort_direction: str = "descending",
        include_series: bool = False,
        include_episode: bool = False,
    ) -> dict:
        """Get download history."""
        params = {
            "page": page,
            "pageSize": page_size,
            "sortKey": sort_key,
            "sortDirection": sort_direction,
            "includeSeries": include_series,
            "includeEpisode": include_episode,
        }
        return await self._request("GET", "history", params=params)

    async def get_history_since(self, date: str, include_series: bool = False, include_episode: bool = False) -> list[dict]:
        """Get history since a specific date."""
        params = {"date": date, "includeSeries": include_series, "includeEpisode": include_episode}
        return await self._request("GET", "history/since", params=params)

    async def mark_failed(self, history_id: int) -> None:
        """Mark a download as failed."""
        await self._request("POST", f"history/failed/{history_id}")

    # ==================== Wanted ====================

    async def get_wanted_missing(
        self,
        page: int = 1,
        page_size: int = 20,
        include_series: bool = False,
        monitored_only: bool = True,
    ) -> dict:
        """Get missing episodes."""
        params = {
            "page": page,
            "pageSize": page_size,
            "includeSeries": include_series,
            "monitored": monitored_only,
        }
        return await self._request("GET", "wanted/missing", params=params)

    async def get_wanted_cutoff(
        self,
        page: int = 1,
        page_size: int = 20,
        include_series: bool = False,
        monitored_only: bool = True,
    ) -> dict:
        """Get episodes below quality cutoff."""
        params = {
            "page": page,
            "pageSize": page_size,
            "includeSeries": include_series,
            "monitored": monitored_only,
        }
        return await self._request("GET", "wanted/cutoff", params=params)

    # ==================== Queue ====================

    async def get_queue(
        self,
        page: int = 1,
        page_size: int = 20,
        include_series: bool = False,
        include_episode: bool = False,
    ) -> dict:
        """Get download queue."""
        params = {
            "page": page,
            "pageSize": page_size,
            "includeSeries": include_series,
            "includeEpisode": include_episode,
        }
        return await self._request("GET", "queue", params=params)

    async def delete_queue_item(
        self, queue_id: int, remove_from_client: bool = True, blocklist: bool = False
    ) -> None:
        """Remove an item from the queue."""
        params = {"removeFromClient": remove_from_client, "blocklist": blocklist}
        await self._request("DELETE", f"queue/{queue_id}", params=params)

    # ==================== Quality Profiles ====================

    async def get_quality_profiles(self) -> list[dict]:
        """Get all quality profiles."""
        return await self._request("GET", "qualityprofile")

    async def get_quality_profile_by_id(self, profile_id: int) -> dict:
        """Get a specific quality profile."""
        return await self._request("GET", f"qualityprofile/{profile_id}")

    async def create_quality_profile(self, profile_data: dict) -> dict:
        """Create a quality profile."""
        return await self._request("POST", "qualityprofile", json=profile_data)

    async def update_quality_profile(self, profile_id: int, profile_data: dict) -> dict:
        """Update a quality profile."""
        return await self._request("PUT", f"qualityprofile/{profile_id}", json=profile_data)

    async def delete_quality_profile(self, profile_id: int) -> None:
        """Delete a quality profile."""
        await self._request("DELETE", f"qualityprofile/{profile_id}")

    # ==================== Root Folders ====================

    async def get_root_folders(self) -> list[dict]:
        """Get all root folders."""
        return await self._request("GET", "rootfolder")

    async def add_root_folder(self, path: str) -> dict:
        """Add a root folder."""
        return await self._request("POST", "rootfolder", json={"path": path})

    async def delete_root_folder(self, folder_id: int) -> None:
        """Delete a root folder."""
        await self._request("DELETE", f"rootfolder/{folder_id}")

    # ==================== Tags ====================

    async def get_tags(self) -> list[dict]:
        """Get all tags."""
        return await self._request("GET", "tag")

    async def create_tag(self, label: str) -> dict:
        """Create a tag."""
        return await self._request("POST", "tag", json={"label": label})

    async def delete_tag(self, tag_id: int) -> None:
        """Delete a tag."""
        await self._request("DELETE", f"tag/{tag_id}")

    # ==================== Commands ====================

    async def execute_command(self, command_name: str, **kwargs) -> dict:
        """Execute a command."""
        body = {"name": command_name, **kwargs}
        return await self._request("POST", "command", json=body)

    async def get_commands(self) -> list[dict]:
        """Get all running commands."""
        return await self._request("GET", "command")

    async def get_command_by_id(self, command_id: int) -> dict:
        """Get a specific command status."""
        return await self._request("GET", f"command/{command_id}")

    async def refresh_series(self, series_id: Optional[int] = None) -> dict:
        """Refresh series metadata."""
        kwargs = {}
        if series_id is not None:
            kwargs["seriesId"] = series_id
        return await self.execute_command("RefreshSeries", **kwargs)

    async def rescan_series(self, series_id: Optional[int] = None) -> dict:
        """Rescan series files."""
        kwargs = {}
        if series_id is not None:
            kwargs["seriesId"] = series_id
        return await self.execute_command("RescanSeries", **kwargs)

    async def episode_search(self, episode_ids: list[int]) -> dict:
        """Search for specific episodes."""
        return await self.execute_command("EpisodeSearch", episodeIds=episode_ids)

    async def season_search(self, series_id: int, season_number: int) -> dict:
        """Search for a season."""
        return await self.execute_command("SeasonSearch", seriesId=series_id, seasonNumber=season_number)

    async def series_search(self, series_id: int) -> dict:
        """Search for all episodes of a series."""
        return await self.execute_command("SeriesSearch", seriesId=series_id)

    async def rename_series(self, series_ids: list[int]) -> dict:
        """Rename series files."""
        return await self.execute_command("RenameSeries", seriesIds=series_ids)

    # ==================== System ====================

    async def get_system_status(self) -> dict:
        """Get system status."""
        return await self._request("GET", "system/status")

    async def get_health(self) -> list[dict]:
        """Get health check results."""
        return await self._request("GET", "health")

    async def get_disk_space(self) -> list[dict]:
        """Get disk space information."""
        return await self._request("GET", "diskspace")

    async def get_backups(self) -> list[dict]:
        """Get available backups."""
        return await self._request("GET", "system/backup")

    # ==================== Indexers ====================

    async def get_indexers(self) -> list[dict]:
        """Get all indexers."""
        return await self._request("GET", "indexer")

    async def get_indexer_by_id(self, indexer_id: int) -> dict:
        """Get a specific indexer."""
        return await self._request("GET", f"indexer/{indexer_id}")

    async def test_indexer(self, indexer_data: dict) -> None:
        """Test an indexer configuration."""
        await self._request("POST", "indexer/test", json=indexer_data)

    # ==================== Download Clients ====================

    async def get_download_clients(self) -> list[dict]:
        """Get all download clients."""
        return await self._request("GET", "downloadclient")

    async def get_download_client_by_id(self, client_id: int) -> dict:
        """Get a specific download client."""
        return await self._request("GET", f"downloadclient/{client_id}")

    async def test_download_client(self, client_data: dict) -> None:
        """Test a download client configuration."""
        await self._request("POST", "downloadclient/test", json=client_data)

    # ==================== Blocklist ====================

    async def get_blocklist(self, page: int = 1, page_size: int = 20) -> dict:
        """Get blocklisted downloads."""
        params = {"page": page, "pageSize": page_size}
        return await self._request("GET", "blocklist", params=params)

    async def delete_blocklist_item(self, blocklist_id: int) -> None:
        """Remove an item from the blocklist."""
        await self._request("DELETE", f"blocklist/{blocklist_id}")

    # ==================== Languages ====================

    async def get_languages(self) -> list[dict]:
        """Get available languages."""
        return await self._request("GET", "language")

    # ==================== Custom Formats ====================

    async def get_custom_formats(self) -> list[dict]:
        """Get all custom formats."""
        return await self._request("GET", "customformat")

    async def get_custom_format_by_id(self, format_id: int) -> dict:
        """Get a specific custom format."""
        return await self._request("GET", f"customformat/{format_id}")

    # ==================== Manual Import ====================

    async def get_manual_import(
        self, folder: str, download_id: Optional[str] = None, filter_existing_files: bool = True
    ) -> list[dict]:
        """Get files for manual import."""
        params = {"folder": folder, "filterExistingFiles": filter_existing_files}
        if download_id:
            params["downloadId"] = download_id
        return await self._request("GET", "manualimport", params=params)

    async def process_manual_import(self, files: list[dict]) -> None:
        """Process manual imports."""
        await self._request("POST", "manualimport", json=files)

    # ==================== Notifications ====================

    async def get_notifications(self) -> list[dict]:
        """Get all notification connections."""
        return await self._request("GET", "notification")

    async def test_notifications(self) -> None:
        """Test all notification connections."""
        await self._request("POST", "notification/testall")

    # ==================== Rename ====================

    async def get_rename_preview(self, series_id: int, season_number: Optional[int] = None) -> list[dict]:
        """Preview rename for a series."""
        params = {"seriesId": series_id}
        if season_number is not None:
            params["seasonNumber"] = season_number
        return await self._request("GET", "rename", params=params)

    # ==================== Parse ====================

    async def parse(self, title: str) -> dict:
        """Parse a title string."""
        return await self._request("GET", "parse", params={"title": title})
