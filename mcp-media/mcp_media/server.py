"""MCP Media - Streamable HTTP transport for Sonarr, Radarr, Plex, and Trailarr."""

import json
from typing import Any, Optional
from fastmcp import FastMCP

from .config import settings
from .clients import SonarrClient, RadarrClient, PlexClient, TrailarrClient

# Initialize FastMCP server
mcp = FastMCP("MCP Media")

# Initialize clients
sonarr = SonarrClient()
radarr = RadarrClient()
plex = PlexClient()
trailarr = TrailarrClient()


# ==================== Sonarr Tools ====================


@mcp.tool()
async def sonarr_get_series(include_season_images: bool = False) -> str:
    """Get all TV series from Sonarr."""
    result = await sonarr.get_series(include_season_images)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_series_by_id(series_id: int, include_season_images: bool = False) -> str:
    """Get a specific TV series from Sonarr by ID."""
    result = await sonarr.get_series_by_id(series_id, include_season_images)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_lookup_series(term: str) -> str:
    """Search for TV series to add to Sonarr."""
    result = await sonarr.lookup_series(term)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_add_series(series_data: str) -> str:
    """Add a new TV series to Sonarr. series_data should be JSON string."""
    data = json.loads(series_data)
    result = await sonarr.add_series(data)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_delete_series(series_id: int, delete_files: bool = False, add_import_exclusion: bool = False) -> str:
    """Delete a TV series from Sonarr."""
    await sonarr.delete_series(series_id, delete_files, add_import_exclusion)
    return json.dumps({"status": "deleted", "series_id": series_id})


@mcp.tool()
async def sonarr_get_episodes(series_id: Optional[int] = None, season_number: Optional[int] = None) -> str:
    """Get episodes from Sonarr, optionally filtered by series and season."""
    result = await sonarr.get_episodes(series_id, season_number)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_episode_by_id(episode_id: int) -> str:
    """Get a specific episode from Sonarr by ID."""
    result = await sonarr.get_episode_by_id(episode_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_set_episode_monitored(episode_ids: str, monitored: bool) -> str:
    """Set monitoring status for episodes. episode_ids should be JSON array."""
    ids = json.loads(episode_ids)
    result = await sonarr.set_episode_monitored(ids, monitored)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_calendar(start: Optional[str] = None, end: Optional[str] = None, unmonitored: bool = False) -> str:
    """Get upcoming episodes from Sonarr calendar. Dates in ISO format."""
    result = await sonarr.get_calendar(start, end, unmonitored)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_history(page: int = 1, page_size: int = 20) -> str:
    """Get download history from Sonarr."""
    result = await sonarr.get_history(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_queue(page: int = 1, page_size: int = 20) -> str:
    """Get download queue from Sonarr."""
    result = await sonarr.get_queue(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_delete_queue_item(queue_id: int, remove_from_client: bool = True, blocklist: bool = False) -> str:
    """Remove an item from the Sonarr download queue."""
    await sonarr.delete_queue_item(queue_id, remove_from_client, blocklist)
    return json.dumps({"status": "deleted", "queue_id": queue_id})


@mcp.tool()
async def sonarr_get_wanted_missing(page: int = 1, page_size: int = 20) -> str:
    """Get missing episodes from Sonarr."""
    result = await sonarr.get_wanted_missing(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_wanted_cutoff(page: int = 1, page_size: int = 20) -> str:
    """Get episodes below quality cutoff from Sonarr."""
    result = await sonarr.get_wanted_cutoff(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_quality_profiles() -> str:
    """Get all quality profiles from Sonarr."""
    result = await sonarr.get_quality_profiles()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_root_folders() -> str:
    """Get all root folders from Sonarr."""
    result = await sonarr.get_root_folders()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_tags() -> str:
    """Get all tags from Sonarr."""
    result = await sonarr.get_tags()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_refresh_series(series_id: Optional[int] = None) -> str:
    """Refresh series metadata in Sonarr. If no series_id, refreshes all."""
    result = await sonarr.refresh_series(series_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_rescan_series(series_id: Optional[int] = None) -> str:
    """Rescan series files in Sonarr. If no series_id, rescans all."""
    result = await sonarr.rescan_series(series_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_episode_search(episode_ids: str) -> str:
    """Search for specific episodes. episode_ids should be JSON array."""
    ids = json.loads(episode_ids)
    result = await sonarr.episode_search(ids)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_season_search(series_id: int, season_number: int) -> str:
    """Search for a complete season in Sonarr."""
    result = await sonarr.season_search(series_id, season_number)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_series_search(series_id: int) -> str:
    """Search for all episodes of a series in Sonarr."""
    result = await sonarr.series_search(series_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_system_status() -> str:
    """Get Sonarr system status."""
    result = await sonarr.get_system_status()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_health() -> str:
    """Get Sonarr health check results."""
    result = await sonarr.get_health()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_disk_space() -> str:
    """Get disk space information from Sonarr."""
    result = await sonarr.get_disk_space()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_indexers() -> str:
    """Get all indexers from Sonarr."""
    result = await sonarr.get_indexers()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_download_clients() -> str:
    """Get all download clients from Sonarr."""
    result = await sonarr.get_download_clients()
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_get_blocklist(page: int = 1, page_size: int = 20) -> str:
    """Get blocklisted downloads from Sonarr."""
    result = await sonarr.get_blocklist(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def sonarr_parse_title(title: str) -> str:
    """Parse a title string using Sonarr's parser."""
    result = await sonarr.parse(title)
    return json.dumps(result, indent=2)


# ==================== Radarr Tools ====================


@mcp.tool()
async def radarr_get_movies(tmdb_id: Optional[int] = None) -> str:
    """Get all movies from Radarr, optionally filtered by TMDB ID."""
    result = await radarr.get_movies(tmdb_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_movie_by_id(movie_id: int) -> str:
    """Get a specific movie from Radarr by ID."""
    result = await radarr.get_movie_by_id(movie_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_lookup_movie(term: str) -> str:
    """Search for movies to add to Radarr."""
    result = await radarr.lookup_movie(term)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_add_movie(movie_data: str) -> str:
    """Add a new movie to Radarr. movie_data should be JSON string."""
    data = json.loads(movie_data)
    result = await radarr.add_movie(data)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_delete_movie(movie_id: int, delete_files: bool = False, add_import_exclusion: bool = False) -> str:
    """Delete a movie from Radarr."""
    await radarr.delete_movie(movie_id, delete_files, add_import_exclusion)
    return json.dumps({"status": "deleted", "movie_id": movie_id})


@mcp.tool()
async def radarr_get_calendar(start: Optional[str] = None, end: Optional[str] = None, unmonitored: bool = False) -> str:
    """Get upcoming movies from Radarr calendar. Dates in ISO format."""
    result = await radarr.get_calendar(start, end, unmonitored)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_collections(tmdb_id: Optional[int] = None) -> str:
    """Get movie collections from Radarr."""
    result = await radarr.get_collections(tmdb_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_history(page: int = 1, page_size: int = 20) -> str:
    """Get download history from Radarr."""
    result = await radarr.get_history(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_queue(page: int = 1, page_size: int = 20) -> str:
    """Get download queue from Radarr."""
    result = await radarr.get_queue(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_delete_queue_item(queue_id: int, remove_from_client: bool = True, blocklist: bool = False) -> str:
    """Remove an item from the Radarr download queue."""
    await radarr.delete_queue_item(queue_id, remove_from_client, blocklist)
    return json.dumps({"status": "deleted", "queue_id": queue_id})


@mcp.tool()
async def radarr_get_wanted_missing(page: int = 1, page_size: int = 20) -> str:
    """Get missing movies from Radarr."""
    result = await radarr.get_wanted_missing(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_wanted_cutoff(page: int = 1, page_size: int = 20) -> str:
    """Get movies below quality cutoff from Radarr."""
    result = await radarr.get_wanted_cutoff(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_quality_profiles() -> str:
    """Get all quality profiles from Radarr."""
    result = await radarr.get_quality_profiles()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_root_folders() -> str:
    """Get all root folders from Radarr."""
    result = await radarr.get_root_folders()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_tags() -> str:
    """Get all tags from Radarr."""
    result = await radarr.get_tags()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_refresh_movie(movie_id: Optional[int] = None) -> str:
    """Refresh movie metadata in Radarr. If no movie_id, refreshes all."""
    result = await radarr.refresh_movie(movie_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_rescan_movie(movie_id: Optional[int] = None) -> str:
    """Rescan movie files in Radarr. If no movie_id, rescans all."""
    result = await radarr.rescan_movie(movie_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_movie_search(movie_ids: str) -> str:
    """Search for specific movies. movie_ids should be JSON array."""
    ids = json.loads(movie_ids)
    result = await radarr.movie_search(ids)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_missing_movie_search() -> str:
    """Search for all missing movies in Radarr."""
    result = await radarr.missing_movie_search()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_system_status() -> str:
    """Get Radarr system status."""
    result = await radarr.get_system_status()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_health() -> str:
    """Get Radarr health check results."""
    result = await radarr.get_health()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_disk_space() -> str:
    """Get disk space information from Radarr."""
    result = await radarr.get_disk_space()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_indexers() -> str:
    """Get all indexers from Radarr."""
    result = await radarr.get_indexers()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_download_clients() -> str:
    """Get all download clients from Radarr."""
    result = await radarr.get_download_clients()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_blocklist(page: int = 1, page_size: int = 20) -> str:
    """Get blocklisted downloads from Radarr."""
    result = await radarr.get_blocklist(page, page_size)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_exclusions() -> str:
    """Get import list exclusions from Radarr."""
    result = await radarr.get_exclusions()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_import_lists() -> str:
    """Get all import lists from Radarr."""
    result = await radarr.get_import_lists()
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_parse_title(title: str) -> str:
    """Parse a title string using Radarr's parser."""
    result = await radarr.parse(title)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_releases(movie_id: int) -> str:
    """Get available releases for a movie from Radarr."""
    result = await radarr.get_releases(movie_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def radarr_get_credits(movie_id: int) -> str:
    """Get credits (cast/crew) for a movie from Radarr."""
    result = await radarr.get_credits(movie_id)
    return json.dumps(result, indent=2)


# ==================== Plex Tools ====================


@mcp.tool()
async def plex_get_server_info() -> str:
    """Get Plex server information."""
    result = await plex.get_server_info()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_libraries() -> str:
    """Get all Plex libraries."""
    result = await plex.get_libraries()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_library(section_id: int) -> str:
    """Get a specific Plex library by section ID."""
    result = await plex.get_library(section_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_library_all(section_id: int, type_filter: Optional[int] = None) -> str:
    """Get all items in a Plex library. type_filter: 1=movie, 2=show, 8=artist, 9=album, 10=track."""
    result = await plex.get_library_all(section_id, type_filter)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_library_recently_added(section_id: int) -> str:
    """Get recently added items in a Plex library."""
    result = await plex.get_library_recently_added(section_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_library_on_deck(section_id: int) -> str:
    """Get on deck items in a Plex library."""
    result = await plex.get_library_on_deck(section_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_scan_library(section_id: int) -> str:
    """Scan a Plex library for changes."""
    await plex.scan_library(section_id)
    return json.dumps({"status": "scan started", "section_id": section_id})


@mcp.tool()
async def plex_scan_all_libraries() -> str:
    """Scan all Plex libraries for changes."""
    await plex.scan_all_libraries()
    return json.dumps({"status": "scan started for all libraries"})


@mcp.tool()
async def plex_refresh_library_metadata(section_id: int, force: bool = False) -> str:
    """Refresh metadata for all items in a Plex library."""
    await plex.refresh_library_metadata(section_id, force)
    return json.dumps({"status": "metadata refresh started", "section_id": section_id})


@mcp.tool()
async def plex_empty_trash(section_id: int) -> str:
    """Empty trash for a Plex library."""
    await plex.empty_trash(section_id)
    return json.dumps({"status": "trash emptied", "section_id": section_id})


@mcp.tool()
async def plex_optimize_database() -> str:
    """Optimize the Plex database."""
    await plex.optimize_database()
    return json.dumps({"status": "database optimization started"})


@mcp.tool()
async def plex_clean_bundles() -> str:
    """Clean orphaned bundles in Plex."""
    await plex.clean_bundles()
    return json.dumps({"status": "bundle cleaning started"})


@mcp.tool()
async def plex_get_metadata(rating_key: int) -> str:
    """Get metadata for a Plex item by rating key."""
    result = await plex.get_metadata(rating_key)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_metadata_children(rating_key: int) -> str:
    """Get children of a Plex item (seasons, episodes, tracks)."""
    result = await plex.get_metadata_children(rating_key)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_refresh_metadata(rating_key: int, force: bool = False) -> str:
    """Refresh metadata for a specific Plex item."""
    await plex.refresh_metadata(rating_key, force)
    return json.dumps({"status": "metadata refresh started", "rating_key": rating_key})


@mcp.tool()
async def plex_mark_watched(rating_key: int) -> str:
    """Mark a Plex item as watched."""
    await plex.mark_watched(rating_key)
    return json.dumps({"status": "marked watched", "rating_key": rating_key})


@mcp.tool()
async def plex_mark_unwatched(rating_key: int) -> str:
    """Mark a Plex item as unwatched."""
    await plex.mark_unwatched(rating_key)
    return json.dumps({"status": "marked unwatched", "rating_key": rating_key})


@mcp.tool()
async def plex_get_sessions() -> str:
    """Get active Plex playback sessions."""
    result = await plex.get_sessions()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_session_history() -> str:
    """Get Plex session history."""
    result = await plex.get_session_history()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_transcode_sessions() -> str:
    """Get active Plex transcode sessions."""
    result = await plex.get_transcode_sessions()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_stop_transcode_session(session_key: str) -> str:
    """Stop a Plex transcode session."""
    await plex.stop_transcode_session(session_key)
    return json.dumps({"status": "transcode stopped", "session_key": session_key})


@mcp.tool()
async def plex_terminate_session(session_id: str, reason: str = "") -> str:
    """Terminate a Plex playback session."""
    await plex.terminate_session(session_id, reason)
    return json.dumps({"status": "session terminated", "session_id": session_id})


@mcp.tool()
async def plex_search(query: str, limit: int = 25) -> str:
    """Search across all Plex libraries."""
    result = await plex.search(query, limit)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_search_library(section_id: int, query: str, type_filter: Optional[int] = None) -> str:
    """Search within a specific Plex library."""
    result = await plex.search_library(section_id, query, type_filter)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_playlists() -> str:
    """Get all Plex playlists."""
    result = await plex.get_playlists()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_playlist_items(playlist_id: int) -> str:
    """Get items in a Plex playlist."""
    result = await plex.get_playlist_items(playlist_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_create_playlist(title: str, playlist_type: str, smart: bool = False) -> str:
    """Create a new Plex playlist. playlist_type: audio, video, photo."""
    result = await plex.create_playlist(title, playlist_type, smart)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_delete_playlist(playlist_id: int) -> str:
    """Delete a Plex playlist."""
    await plex.delete_playlist(playlist_id)
    return json.dumps({"status": "deleted", "playlist_id": playlist_id})


@mcp.tool()
async def plex_get_collections(section_id: int) -> str:
    """Get collections in a Plex library."""
    result = await plex.get_collections(section_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_collection_items(rating_key: int) -> str:
    """Get items in a Plex collection."""
    result = await plex.get_collection_items(rating_key)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_recently_added() -> str:
    """Get recently added items across all Plex libraries."""
    result = await plex.get_recently_added()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_on_deck() -> str:
    """Get on deck items across all Plex libraries."""
    result = await plex.get_on_deck()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_devices() -> str:
    """Get connected Plex devices."""
    result = await plex.get_devices()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_accounts() -> str:
    """Get Plex server accounts."""
    result = await plex.get_accounts()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_hubs(section_id: Optional[int] = None) -> str:
    """Get Plex content hubs, optionally for a specific library."""
    result = await plex.get_hubs(section_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_butler_tasks() -> str:
    """Get scheduled Plex butler tasks."""
    result = await plex.get_butler_tasks()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_run_butler_task(task_name: str) -> str:
    """Run a Plex butler task. Common tasks: BackupDatabase, CleanOldBundles, CleanOldCacheFiles, etc."""
    await plex.run_butler_task(task_name)
    return json.dumps({"status": "task started", "task_name": task_name})


@mcp.tool()
async def plex_check_for_updates() -> str:
    """Check for Plex server updates."""
    result = await plex.check_for_updates()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_get_statistics_bandwidth() -> str:
    """Get Plex bandwidth statistics."""
    result = await plex.get_statistics_bandwidth()
    return json.dumps(result, indent=2)


@mcp.tool()
async def plex_ping() -> str:
    """Ping the Plex server to check connectivity."""
    result = await plex.ping()
    return json.dumps({"connected": result})


# ==================== Trailarr Tools ====================


@mcp.tool()
async def trailarr_get_status() -> str:
    """Get Trailarr server status."""
    result = await trailarr.get_status()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_all_media() -> str:
    """Get all media items from Trailarr."""
    result = await trailarr.get_all_media()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_media(media_id: int) -> str:
    """Get a specific media item from Trailarr by ID."""
    result = await trailarr.get_media(media_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_search_media(query: str) -> str:
    """Search media in Trailarr by query term."""
    result = await trailarr.search_media(query)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_download_trailer(media_id: int) -> str:
    """Download trailer for a media item in Trailarr."""
    result = await trailarr.download_trailer(media_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_search_trailer(media_id: int) -> str:
    """Search for a trailer for a media item in Trailarr."""
    result = await trailarr.search_trailer(media_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_delete_trailer(media_id: int) -> str:
    """Delete trailer file for a media item in Trailarr."""
    await trailarr.delete_trailer(media_id)
    return json.dumps({"status": "deleted", "media_id": media_id})


@mcp.tool()
async def trailarr_set_media_monitored(media_id: int, monitored: bool) -> str:
    """Enable or disable monitoring for a media item in Trailarr."""
    result = await trailarr.set_media_monitored(media_id, monitored)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_update_trailer_id(media_id: int, youtube_id: str) -> str:
    """Update YouTube trailer ID for a media item in Trailarr."""
    result = await trailarr.update_trailer_id(media_id, youtube_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_rescan_media_files(media_id: int) -> str:
    """Rescan files for a media item in Trailarr."""
    result = await trailarr.rescan_media_files(media_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_media_downloads(media_id: int) -> str:
    """Get downloads for a specific media item in Trailarr."""
    result = await trailarr.get_media_downloads(media_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_recent_downloads() -> str:
    """Get recently downloaded trailers from Trailarr."""
    result = await trailarr.get_recent_downloads()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_connections() -> str:
    """Get all connections (Radarr/Sonarr) from Trailarr."""
    result = await trailarr.get_connections()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_connection(connection_id: int) -> str:
    """Get a specific connection from Trailarr."""
    result = await trailarr.get_connection(connection_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_refresh_connection(connection_id: int) -> str:
    """Refresh data from a Trailarr connection."""
    result = await trailarr.refresh_connection(connection_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_scheduled_tasks() -> str:
    """Get scheduled tasks from Trailarr."""
    result = await trailarr.get_scheduled_tasks()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_task_queue() -> str:
    """Get current task queue status from Trailarr."""
    result = await trailarr.get_task_queue()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_run_task(task_id: str) -> str:
    """Execute a Trailarr task immediately."""
    result = await trailarr.run_task(task_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_settings() -> str:
    """Get Trailarr application settings."""
    result = await trailarr.get_settings()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_stats() -> str:
    """Get Trailarr server statistics."""
    result = await trailarr.get_stats()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_trailer_profiles() -> str:
    """Get all trailer profiles from Trailarr."""
    result = await trailarr.get_trailer_profiles()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_trailer_profile(profile_id: int) -> str:
    """Get a specific trailer profile from Trailarr."""
    result = await trailarr.get_trailer_profile(profile_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_custom_filters() -> str:
    """Get all custom filters from Trailarr."""
    result = await trailarr.get_custom_filters()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_movie_filters() -> str:
    """Get movie filters from Trailarr."""
    result = await trailarr.get_movie_filters()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_series_filters() -> str:
    """Get series filters from Trailarr."""
    result = await trailarr.get_series_filters()
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_get_logs(level: Optional[str] = None, limit: int = 100) -> str:
    """Get logs from Trailarr with optional filtering. Levels: DEBUG, INFO, WARNING, ERROR."""
    result = await trailarr.get_logs(level, limit)
    return json.dumps(result, indent=2)


@mcp.tool()
async def trailarr_ping() -> str:
    """Ping Trailarr to check connectivity."""
    result = await trailarr.ping()
    return json.dumps({"connected": result})


def main():
    """Run the MCP server with Streamable HTTP transport."""
    mcp.run(
        transport="streamable-http",
        host=settings.server.host,
        port=settings.server.port,
    )


if __name__ == "__main__":
    main()
