"""MCP Apple TV - Streamable HTTP transport for Apple TV metadata."""

import json
from typing import Optional
from fastmcp import FastMCP

from .config import settings
from .clients import AppleTVClient

# Initialize FastMCP server
mcp = FastMCP("MCP Apple TV")

# Initialize client
client = AppleTVClient()


@mcp.tool()
async def appletv_ping() -> str:
    """Check connectivity to the configured Apple TV."""
    result = await client.ping()
    return json.dumps({"connected": result})


@mcp.tool()
async def appletv_scan() -> str:
    """Scan the network for all Apple TV devices.

    Returns a list of discovered devices with their names, identifiers,
    addresses, and supported protocols.
    """
    devices = await client.scan_devices()
    return json.dumps(devices, indent=2)


@mcp.tool()
async def appletv_get_playing() -> str:
    """Get currently playing media information from Apple TV.

    Returns metadata including:
    - title: Movie or song name
    - series_name: TV series title (if applicable)
    - season_number: Season number (if applicable)
    - episode_number: Episode number (if applicable)
    - media_type: Type of media (video, music, etc.)
    - device_state: Current state (playing, paused, idle)
    - artist: Artist name (for music)
    - album: Album name (for music)
    - genre: Content genre
    - total_time: Duration in seconds
    - position: Current playback position in seconds
    - app: Current app name and identifier
    - content_identifier: App-specific content ID
    """
    playing = await client.get_playing()
    if playing:
        return json.dumps(playing, indent=2)
    return json.dumps({"error": "Could not connect to Apple TV or get playing info"})


@mcp.tool()
async def appletv_get_device_info() -> str:
    """Get Apple TV device information.

    Returns device details including name, identifier, address,
    model, operating system, and version.
    """
    info = await client.get_device_info()
    if info:
        return json.dumps(info, indent=2)
    return json.dumps({"error": "Could not connect to Apple TV"})


@mcp.tool()
async def appletv_get_apps() -> str:
    """Get list of installed apps on Apple TV.

    Returns a list of apps with their names and bundle identifiers.
    """
    apps = await client.get_app_list()
    if apps:
        return json.dumps(apps, indent=2)
    return json.dumps({"error": "Could not get app list"})


@mcp.tool()
async def appletv_is_watching_movie() -> str:
    """Check if a movie is currently being watched.

    Returns information about the movie if video content is playing
    and it appears to be a movie (not a TV show).
    Useful for logging watched movies.
    """
    playing = await client.get_playing()
    if not playing or "error" in playing:
        return json.dumps({"watching_movie": False, "reason": "Could not get playing info"})

    # Check if it's video content
    media_type = playing.get("media_type", "")
    device_state = playing.get("device_state", "")

    if "video" not in media_type.lower():
        return json.dumps({"watching_movie": False, "reason": "Not video content"})

    if "playing" not in device_state.lower():
        return json.dumps({"watching_movie": False, "reason": "Content is paused or idle"})

    # If it has series_name, it's likely a TV show
    if playing.get("series_name"):
        return json.dumps({"watching_movie": False, "reason": "This is a TV show", "series_name": playing.get("series_name")})

    return json.dumps({
        "watching_movie": True,
        "title": playing.get("title"),
        "genre": playing.get("genre"),
        "total_time_seconds": playing.get("total_time"),
        "position_seconds": playing.get("position"),
        "app": playing.get("app"),
        "content_identifier": playing.get("content_identifier"),
    }, indent=2)


@mcp.tool()
async def appletv_is_watching_tv_show() -> str:
    """Check if a TV show episode is currently being watched.

    Returns information about the TV show including series name,
    season number, and episode number if available.
    Useful for logging watched TV shows.
    """
    playing = await client.get_playing()
    if not playing or "error" in playing:
        return json.dumps({"watching_tv_show": False, "reason": "Could not get playing info"})

    # Check if it's video content
    media_type = playing.get("media_type", "")
    device_state = playing.get("device_state", "")

    if "video" not in media_type.lower():
        return json.dumps({"watching_tv_show": False, "reason": "Not video content"})

    if "playing" not in device_state.lower():
        return json.dumps({"watching_tv_show": False, "reason": "Content is paused or idle"})

    # Check for TV show metadata
    series_name = playing.get("series_name")
    if not series_name:
        # Could still be a TV show without proper metadata
        return json.dumps({
            "watching_tv_show": False,
            "reason": "No series metadata - might be a movie or unlabeled content",
            "title": playing.get("title"),
        })

    return json.dumps({
        "watching_tv_show": True,
        "series_name": series_name,
        "season_number": playing.get("season_number"),
        "episode_number": playing.get("episode_number"),
        "episode_title": playing.get("title"),
        "genre": playing.get("genre"),
        "total_time_seconds": playing.get("total_time"),
        "position_seconds": playing.get("position"),
        "app": playing.get("app"),
        "content_identifier": playing.get("content_identifier"),
    }, indent=2)


def main():
    """Run the MCP server with Streamable HTTP transport."""
    mcp.run(
        transport="streamable-http",
        host=settings.server.host,
        port=settings.server.port,
    )


if __name__ == "__main__":
    main()
