"""Philips Hue API v2 client."""

import httpx
from typing import Any, Optional
from ..config import settings


class HueClient:
    """Client for Philips Hue Bridge API v2 (CLIP)."""

    def __init__(self):
        self.api_url = settings.hue.api_url
        self.api_key = settings.hue.api_key

    def _headers(self) -> dict:
        """Get headers for Hue API requests."""
        return {
            "hue-application-key": self.api_key,
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
    ) -> Any:
        """Make an API request to the Hue Bridge."""
        url = f"{self.api_url}/resource/{endpoint}"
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

    async def _put(self, endpoint: str, resource_id: str, data: dict) -> Any:
        """PUT request to update a specific resource."""
        url = f"{self.api_url}/resource/{endpoint}/{resource_id}"
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
            response = await client.put(
                url=url,
                headers=self._headers(),
                json=data,
            )
            response.raise_for_status()
            if response.content:
                return response.json()
            return None

    # Bridge & Discovery

    async def ping(self) -> bool:
        """Check connectivity to the Hue Bridge."""
        try:
            await self.get_bridge()
            return True
        except Exception:
            return False

    async def get_bridge(self) -> dict:
        """Get bridge information."""
        return await self._request("GET", "bridge")

    async def get_bridge_home(self) -> dict:
        """Get bridge home information."""
        return await self._request("GET", "bridge_home")

    # Lights

    async def get_lights(self) -> dict:
        """Get all lights."""
        return await self._request("GET", "light")

    async def get_light(self, light_id: str) -> dict:
        """Get a specific light by ID."""
        url = f"{self.api_url}/resource/light/{light_id}"
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
            response = await client.get(url=url, headers=self._headers())
            response.raise_for_status()
            return response.json()

    async def set_light_on(self, light_id: str, on: bool) -> dict:
        """Turn a light on or off."""
        return await self._put("light", light_id, {"on": {"on": on}})

    async def set_light_brightness(self, light_id: str, brightness: float) -> dict:
        """Set light brightness (0-100)."""
        return await self._put("light", light_id, {"dimming": {"brightness": brightness}})

    async def set_light_color_temperature(self, light_id: str, mirek: int) -> dict:
        """Set light color temperature in mirek (153-500)."""
        return await self._put("light", light_id, {"color_temperature": {"mirek": mirek}})

    async def set_light_color(self, light_id: str, x: float, y: float) -> dict:
        """Set light color using CIE xy coordinates."""
        return await self._put("light", light_id, {"color": {"xy": {"x": x, "y": y}}})

    async def set_light_state(
        self,
        light_id: str,
        on: Optional[bool] = None,
        brightness: Optional[float] = None,
        mirek: Optional[int] = None,
        xy: Optional[tuple[float, float]] = None,
    ) -> dict:
        """Set multiple light properties at once."""
        data = {}
        if on is not None:
            data["on"] = {"on": on}
        if brightness is not None:
            data["dimming"] = {"brightness": brightness}
        if mirek is not None:
            data["color_temperature"] = {"mirek": mirek}
        if xy is not None:
            data["color"] = {"xy": {"x": xy[0], "y": xy[1]}}
        return await self._put("light", light_id, data)

    # Rooms

    async def get_rooms(self) -> dict:
        """Get all rooms."""
        return await self._request("GET", "room")

    async def get_room(self, room_id: str) -> dict:
        """Get a specific room by ID."""
        url = f"{self.api_url}/resource/room/{room_id}"
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
            response = await client.get(url=url, headers=self._headers())
            response.raise_for_status()
            return response.json()

    # Zones

    async def get_zones(self) -> dict:
        """Get all zones."""
        return await self._request("GET", "zone")

    # Scenes

    async def get_scenes(self) -> dict:
        """Get all scenes."""
        return await self._request("GET", "scene")

    async def activate_scene(self, scene_id: str) -> dict:
        """Activate a scene."""
        return await self._put("scene", scene_id, {"recall": {"action": "active"}})

    # Grouped Lights

    async def get_grouped_lights(self) -> dict:
        """Get all grouped lights (for room/zone control)."""
        return await self._request("GET", "grouped_light")

    async def set_grouped_light_on(self, grouped_light_id: str, on: bool) -> dict:
        """Turn a grouped light (room/zone) on or off."""
        return await self._put("grouped_light", grouped_light_id, {"on": {"on": on}})

    async def set_grouped_light_brightness(
        self, grouped_light_id: str, brightness: float
    ) -> dict:
        """Set grouped light brightness (0-100)."""
        return await self._put(
            "grouped_light", grouped_light_id, {"dimming": {"brightness": brightness}}
        )

    # Devices

    async def get_devices(self) -> dict:
        """Get all devices."""
        return await self._request("GET", "device")

    # Motion Sensors

    async def get_motion_sensors(self) -> dict:
        """Get all motion sensors."""
        return await self._request("GET", "motion")

    # Temperature Sensors

    async def get_temperature_sensors(self) -> dict:
        """Get all temperature sensors."""
        return await self._request("GET", "temperature")

    # Light Level Sensors

    async def get_light_level_sensors(self) -> dict:
        """Get all light level sensors."""
        return await self._request("GET", "light_level")

    # Buttons

    async def get_buttons(self) -> dict:
        """Get all buttons."""
        return await self._request("GET", "button")

    # Entertainment

    async def get_entertainment_configurations(self) -> dict:
        """Get all entertainment configurations."""
        return await self._request("GET", "entertainment_configuration")

    async def get_entertainment(self) -> dict:
        """Get all entertainment resources."""
        return await self._request("GET", "entertainment")
