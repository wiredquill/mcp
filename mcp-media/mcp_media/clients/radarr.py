"""Radarr API client with full API support."""

import httpx
from typing import Any, Optional
from ..config import settings


class RadarrClient:
    """Client for Radarr API v3."""

    def __init__(self):
        self.base_url = settings.radarr.base_url
        self.api_key = settings.radarr.api_key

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
        """Make an API request to Radarr."""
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

    # ==================== Movies ====================

    async def get_movies(self, tmdb_id: Optional[int] = None) -> list[dict]:
        """Get all movies or a specific movie by TMDB ID."""
        params = {}
        if tmdb_id is not None:
            params["tmdbId"] = tmdb_id
        return await self._request("GET", "movie", params=params)

    async def get_movie_by_id(self, movie_id: int) -> dict:
        """Get a specific movie by ID."""
        return await self._request("GET", f"movie/{movie_id}")

    async def add_movie(self, movie_data: dict) -> dict:
        """Add a new movie."""
        return await self._request("POST", "movie", json=movie_data)

    async def update_movie(self, movie_id: int, movie_data: dict, move_files: bool = False) -> dict:
        """Update an existing movie."""
        params = {"moveFiles": move_files}
        return await self._request("PUT", f"movie/{movie_id}", params=params, json=movie_data)

    async def delete_movie(
        self, movie_id: int, delete_files: bool = False, add_import_exclusion: bool = False
    ) -> None:
        """Delete a movie."""
        params = {"deleteFiles": delete_files, "addImportExclusion": add_import_exclusion}
        await self._request("DELETE", f"movie/{movie_id}", params=params)

    async def lookup_movie(self, term: str) -> list[dict]:
        """Search for movies to add."""
        return await self._request("GET", "movie/lookup", params={"term": term})

    async def lookup_movie_by_tmdb(self, tmdb_id: int) -> dict:
        """Lookup movie by TMDB ID."""
        return await self._request("GET", f"movie/lookup/tmdb", params={"tmdbId": tmdb_id})

    async def lookup_movie_by_imdb(self, imdb_id: str) -> dict:
        """Lookup movie by IMDB ID."""
        return await self._request("GET", f"movie/lookup/imdb", params={"imdbId": imdb_id})

    async def bulk_edit_movies(self, movie_data: dict) -> list[dict]:
        """Bulk edit movies."""
        return await self._request("PUT", "movie/editor", json=movie_data)

    async def bulk_delete_movies(
        self, movie_ids: list[int], delete_files: bool = False, add_import_exclusion: bool = False
    ) -> None:
        """Bulk delete movies."""
        body = {
            "movieIds": movie_ids,
            "deleteFiles": delete_files,
            "addImportExclusion": add_import_exclusion,
        }
        await self._request("DELETE", "movie/editor", json=body)

    # ==================== Movie Files ====================

    async def get_movie_files(self, movie_id: int) -> list[dict]:
        """Get movie files for a movie."""
        return await self._request("GET", "moviefile", params={"movieId": movie_id})

    async def get_movie_file_by_id(self, file_id: int) -> dict:
        """Get a specific movie file."""
        return await self._request("GET", f"moviefile/{file_id}")

    async def delete_movie_file(self, file_id: int) -> None:
        """Delete a movie file."""
        await self._request("DELETE", f"moviefile/{file_id}")

    async def bulk_delete_movie_files(self, file_ids: list[int]) -> None:
        """Bulk delete movie files."""
        await self._request("DELETE", "moviefile/bulk", json={"movieFileIds": file_ids})

    # ==================== Calendar ====================

    async def get_calendar(
        self,
        start: Optional[str] = None,
        end: Optional[str] = None,
        unmonitored: bool = False,
    ) -> list[dict]:
        """Get calendar movies."""
        params = {"unmonitored": unmonitored}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        return await self._request("GET", "calendar", params=params)

    # ==================== Collections ====================

    async def get_collections(self, tmdb_id: Optional[int] = None) -> list[dict]:
        """Get all collections."""
        params = {}
        if tmdb_id:
            params["tmdbId"] = tmdb_id
        return await self._request("GET", "collection", params=params)

    async def get_collection_by_id(self, collection_id: int) -> dict:
        """Get a specific collection."""
        return await self._request("GET", f"collection/{collection_id}")

    async def update_collection(self, collection_id: int, collection_data: dict) -> dict:
        """Update a collection."""
        return await self._request("PUT", f"collection/{collection_id}", json=collection_data)

    # ==================== History ====================

    async def get_history(
        self,
        page: int = 1,
        page_size: int = 20,
        sort_key: str = "date",
        sort_direction: str = "descending",
        include_movie: bool = False,
    ) -> dict:
        """Get download history."""
        params = {
            "page": page,
            "pageSize": page_size,
            "sortKey": sort_key,
            "sortDirection": sort_direction,
            "includeMovie": include_movie,
        }
        return await self._request("GET", "history", params=params)

    async def get_history_since(self, date: str, include_movie: bool = False) -> list[dict]:
        """Get history since a specific date."""
        params = {"date": date, "includeMovie": include_movie}
        return await self._request("GET", "history/since", params=params)

    async def get_movie_history(self, movie_id: int) -> list[dict]:
        """Get history for a specific movie."""
        return await self._request("GET", "history/movie", params={"movieId": movie_id})

    async def mark_failed(self, history_id: int) -> None:
        """Mark a download as failed."""
        await self._request("POST", f"history/failed/{history_id}")

    # ==================== Wanted ====================

    async def get_wanted_missing(
        self,
        page: int = 1,
        page_size: int = 20,
        monitored_only: bool = True,
    ) -> dict:
        """Get missing movies."""
        params = {
            "page": page,
            "pageSize": page_size,
            "monitored": monitored_only,
        }
        return await self._request("GET", "wanted/missing", params=params)

    async def get_wanted_cutoff(
        self,
        page: int = 1,
        page_size: int = 20,
        monitored_only: bool = True,
    ) -> dict:
        """Get movies below quality cutoff."""
        params = {
            "page": page,
            "pageSize": page_size,
            "monitored": monitored_only,
        }
        return await self._request("GET", "wanted/cutoff", params=params)

    # ==================== Queue ====================

    async def get_queue(
        self,
        page: int = 1,
        page_size: int = 20,
        include_movie: bool = False,
        include_unknown_movie_items: bool = False,
    ) -> dict:
        """Get download queue."""
        params = {
            "page": page,
            "pageSize": page_size,
            "includeMovie": include_movie,
            "includeUnknownMovieItems": include_unknown_movie_items,
        }
        return await self._request("GET", "queue", params=params)

    async def get_queue_details(self, include_movie: bool = False) -> list[dict]:
        """Get detailed queue information."""
        return await self._request("GET", "queue/details", params={"includeMovie": include_movie})

    async def delete_queue_item(
        self,
        queue_id: int,
        remove_from_client: bool = True,
        blocklist: bool = False,
        skip_redownload: bool = False,
    ) -> None:
        """Remove an item from the queue."""
        params = {
            "removeFromClient": remove_from_client,
            "blocklist": blocklist,
            "skipRedownload": skip_redownload,
        }
        await self._request("DELETE", f"queue/{queue_id}", params=params)

    async def grab_queue_item(self, queue_id: int) -> None:
        """Grab an item from the queue."""
        await self._request("POST", f"queue/grab/{queue_id}")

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

    async def get_tag_details(self) -> list[dict]:
        """Get detailed tag information."""
        return await self._request("GET", "tag/detail")

    async def create_tag(self, label: str) -> dict:
        """Create a tag."""
        return await self._request("POST", "tag", json={"label": label})

    async def update_tag(self, tag_id: int, label: str) -> dict:
        """Update a tag."""
        return await self._request("PUT", f"tag/{tag_id}", json={"id": tag_id, "label": label})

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

    async def refresh_movie(self, movie_id: Optional[int] = None) -> dict:
        """Refresh movie metadata."""
        kwargs = {}
        if movie_id is not None:
            kwargs["movieId"] = movie_id
        return await self.execute_command("RefreshMovie", **kwargs)

    async def rescan_movie(self, movie_id: Optional[int] = None) -> dict:
        """Rescan movie files."""
        kwargs = {}
        if movie_id is not None:
            kwargs["movieId"] = movie_id
        return await self.execute_command("RescanMovie", **kwargs)

    async def movie_search(self, movie_ids: list[int]) -> dict:
        """Search for specific movies."""
        return await self.execute_command("MoviesSearch", movieIds=movie_ids)

    async def rename_movie(self, movie_ids: list[int]) -> dict:
        """Rename movie files."""
        return await self.execute_command("RenameMovie", movieIds=movie_ids)

    async def missing_movie_search(self) -> dict:
        """Search for all missing movies."""
        return await self.execute_command("MissingMoviesSearch")

    async def refresh_collections(self) -> dict:
        """Refresh all collections."""
        return await self.execute_command("RefreshCollections")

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

    async def create_indexer(self, indexer_data: dict) -> dict:
        """Create an indexer."""
        return await self._request("POST", "indexer", json=indexer_data)

    async def update_indexer(self, indexer_id: int, indexer_data: dict) -> dict:
        """Update an indexer."""
        return await self._request("PUT", f"indexer/{indexer_id}", json=indexer_data)

    async def delete_indexer(self, indexer_id: int) -> None:
        """Delete an indexer."""
        await self._request("DELETE", f"indexer/{indexer_id}")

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

    async def create_download_client(self, client_data: dict) -> dict:
        """Create a download client."""
        return await self._request("POST", "downloadclient", json=client_data)

    async def update_download_client(self, client_id: int, client_data: dict) -> dict:
        """Update a download client."""
        return await self._request("PUT", f"downloadclient/{client_id}", json=client_data)

    async def delete_download_client(self, client_id: int) -> None:
        """Delete a download client."""
        await self._request("DELETE", f"downloadclient/{client_id}")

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

    async def bulk_delete_blocklist(self, blocklist_ids: list[int]) -> None:
        """Bulk remove items from blocklist."""
        await self._request("DELETE", "blocklist/bulk", json={"ids": blocklist_ids})

    # ==================== Import Lists ====================

    async def get_import_lists(self) -> list[dict]:
        """Get all import lists."""
        return await self._request("GET", "importlist")

    async def get_import_list_by_id(self, list_id: int) -> dict:
        """Get a specific import list."""
        return await self._request("GET", f"importlist/{list_id}")

    async def create_import_list(self, list_data: dict) -> dict:
        """Create an import list."""
        return await self._request("POST", "importlist", json=list_data)

    async def update_import_list(self, list_id: int, list_data: dict) -> dict:
        """Update an import list."""
        return await self._request("PUT", f"importlist/{list_id}", json=list_data)

    async def delete_import_list(self, list_id: int) -> None:
        """Delete an import list."""
        await self._request("DELETE", f"importlist/{list_id}")

    # ==================== Exclusions ====================

    async def get_exclusions(self) -> list[dict]:
        """Get all import list exclusions."""
        return await self._request("GET", "exclusions")

    async def add_exclusion(self, tmdb_id: int, movie_title: str, movie_year: int) -> dict:
        """Add an exclusion."""
        body = {"tmdbId": tmdb_id, "movieTitle": movie_title, "movieYear": movie_year}
        return await self._request("POST", "exclusions", json=body)

    async def delete_exclusion(self, exclusion_id: int) -> None:
        """Delete an exclusion."""
        await self._request("DELETE", f"exclusions/{exclusion_id}")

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

    async def create_custom_format(self, format_data: dict) -> dict:
        """Create a custom format."""
        return await self._request("POST", "customformat", json=format_data)

    async def update_custom_format(self, format_id: int, format_data: dict) -> dict:
        """Update a custom format."""
        return await self._request("PUT", f"customformat/{format_id}", json=format_data)

    async def delete_custom_format(self, format_id: int) -> None:
        """Delete a custom format."""
        await self._request("DELETE", f"customformat/{format_id}")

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

    async def get_rename_preview(self, movie_id: int) -> list[dict]:
        """Preview rename for a movie."""
        return await self._request("GET", "rename", params={"movieId": movie_id})

    # ==================== Parse ====================

    async def parse(self, title: str) -> dict:
        """Parse a title string."""
        return await self._request("GET", "parse", params={"title": title})

    # ==================== Releases ====================

    async def get_releases(self, movie_id: int) -> list[dict]:
        """Get available releases for a movie."""
        return await self._request("GET", "release", params={"movieId": movie_id})

    async def grab_release(self, guid: str, indexer_id: int) -> None:
        """Grab a release."""
        await self._request("POST", "release", json={"guid": guid, "indexerId": indexer_id})

    # ==================== Credits ====================

    async def get_credits(self, movie_id: int) -> list[dict]:
        """Get credits for a movie."""
        return await self._request("GET", "credit", params={"movieId": movie_id})

    # ==================== Extra Files ====================

    async def get_extra_files(self, movie_id: int) -> list[dict]:
        """Get extra files for a movie."""
        return await self._request("GET", "extrafile", params={"movieId": movie_id})
