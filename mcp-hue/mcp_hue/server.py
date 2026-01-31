"""MCP Hue - Streamable HTTP transport for Philips Hue."""

import json
from typing import Optional
from fastmcp import FastMCP

from .config import settings
from .clients import HueClient

# Initialize FastMCP server
mcp = FastMCP("MCP Hue")

# Initialize client
client = HueClient()


# =============================================================================
# Bridge & Connectivity Tools
# =============================================================================


@mcp.tool()
async def hue_ping() -> str:
    """Check connectivity to the Philips Hue Bridge."""
    result = await client.ping()
    return json.dumps({"connected": result})


@mcp.tool()
async def hue_get_bridge() -> str:
    """Get Philips Hue Bridge information including model, software version, and bridge ID."""
    result = await client.get_bridge()
    return json.dumps(result, indent=2)


# =============================================================================
# Light Tools
# =============================================================================


@mcp.tool()
async def hue_get_lights() -> str:
    """Get all lights connected to the Hue Bridge. Returns light IDs, names, states, and capabilities."""
    result = await client.get_lights()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_get_light(light_id: str) -> str:
    """Get details for a specific light by its ID.

    Args:
        light_id: The unique ID of the light (UUID format from hue_get_lights)
    """
    result = await client.get_light(light_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_light_on(light_id: str) -> str:
    """Turn a light on.

    Args:
        light_id: The unique ID of the light
    """
    result = await client.set_light_on(light_id, True)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_light_off(light_id: str) -> str:
    """Turn a light off.

    Args:
        light_id: The unique ID of the light
    """
    result = await client.set_light_on(light_id, False)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_set_brightness(light_id: str, brightness: float) -> str:
    """Set the brightness of a light.

    Args:
        light_id: The unique ID of the light
        brightness: Brightness level from 0 to 100
    """
    if brightness < 0 or brightness > 100:
        return json.dumps({"error": "Brightness must be between 0 and 100"})
    result = await client.set_light_brightness(light_id, brightness)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_set_color_temperature(light_id: str, mirek: int) -> str:
    """Set the color temperature of a light in mirek (micro reciprocal kelvin).

    Args:
        light_id: The unique ID of the light
        mirek: Color temperature in mirek (153 = cool/6500K, 500 = warm/2000K)
    """
    if mirek < 153 or mirek > 500:
        return json.dumps({"error": "Mirek must be between 153 (cool) and 500 (warm)"})
    result = await client.set_light_color_temperature(light_id, mirek)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_set_color_xy(light_id: str, x: float, y: float) -> str:
    """Set the color of a light using CIE xy color coordinates.

    Args:
        light_id: The unique ID of the light
        x: CIE x coordinate (0.0 to 1.0)
        y: CIE y coordinate (0.0 to 1.0)
    """
    if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
        return json.dumps({"error": "x and y must be between 0.0 and 1.0"})
    result = await client.set_light_color(light_id, x, y)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_set_light_state(
    light_id: str,
    on: Optional[bool] = None,
    brightness: Optional[float] = None,
    mirek: Optional[int] = None,
    color_x: Optional[float] = None,
    color_y: Optional[float] = None,
) -> str:
    """Set multiple light properties at once for efficient control.

    Args:
        light_id: The unique ID of the light
        on: Turn light on (true) or off (false)
        brightness: Brightness level from 0 to 100
        mirek: Color temperature in mirek (153-500)
        color_x: CIE x color coordinate (0.0-1.0)
        color_y: CIE y color coordinate (0.0-1.0)
    """
    xy = None
    if color_x is not None and color_y is not None:
        xy = (color_x, color_y)
    result = await client.set_light_state(
        light_id, on=on, brightness=brightness, mirek=mirek, xy=xy
    )
    return json.dumps(result, indent=2)


# =============================================================================
# Room Tools
# =============================================================================


@mcp.tool()
async def hue_get_rooms() -> str:
    """Get all rooms defined in the Hue system. Rooms group lights together."""
    result = await client.get_rooms()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_get_room(room_id: str) -> str:
    """Get details for a specific room by its ID.

    Args:
        room_id: The unique ID of the room
    """
    result = await client.get_room(room_id)
    return json.dumps(result, indent=2)


# =============================================================================
# Zone Tools
# =============================================================================


@mcp.tool()
async def hue_get_zones() -> str:
    """Get all zones defined in the Hue system. Zones can span multiple rooms."""
    result = await client.get_zones()
    return json.dumps(result, indent=2)


# =============================================================================
# Grouped Light Tools (Control rooms/zones as a unit)
# =============================================================================


@mcp.tool()
async def hue_get_grouped_lights() -> str:
    """Get all grouped lights. Grouped lights allow controlling all lights in a room or zone together."""
    result = await client.get_grouped_lights()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_grouped_light_on(grouped_light_id: str) -> str:
    """Turn on all lights in a group (room or zone).

    Args:
        grouped_light_id: The unique ID of the grouped light
    """
    result = await client.set_grouped_light_on(grouped_light_id, True)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_grouped_light_off(grouped_light_id: str) -> str:
    """Turn off all lights in a group (room or zone).

    Args:
        grouped_light_id: The unique ID of the grouped light
    """
    result = await client.set_grouped_light_on(grouped_light_id, False)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_set_grouped_brightness(grouped_light_id: str, brightness: float) -> str:
    """Set the brightness for all lights in a group.

    Args:
        grouped_light_id: The unique ID of the grouped light
        brightness: Brightness level from 0 to 100
    """
    if brightness < 0 or brightness > 100:
        return json.dumps({"error": "Brightness must be between 0 and 100"})
    result = await client.set_grouped_light_brightness(grouped_light_id, brightness)
    return json.dumps(result, indent=2)


# =============================================================================
# Scene Tools
# =============================================================================


@mcp.tool()
async def hue_get_scenes() -> str:
    """Get all scenes defined in the Hue system. Scenes store light configurations."""
    result = await client.get_scenes()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_activate_scene(scene_id: str) -> str:
    """Activate a scene by its ID.

    Args:
        scene_id: The unique ID of the scene
    """
    result = await client.activate_scene(scene_id)
    return json.dumps(result, indent=2)


# =============================================================================
# Device Tools
# =============================================================================


@mcp.tool()
async def hue_get_devices() -> str:
    """Get all devices registered with the Hue Bridge (lights, sensors, switches, etc.)."""
    result = await client.get_devices()
    return json.dumps(result, indent=2)


# =============================================================================
# Sensor Tools
# =============================================================================


@mcp.tool()
async def hue_get_motion_sensors() -> str:
    """Get all motion sensors and their current state."""
    result = await client.get_motion_sensors()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_get_temperature_sensors() -> str:
    """Get all temperature sensors and their readings."""
    result = await client.get_temperature_sensors()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_get_light_level_sensors() -> str:
    """Get all light level (ambient light) sensors and their readings."""
    result = await client.get_light_level_sensors()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_get_buttons() -> str:
    """Get all button devices (Hue switches, dimmers, etc.)."""
    result = await client.get_buttons()
    return json.dumps(result, indent=2)


# =============================================================================
# Entertainment Tools
# =============================================================================


@mcp.tool()
async def hue_get_entertainment_configurations() -> str:
    """Get all entertainment configurations for Hue Entertainment/Sync."""
    result = await client.get_entertainment_configurations()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hue_get_entertainment() -> str:
    """Get all entertainment resources."""
    result = await client.get_entertainment()
    return json.dumps(result, indent=2)


# =============================================================================
# Server Entry Point
# =============================================================================


def main():
    """Run the MCP server with Streamable HTTP transport."""
    mcp.run(
        transport="streamable-http",
        host=settings.server.host,
        port=settings.server.port,
    )


if __name__ == "__main__":
    main()
