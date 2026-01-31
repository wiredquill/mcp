"""Plex API client with full API support."""

import httpx
from typing import Any, Optional
from ..config import settings


class PlexClient:
    """Client for Plex Media Server API."""

    def __init__(self):
        self.base_url = settings.plex.base_url
        self.token = settings.plex.token

    def _headers(self) -> dict:
        return {
            "X-Plex-Token": self.token,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
    ) -> Any:
        """Make an API request to Plex."""
        url = f"{self.base_url}/{endpoint}"
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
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

    # ==================== Server ====================

    async def get_server_identity(self) -> dict:
        """Get server identity information."""
        return await self._request("GET", "identity")

    async def get_server_capabilities(self) -> dict:
        """Get server capabilities."""
        return await self._request("GET", "")

    async def get_server_preferences(self) -> dict:
        """Get server preferences."""
        return await self._request("GET", ":/prefs")

    async def update_server_preferences(self, preferences: dict) -> None:
        """Update server preferences."""
        params = {k: v for k, v in preferences.items()}
        await self._request("PUT", ":/prefs", params=params)

    async def get_server_activities(self) -> dict:
        """Get current server activities."""
        return await self._request("GET", "activities")

    async def cancel_activity(self, activity_uuid: str) -> None:
        """Cancel a server activity."""
        await self._request("DELETE", f"activities/{activity_uuid}")

    # ==================== Libraries ====================

    async def get_libraries(self) -> dict:
        """Get all libraries."""
        return await self._request("GET", "library/sections")

    async def get_library(self, section_id: int) -> dict:
        """Get a specific library."""
        return await self._request("GET", f"library/sections/{section_id}")

    async def get_library_all(self, section_id: int, type_filter: Optional[int] = None) -> dict:
        """Get all items in a library."""
        params = {}
        if type_filter is not None:
            params["type"] = type_filter
        return await self._request("GET", f"library/sections/{section_id}/all", params=params)

    async def get_library_recently_added(self, section_id: int) -> dict:
        """Get recently added items in a library."""
        return await self._request("GET", f"library/sections/{section_id}/recentlyAdded")

    async def get_library_on_deck(self, section_id: int) -> dict:
        """Get on deck items in a library."""
        return await self._request("GET", f"library/sections/{section_id}/onDeck")

    async def get_library_unwatched(self, section_id: int) -> dict:
        """Get unwatched items in a library."""
        return await self._request("GET", f"library/sections/{section_id}/unwatched")

    async def get_library_newest(self, section_id: int) -> dict:
        """Get newest items in a library."""
        return await self._request("GET", f"library/sections/{section_id}/newest")

    async def get_library_collections(self, section_id: int) -> dict:
        """Get collections in a library."""
        return await self._request("GET", f"library/sections/{section_id}/collections")

    async def get_library_playlists(self, section_id: int) -> dict:
        """Get playlists in a library."""
        return await self._request("GET", f"library/sections/{section_id}/playlists")

    async def scan_library(self, section_id: int) -> None:
        """Scan a library for changes."""
        await self._request("GET", f"library/sections/{section_id}/refresh")

    async def scan_all_libraries(self) -> None:
        """Scan all libraries for changes."""
        libraries = await self.get_libraries()
        if "MediaContainer" in libraries and "Directory" in libraries["MediaContainer"]:
            for lib in libraries["MediaContainer"]["Directory"]:
                await self.scan_library(int(lib["key"]))

    async def refresh_library_metadata(self, section_id: int, force: bool = False) -> None:
        """Refresh metadata for a library."""
        params = {}
        if force:
            params["force"] = 1
        await self._request("PUT", f"library/sections/{section_id}/refresh", params=params)

    async def empty_trash(self, section_id: int) -> None:
        """Empty trash for a library."""
        await self._request("PUT", f"library/sections/{section_id}/emptyTrash")

    async def clean_bundles(self) -> None:
        """Clean orphaned bundles."""
        await self._request("PUT", "library/clean/bundles")

    async def optimize_database(self) -> None:
        """Optimize the database."""
        await self._request("PUT", "library/optimize")

    # ==================== Media / Metadata ====================

    async def get_metadata(self, rating_key: int) -> dict:
        """Get metadata for an item."""
        return await self._request("GET", f"library/metadata/{rating_key}")

    async def get_metadata_children(self, rating_key: int) -> dict:
        """Get children of a metadata item (seasons, episodes, tracks)."""
        return await self._request("GET", f"library/metadata/{rating_key}/children")

    async def get_metadata_related(self, rating_key: int) -> dict:
        """Get related items for a metadata item."""
        return await self._request("GET", f"library/metadata/{rating_key}/related")

    async def get_metadata_similar(self, rating_key: int) -> dict:
        """Get similar items for a metadata item."""
        return await self._request("GET", f"library/metadata/{rating_key}/similar")

    async def refresh_metadata(self, rating_key: int, force: bool = False) -> None:
        """Refresh metadata for an item."""
        params = {}
        if force:
            params["force"] = 1
        await self._request("PUT", f"library/metadata/{rating_key}/refresh", params=params)

    async def analyze_media(self, rating_key: int) -> None:
        """Analyze media for an item."""
        await self._request("PUT", f"library/metadata/{rating_key}/analyze")

    async def delete_media(self, rating_key: int) -> None:
        """Delete a media item."""
        await self._request("DELETE", f"library/metadata/{rating_key}")

    async def update_metadata(self, rating_key: int, **fields) -> None:
        """Update metadata fields for an item."""
        params = {k: v for k, v in fields.items()}
        await self._request("PUT", f"library/metadata/{rating_key}", params=params)

    # ==================== Watch Status ====================

    async def mark_watched(self, rating_key: int) -> None:
        """Mark an item as watched."""
        await self._request("GET", f":/scrobble", params={"key": rating_key, "identifier": "com.plexapp.plugins.library"})

    async def mark_unwatched(self, rating_key: int) -> None:
        """Mark an item as unwatched."""
        await self._request("GET", f":/unscrobble", params={"key": rating_key, "identifier": "com.plexapp.plugins.library"})

    async def update_play_progress(self, rating_key: int, time_ms: int, state: str = "playing") -> None:
        """Update play progress for an item."""
        params = {
            "key": rating_key,
            "time": time_ms,
            "state": state,
            "identifier": "com.plexapp.plugins.library",
        }
        await self._request("GET", ":/timeline", params=params)

    # ==================== Sessions ====================

    async def get_sessions(self) -> dict:
        """Get active playback sessions."""
        return await self._request("GET", "status/sessions")

    async def get_session_history(self) -> dict:
        """Get session history."""
        return await self._request("GET", "status/sessions/history/all")

    async def get_transcode_sessions(self) -> dict:
        """Get active transcode sessions."""
        return await self._request("GET", "transcode/sessions")

    async def stop_transcode_session(self, session_key: str) -> None:
        """Stop a transcode session."""
        await self._request("DELETE", f"transcode/sessions/{session_key}")

    async def terminate_session(self, session_id: str, reason: str = "") -> None:
        """Terminate a playback session."""
        params = {"sessionId": session_id, "reason": reason}
        await self._request("GET", "status/sessions/terminate", params=params)

    # ==================== Search ====================

    async def search(self, query: str, limit: int = 25) -> dict:
        """Search across all libraries."""
        params = {"query": query, "limit": limit}
        return await self._request("GET", "hubs/search", params=params)

    async def search_library(self, section_id: int, query: str, type_filter: Optional[int] = None) -> dict:
        """Search within a specific library."""
        params = {"query": query}
        if type_filter is not None:
            params["type"] = type_filter
        return await self._request("GET", f"library/sections/{section_id}/search", params=params)

    async def get_search_results(self, query: str) -> dict:
        """Get detailed search results."""
        return await self._request("GET", "search", params={"query": query})

    # ==================== Playlists ====================

    async def get_playlists(self) -> dict:
        """Get all playlists."""
        return await self._request("GET", "playlists")

    async def get_playlist(self, playlist_id: int) -> dict:
        """Get a specific playlist."""
        return await self._request("GET", f"playlists/{playlist_id}")

    async def get_playlist_items(self, playlist_id: int) -> dict:
        """Get items in a playlist."""
        return await self._request("GET", f"playlists/{playlist_id}/items")

    async def create_playlist(
        self, title: str, playlist_type: str, smart: bool = False, uri: Optional[str] = None
    ) -> dict:
        """Create a new playlist."""
        params = {
            "type": playlist_type,
            "title": title,
            "smart": int(smart),
        }
        if uri:
            params["uri"] = uri
        return await self._request("POST", "playlists", params=params)

    async def update_playlist(self, playlist_id: int, **fields) -> None:
        """Update a playlist."""
        await self._request("PUT", f"playlists/{playlist_id}", params=fields)

    async def delete_playlist(self, playlist_id: int) -> None:
        """Delete a playlist."""
        await self._request("DELETE", f"playlists/{playlist_id}")

    async def add_to_playlist(self, playlist_id: int, uri: str) -> None:
        """Add items to a playlist."""
        await self._request("PUT", f"playlists/{playlist_id}/items", params={"uri": uri})

    async def remove_from_playlist(self, playlist_id: int, item_id: int) -> None:
        """Remove an item from a playlist."""
        await self._request("DELETE", f"playlists/{playlist_id}/items/{item_id}")

    async def move_playlist_item(self, playlist_id: int, item_id: int, after_id: int) -> None:
        """Move an item within a playlist."""
        params = {"playlistItemID": item_id, "after": after_id}
        await self._request("PUT", f"playlists/{playlist_id}/items/{item_id}/move", params=params)

    # ==================== Collections ====================

    async def get_collections(self, section_id: int) -> dict:
        """Get collections in a library."""
        return await self._request("GET", f"library/sections/{section_id}/collections")

    async def get_collection(self, rating_key: int) -> dict:
        """Get a specific collection."""
        return await self._request("GET", f"library/collections/{rating_key}")

    async def get_collection_items(self, rating_key: int) -> dict:
        """Get items in a collection."""
        return await self._request("GET", f"library/collections/{rating_key}/children")

    async def create_collection(self, section_id: int, title: str, items: list[int]) -> dict:
        """Create a new collection."""
        machine_id = (await self.get_server_identity()).get("MediaContainer", {}).get("machineIdentifier", "")
        uri = f"server://{machine_id}/com.plexapp.plugins.library/library/metadata/" + ",".join(str(i) for i in items)
        params = {
            "type": 18,
            "title": title,
            "smart": 0,
            "sectionId": section_id,
            "uri": uri,
        }
        return await self._request("POST", "library/collections", params=params)

    async def add_to_collection(self, collection_key: int, items: list[int]) -> None:
        """Add items to a collection."""
        machine_id = (await self.get_server_identity()).get("MediaContainer", {}).get("machineIdentifier", "")
        uri = f"server://{machine_id}/com.plexapp.plugins.library/library/metadata/" + ",".join(str(i) for i in items)
        await self._request("PUT", f"library/collections/{collection_key}/items", params={"uri": uri})

    async def remove_from_collection(self, collection_key: int, item_key: int) -> None:
        """Remove an item from a collection."""
        await self._request("DELETE", f"library/collections/{collection_key}/items/{item_key}")

    async def delete_collection(self, rating_key: int) -> None:
        """Delete a collection."""
        await self._request("DELETE", f"library/collections/{rating_key}")

    # ==================== Recently Added / On Deck ====================

    async def get_recently_added(self) -> dict:
        """Get recently added items across all libraries."""
        return await self._request("GET", "library/recentlyAdded")

    async def get_on_deck(self) -> dict:
        """Get on deck items across all libraries."""
        return await self._request("GET", "library/onDeck")

    async def get_continue_watching(self) -> dict:
        """Get continue watching items."""
        return await self._request("GET", "hubs/continueWatching")

    # ==================== Devices and Accounts ====================

    async def get_devices(self) -> dict:
        """Get connected devices."""
        return await self._request("GET", "devices")

    async def get_accounts(self) -> dict:
        """Get server accounts."""
        return await self._request("GET", "accounts")

    async def get_my_plex_account(self) -> dict:
        """Get MyPlex account information."""
        return await self._request("GET", "myplex/account")

    # ==================== Hubs ====================

    async def get_hubs(self, section_id: Optional[int] = None) -> dict:
        """Get content hubs."""
        if section_id:
            return await self._request("GET", f"hubs/sections/{section_id}")
        return await self._request("GET", "hubs")

    # ==================== Server Management ====================

    async def get_butler_tasks(self) -> dict:
        """Get scheduled butler tasks."""
        return await self._request("GET", "butler")

    async def run_butler_task(self, task_name: str) -> None:
        """Run a butler task."""
        await self._request("POST", f"butler/{task_name}")

    async def stop_butler_task(self, task_name: str) -> None:
        """Stop a butler task."""
        await self._request("DELETE", f"butler/{task_name}")

    async def check_for_updates(self) -> dict:
        """Check for Plex updates."""
        return await self._request("GET", "updater/status")

    async def apply_updates(self) -> None:
        """Apply available updates."""
        await self._request("PUT", "updater/apply")

    # ==================== Logs ====================

    async def get_logs(self) -> dict:
        """Get server logs."""
        return await self._request("GET", "logs")

    async def enable_paper_trail(self) -> None:
        """Enable paper trail logging."""
        await self._request("GET", "log/networked/enablePaperTrail")

    # ==================== Statistics ====================

    async def get_statistics_bandwidth(self) -> dict:
        """Get bandwidth statistics."""
        return await self._request("GET", "statistics/bandwidth")

    async def get_statistics_resources(self) -> dict:
        """Get resource statistics."""
        return await self._request("GET", "statistics/resources")

    async def get_statistics_media(self) -> dict:
        """Get media statistics."""
        return await self._request("GET", "statistics/media")

    # ==================== Transient Token ====================

    async def get_transient_token(self, type_val: str = "delegation", scope: str = "all") -> dict:
        """Get a transient token for temporary access."""
        params = {"type": type_val, "scope": scope}
        return await self._request("GET", "security/token", params=params)

    # ==================== Photo Transcoder ====================

    async def get_photo(
        self,
        url: str,
        width: int = 500,
        height: int = 500,
        min_size: int = 1,
        upscale: int = 1,
    ) -> bytes:
        """Get a transcoded photo."""
        params = {
            "width": width,
            "height": height,
            "minSize": min_size,
            "upscale": upscale,
            "url": url,
        }
        full_url = f"{self.base_url}/photo/:/transcode"
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
            response = await client.get(full_url, headers=self._headers(), params=params)
            response.raise_for_status()
            return response.content

    # ==================== Media Providers ====================

    async def get_media_providers(self) -> dict:
        """Get available media providers."""
        return await self._request("GET", "media/providers")

    # ==================== Troubleshooting ====================

    async def get_server_info(self) -> dict:
        """Get comprehensive server information."""
        return await self._request("GET", "")

    async def ping(self) -> bool:
        """Ping the server to check connectivity."""
        try:
            await self._request("GET", "identity")
            return True
        except Exception:
            return False
