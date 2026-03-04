"""Govee LAN API UDP client."""

import asyncio
import json
import socket
from typing import Optional

from ..config import settings

GOVEE_MULTICAST_ADDR = "239.255.255.250"
GOVEE_DISCOVERY_PORT = 4001
GOVEE_RESPONSE_PORT = 4002
GOVEE_CONTROL_PORT = 4003


class GoveeClient:
    """Client for the Govee LAN API via UDP."""

    def __init__(self):
        self.host = settings.govee.host
        self.command_timeout = settings.govee.command_timeout
        self.discovery_timeout = settings.govee.discovery_timeout

    def _resolve_host(self, host: Optional[str]) -> str:
        """Return the host to use, raising if none is configured."""
        resolved = host or self.host
        if not resolved:
            raise ValueError(
                "No device host specified. Set GOVEE_HOST or pass a host parameter."
            )
        return resolved

    async def discover(self) -> list[dict]:
        """Discover Govee devices on the local network via UDP multicast.

        Sends a scan request to 239.255.255.250:4001 and collects responses
        on port 4002.  Requires the pod to have multicast access (hostNetwork).
        """
        scan_msg = json.dumps(
            {"msg": {"cmd": "scan", "data": {"account_topic": "reserve"}}}
        ).encode()
        timeout = self.discovery_timeout

        def _discover() -> list[dict]:
            devices: list[dict] = []

            recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            recv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            recv_sock.bind(("", GOVEE_RESPONSE_PORT))
            recv_sock.settimeout(timeout)

            send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            send_sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)

            try:
                send_sock.sendto(scan_msg, (GOVEE_MULTICAST_ADDR, GOVEE_DISCOVERY_PORT))
                while True:
                    try:
                        data, _ = recv_sock.recvfrom(4096)
                        msg = json.loads(data)
                        if msg.get("msg", {}).get("cmd") == "scan":
                            devices.append(msg["msg"]["data"])
                    except socket.timeout:
                        break
            finally:
                send_sock.close()
                recv_sock.close()

            return devices

        return await asyncio.to_thread(_discover)

    async def get_status(self, host: Optional[str] = None) -> dict:
        """Query the current status of a device (on/off, brightness, color, colorTemp)."""
        device_host = self._resolve_host(host)
        message = json.dumps({"msg": {"cmd": "devStatus", "data": {}}}).encode()
        timeout = self.command_timeout

        def _query() -> dict:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(timeout)
            try:
                sock.sendto(message, (device_host, GOVEE_CONTROL_PORT))
                data, _ = sock.recvfrom(4096)
                return json.loads(data)
            finally:
                sock.close()

        return await asyncio.to_thread(_query)

    async def _send_command(self, cmd: str, data: dict, host: Optional[str] = None) -> dict:
        """Send a fire-and-forget control command to the device."""
        device_host = self._resolve_host(host)
        message = json.dumps({"msg": {"cmd": cmd, "data": data}}).encode()

        def _send() -> None:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                sock.sendto(message, (device_host, GOVEE_CONTROL_PORT))
            finally:
                sock.close()

        await asyncio.to_thread(_send)
        return {"cmd": cmd, "host": device_host, "status": "sent"}

    async def turn(self, on: bool, host: Optional[str] = None) -> dict:
        """Turn the device on (True) or off (False)."""
        return await self._send_command("turn", {"value": 1 if on else 0}, host)

    async def set_brightness(self, brightness: int, host: Optional[str] = None) -> dict:
        """Set brightness (1–100)."""
        return await self._send_command("brightness", {"value": brightness}, host)

    async def set_color(
        self, r: int, g: int, b: int, host: Optional[str] = None
    ) -> dict:
        """Set RGB color.  Setting colorTemInKelvin to 0 activates RGB mode."""
        return await self._send_command(
            "colorwc",
            {"color": {"r": r, "g": g, "b": b}, "colorTemInKelvin": 0},
            host,
        )

    async def set_color_temperature(
        self, kelvin: int, host: Optional[str] = None
    ) -> dict:
        """Set color temperature in Kelvin (2000–9000)."""
        return await self._send_command(
            "colorwc",
            {"color": {"r": 0, "g": 0, "b": 0}, "colorTemInKelvin": kelvin},
            host,
        )
