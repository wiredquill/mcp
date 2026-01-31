"""Apple TV client using pyatv."""

import pyatv
from pyatv.const import Protocol
from typing import Any, Optional, List
from ..config import settings


class AppleTVClient:
    """Client for Apple TV using pyatv."""

    def __init__(self):
        self.host = settings.appletv.host
        self.name = settings.appletv.name
        self.identifier = settings.appletv.identifier
        self.airplay_credentials = settings.appletv.airplay_credentials
        self.companion_credentials = settings.appletv.companion_credentials
        self.mrp_credentials = settings.appletv.mrp_credentials
        self._atv = None
        self._config = None

    async def _get_config(self) -> Optional[pyatv.interface.BaseConfig]:
        """Scan for and return Apple TV configuration."""
        # If we have a specific host, scan just that IP
        if self.host:
            atvs = await pyatv.scan(hosts=[self.host])
        else:
            atvs = await pyatv.scan()

        if not atvs:
            return None

        # Find matching device by name or identifier if specified
        for atv in atvs:
            if self.name and atv.name == self.name:
                return atv
            if self.identifier and atv.identifier == self.identifier:
                return atv

        # If no specific match required, return first found
        if not self.name and not self.identifier:
            return atvs[0]

        return None

    async def _connect(self) -> Optional[pyatv.interface.AppleTV]:
        """Connect to Apple TV."""
        if self._atv:
            return self._atv

        config = await self._get_config()
        if not config:
            return None

        # Set credentials if provided
        if self.mrp_credentials:
            config.set_credentials(Protocol.MRP, self.mrp_credentials)
        if self.airplay_credentials:
            config.set_credentials(Protocol.AirPlay, self.airplay_credentials)
        if self.companion_credentials:
            config.set_credentials(Protocol.Companion, self.companion_credentials)

        self._atv = await pyatv.connect(config)
        self._config = config
        return self._atv

    async def disconnect(self):
        """Disconnect from Apple TV."""
        if self._atv:
            self._atv.close()
            self._atv = None
            self._config = None

    async def scan_devices(self) -> List[dict]:
        """Scan for all Apple TV devices on the network."""
        atvs = await pyatv.scan()
        devices = []
        for atv in atvs:
            devices.append({
                "name": atv.name,
                "identifier": str(atv.identifier),
                "address": str(atv.address),
                "device_info": {
                    "model": str(atv.device_info.model) if atv.device_info else None,
                    "operating_system": str(atv.device_info.operating_system) if atv.device_info else None,
                    "version": str(atv.device_info.version) if atv.device_info else None,
                },
                "services": [str(service.protocol) for service in atv.services],
            })
        return devices

    async def get_playing(self) -> Optional[dict]:
        """Get currently playing media information."""
        atv = await self._connect()
        if not atv:
            return None

        try:
            playing = await atv.metadata.playing()

            # Build response with all available metadata
            result = {
                "title": playing.title,
                "media_type": str(playing.media_type) if playing.media_type else None,
                "device_state": str(playing.device_state) if playing.device_state else None,
                "artist": playing.artist,
                "album": playing.album,
                "genre": playing.genre,
                "total_time": playing.total_time,
                "position": playing.position,
                "shuffle": str(playing.shuffle) if playing.shuffle else None,
                "repeat": str(playing.repeat) if playing.repeat else None,
                # TV show specific
                "series_name": playing.series_name,
                "season_number": playing.season_number,
                "episode_number": playing.episode_number,
                # Identifiers
                "content_identifier": playing.content_identifier,
                "app": None,
                "hash": playing.hash,
            }

            # Try to get app info
            try:
                app = await atv.apps.current_app
                if app:
                    result["app"] = {
                        "name": app.name,
                        "identifier": app.identifier,
                    }
            except Exception:
                pass

            return result
        except Exception as e:
            return {"error": str(e)}

    async def get_device_info(self) -> Optional[dict]:
        """Get Apple TV device information."""
        atv = await self._connect()
        if not atv:
            return None

        try:
            info = atv.device_info
            return {
                "name": self._config.name if self._config else None,
                "identifier": str(self._config.identifier) if self._config else None,
                "address": str(self._config.address) if self._config else None,
                "model": str(info.model) if info and info.model else None,
                "operating_system": str(info.operating_system) if info and info.operating_system else None,
                "version": str(info.version) if info and info.version else None,
            }
        except Exception as e:
            return {"error": str(e)}

    async def get_app_list(self) -> Optional[List[dict]]:
        """Get list of installed apps."""
        atv = await self._connect()
        if not atv:
            return None

        try:
            apps = await atv.apps.app_list()
            return [{"name": app.name, "identifier": app.identifier} for app in apps]
        except Exception as e:
            return [{"error": str(e)}]

    async def ping(self) -> bool:
        """Check connectivity to Apple TV."""
        try:
            atv = await self._connect()
            return atv is not None
        except Exception:
            return False
