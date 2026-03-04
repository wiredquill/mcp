"""MCP Govee - Streamable HTTP transport for Govee torch light."""

import json
from typing import Optional

from fastmcp import FastMCP

from .config import settings
from .clients import GoveeClient

mcp = FastMCP("MCP Govee")
client = GoveeClient()


# =============================================================================
# Discovery Tools
# =============================================================================


@mcp.tool()
async def govee_discover() -> str:
    """Discover all Govee devices on the local network via UDP multicast.

    Sends a scan to 239.255.255.250:4001 and collects responses for the
    configured discovery timeout.  In Kubernetes, this requires hostNetwork: true
    so the pod can reach the LAN multicast group.
    """
    result = await client.discover()
    return json.dumps({"devices": result, "count": len(result)}, indent=2)


# =============================================================================
# Status Tools
# =============================================================================


@mcp.tool()
async def govee_get_status(host: Optional[str] = None) -> str:
    """Get the current status of a Govee device (on/off, brightness, color, color temperature).

    Args:
        host: Device IP address. Falls back to GOVEE_HOST env var if not provided.
    """
    result = await client.get_status(host)
    return json.dumps(result, indent=2)


# =============================================================================
# Power Tools
# =============================================================================


@mcp.tool()
async def govee_turn_on(host: Optional[str] = None) -> str:
    """Turn the Govee torch light on.

    Args:
        host: Device IP address. Falls back to GOVEE_HOST env var if not provided.
    """
    result = await client.turn(True, host)
    return json.dumps(result, indent=2)


@mcp.tool()
async def govee_turn_off(host: Optional[str] = None) -> str:
    """Turn the Govee torch light off.

    Args:
        host: Device IP address. Falls back to GOVEE_HOST env var if not provided.
    """
    result = await client.turn(False, host)
    return json.dumps(result, indent=2)


# =============================================================================
# Brightness Tools
# =============================================================================


@mcp.tool()
async def govee_set_brightness(brightness: int, host: Optional[str] = None) -> str:
    """Set the brightness of the Govee torch light.

    Args:
        brightness: Brightness level from 1 to 100.
        host: Device IP address. Falls back to GOVEE_HOST env var if not provided.
    """
    if brightness < 1 or brightness > 100:
        return json.dumps({"error": "Brightness must be between 1 and 100"})
    result = await client.set_brightness(brightness, host)
    return json.dumps(result, indent=2)


# =============================================================================
# Color Tools
# =============================================================================


@mcp.tool()
async def govee_set_color(
    r: int, g: int, b: int, host: Optional[str] = None
) -> str:
    """Set the color of the Govee torch light using RGB values.

    Args:
        r: Red component (0–255).
        g: Green component (0–255).
        b: Blue component (0–255).
        host: Device IP address. Falls back to GOVEE_HOST env var if not provided.
    """
    for name, val in [("r", r), ("g", g), ("b", b)]:
        if val < 0 or val > 255:
            return json.dumps({"error": f"{name} must be between 0 and 255"})
    result = await client.set_color(r, g, b, host)
    return json.dumps(result, indent=2)


@mcp.tool()
async def govee_set_color_temperature(
    kelvin: int, host: Optional[str] = None
) -> str:
    """Set the color temperature of the Govee torch light.

    Args:
        kelvin: Color temperature in Kelvin (2000 = warm white, 9000 = cool white).
        host: Device IP address. Falls back to GOVEE_HOST env var if not provided.
    """
    if kelvin < 2000 or kelvin > 9000:
        return json.dumps({"error": "Color temperature must be between 2000K and 9000K"})
    result = await client.set_color_temperature(kelvin, host)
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
