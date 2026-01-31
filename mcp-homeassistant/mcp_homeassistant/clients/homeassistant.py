"""Home Assistant API client with full REST API support."""

import httpx
from typing import Any, Optional
from ..config import settings


class HomeAssistantClient:
    """Client for Home Assistant REST API."""

    def __init__(self):
        self.base_url = settings.hass.base_url
        self.token = settings.hass.token

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
    ) -> Any:
        """Make an API request to Home Assistant."""
        url = f"{self.base_url}/api/{endpoint}"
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
                try:
                    return response.json()
                except Exception:
                    return response.text
            return None

    # ==================== Core API ====================

    async def get_api_status(self) -> dict:
        """Check if the API is running."""
        return await self._request("GET", "")

    async def get_config(self) -> dict:
        """Get Home Assistant configuration."""
        return await self._request("GET", "config")

    async def check_config(self) -> dict:
        """Validate configuration.yaml."""
        return await self._request("POST", "config/core/check_config")

    async def get_components(self) -> list[str]:
        """Get list of loaded components."""
        return await self._request("GET", "components")

    # ==================== Events ====================

    async def get_events(self) -> list[dict]:
        """Get list of available events."""
        return await self._request("GET", "events")

    async def fire_event(self, event_type: str, event_data: Optional[dict] = None) -> dict:
        """Fire an event on the event bus."""
        return await self._request("POST", f"events/{event_type}", json=event_data or {})

    # ==================== Services ====================

    async def get_services(self) -> list[dict]:
        """Get list of available services."""
        return await self._request("GET", "services")

    async def call_service(
        self,
        domain: str,
        service: str,
        service_data: Optional[dict] = None,
        target: Optional[dict] = None,
        return_response: bool = False,
    ) -> list[dict]:
        """Call a service."""
        data = service_data or {}
        if target:
            data["target"] = target
        if return_response:
            data["return_response"] = True
        return await self._request("POST", f"services/{domain}/{service}", json=data)

    # ==================== States ====================

    async def get_states(self) -> list[dict]:
        """Get all entity states."""
        return await self._request("GET", "states")

    async def get_state(self, entity_id: str) -> dict:
        """Get state of a specific entity."""
        return await self._request("GET", f"states/{entity_id}")

    async def set_state(
        self,
        entity_id: str,
        state: str,
        attributes: Optional[dict] = None,
    ) -> dict:
        """Set state of an entity."""
        data = {"state": state}
        if attributes:
            data["attributes"] = attributes
        return await self._request("POST", f"states/{entity_id}", json=data)

    async def delete_state(self, entity_id: str) -> None:
        """Delete an entity state."""
        await self._request("DELETE", f"states/{entity_id}")

    # ==================== History ====================

    async def get_history(
        self,
        timestamp: Optional[str] = None,
        entity_ids: Optional[list[str]] = None,
        end_time: Optional[str] = None,
        minimal_response: bool = False,
        significant_changes_only: bool = False,
        no_attributes: bool = False,
    ) -> list[list[dict]]:
        """Get history for entities."""
        endpoint = f"history/period/{timestamp}" if timestamp else "history/period"
        params = {}
        if entity_ids:
            params["filter_entity_id"] = ",".join(entity_ids)
        if end_time:
            params["end_time"] = end_time
        if minimal_response:
            params["minimal_response"] = "true"
        if significant_changes_only:
            params["significant_changes_only"] = "true"
        if no_attributes:
            params["no_attributes"] = "true"
        return await self._request("GET", endpoint, params=params if params else None)

    # ==================== Logbook ====================

    async def get_logbook(
        self,
        timestamp: Optional[str] = None,
        entity_id: Optional[str] = None,
        end_time: Optional[str] = None,
    ) -> list[dict]:
        """Get logbook entries."""
        endpoint = f"logbook/{timestamp}" if timestamp else "logbook"
        params = {}
        if entity_id:
            params["entity"] = entity_id
        if end_time:
            params["end_time"] = end_time
        return await self._request("GET", endpoint, params=params if params else None)

    # ==================== Error Log ====================

    async def get_error_log(self) -> str:
        """Get error log."""
        return await self._request("GET", "error_log")

    # ==================== Template ====================

    async def render_template(self, template: str) -> str:
        """Render a Jinja2 template."""
        return await self._request("POST", "template", json={"template": template})

    # ==================== Intent ====================

    async def handle_intent(self, name: str, data: Optional[dict] = None) -> dict:
        """Handle an intent."""
        payload = {"name": name}
        if data:
            payload["data"] = data
        return await self._request("POST", "intent/handle", json=payload)

    # ==================== Calendars ====================

    async def get_calendars(self) -> list[dict]:
        """Get list of calendar entities."""
        return await self._request("GET", "calendars")

    async def get_calendar_events(
        self,
        calendar_entity_id: str,
        start: str,
        end: str,
    ) -> list[dict]:
        """Get events from a calendar."""
        params = {"start": start, "end": end}
        return await self._request("GET", f"calendars/{calendar_entity_id}", params=params)

    # ==================== Camera ====================

    async def get_camera_image(self, camera_entity_id: str) -> bytes:
        """Get camera image."""
        url = f"{self.base_url}/api/camera_proxy/{camera_entity_id}"
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
            response = await client.get(url, headers=self._headers())
            response.raise_for_status()
            return response.content

    # ==================== Convenience Methods ====================

    async def turn_on(self, entity_id: str, **kwargs) -> list[dict]:
        """Turn on an entity."""
        domain = entity_id.split(".")[0]
        service_data = {"entity_id": entity_id, **kwargs}
        return await self.call_service(domain, "turn_on", service_data)

    async def turn_off(self, entity_id: str, **kwargs) -> list[dict]:
        """Turn off an entity."""
        domain = entity_id.split(".")[0]
        service_data = {"entity_id": entity_id, **kwargs}
        return await self.call_service(domain, "turn_off", service_data)

    async def toggle(self, entity_id: str, **kwargs) -> list[dict]:
        """Toggle an entity."""
        domain = entity_id.split(".")[0]
        service_data = {"entity_id": entity_id, **kwargs}
        return await self.call_service(domain, "toggle", service_data)

    # ==================== Light Specific ====================

    async def light_turn_on(
        self,
        entity_id: str,
        brightness: Optional[int] = None,
        brightness_pct: Optional[int] = None,
        color_name: Optional[str] = None,
        rgb_color: Optional[list[int]] = None,
        hs_color: Optional[list[float]] = None,
        xy_color: Optional[list[float]] = None,
        color_temp: Optional[int] = None,
        kelvin: Optional[int] = None,
        transition: Optional[float] = None,
        effect: Optional[str] = None,
    ) -> list[dict]:
        """Turn on a light with optional parameters."""
        service_data = {"entity_id": entity_id}
        if brightness is not None:
            service_data["brightness"] = brightness
        if brightness_pct is not None:
            service_data["brightness_pct"] = brightness_pct
        if color_name:
            service_data["color_name"] = color_name
        if rgb_color:
            service_data["rgb_color"] = rgb_color
        if hs_color:
            service_data["hs_color"] = hs_color
        if xy_color:
            service_data["xy_color"] = xy_color
        if color_temp:
            service_data["color_temp"] = color_temp
        if kelvin:
            service_data["kelvin"] = kelvin
        if transition is not None:
            service_data["transition"] = transition
        if effect:
            service_data["effect"] = effect
        return await self.call_service("light", "turn_on", service_data)

    # ==================== Climate Specific ====================

    async def climate_set_temperature(
        self,
        entity_id: str,
        temperature: Optional[float] = None,
        target_temp_high: Optional[float] = None,
        target_temp_low: Optional[float] = None,
        hvac_mode: Optional[str] = None,
    ) -> list[dict]:
        """Set climate temperature."""
        service_data = {"entity_id": entity_id}
        if temperature is not None:
            service_data["temperature"] = temperature
        if target_temp_high is not None:
            service_data["target_temp_high"] = target_temp_high
        if target_temp_low is not None:
            service_data["target_temp_low"] = target_temp_low
        if hvac_mode:
            service_data["hvac_mode"] = hvac_mode
        return await self.call_service("climate", "set_temperature", service_data)

    async def climate_set_hvac_mode(self, entity_id: str, hvac_mode: str) -> list[dict]:
        """Set climate HVAC mode."""
        return await self.call_service(
            "climate", "set_hvac_mode", {"entity_id": entity_id, "hvac_mode": hvac_mode}
        )

    async def climate_set_preset_mode(self, entity_id: str, preset_mode: str) -> list[dict]:
        """Set climate preset mode."""
        return await self.call_service(
            "climate", "set_preset_mode", {"entity_id": entity_id, "preset_mode": preset_mode}
        )

    async def climate_set_fan_mode(self, entity_id: str, fan_mode: str) -> list[dict]:
        """Set climate fan mode."""
        return await self.call_service(
            "climate", "set_fan_mode", {"entity_id": entity_id, "fan_mode": fan_mode}
        )

    # ==================== Cover Specific ====================

    async def cover_open(self, entity_id: str) -> list[dict]:
        """Open a cover."""
        return await self.call_service("cover", "open_cover", {"entity_id": entity_id})

    async def cover_close(self, entity_id: str) -> list[dict]:
        """Close a cover."""
        return await self.call_service("cover", "close_cover", {"entity_id": entity_id})

    async def cover_stop(self, entity_id: str) -> list[dict]:
        """Stop a cover."""
        return await self.call_service("cover", "stop_cover", {"entity_id": entity_id})

    async def cover_set_position(self, entity_id: str, position: int) -> list[dict]:
        """Set cover position."""
        return await self.call_service(
            "cover", "set_cover_position", {"entity_id": entity_id, "position": position}
        )

    # ==================== Media Player Specific ====================

    async def media_player_play(self, entity_id: str) -> list[dict]:
        """Start media playback."""
        return await self.call_service("media_player", "media_play", {"entity_id": entity_id})

    async def media_player_pause(self, entity_id: str) -> list[dict]:
        """Pause media playback."""
        return await self.call_service("media_player", "media_pause", {"entity_id": entity_id})

    async def media_player_stop(self, entity_id: str) -> list[dict]:
        """Stop media playback."""
        return await self.call_service("media_player", "media_stop", {"entity_id": entity_id})

    async def media_player_next(self, entity_id: str) -> list[dict]:
        """Skip to next track."""
        return await self.call_service("media_player", "media_next_track", {"entity_id": entity_id})

    async def media_player_previous(self, entity_id: str) -> list[dict]:
        """Skip to previous track."""
        return await self.call_service("media_player", "media_previous_track", {"entity_id": entity_id})

    async def media_player_set_volume(self, entity_id: str, volume_level: float) -> list[dict]:
        """Set media player volume."""
        return await self.call_service(
            "media_player", "volume_set", {"entity_id": entity_id, "volume_level": volume_level}
        )

    async def media_player_mute(self, entity_id: str, is_volume_muted: bool) -> list[dict]:
        """Mute/unmute media player."""
        return await self.call_service(
            "media_player", "volume_mute", {"entity_id": entity_id, "is_volume_muted": is_volume_muted}
        )

    async def media_player_play_media(
        self,
        entity_id: str,
        media_content_type: str,
        media_content_id: str,
    ) -> list[dict]:
        """Play specific media."""
        return await self.call_service(
            "media_player",
            "play_media",
            {
                "entity_id": entity_id,
                "media_content_type": media_content_type,
                "media_content_id": media_content_id,
            },
        )

    # ==================== Scene & Script ====================

    async def scene_turn_on(self, entity_id: str, transition: Optional[float] = None) -> list[dict]:
        """Activate a scene."""
        service_data = {"entity_id": entity_id}
        if transition is not None:
            service_data["transition"] = transition
        return await self.call_service("scene", "turn_on", service_data)

    async def script_turn_on(self, entity_id: str, variables: Optional[dict] = None) -> list[dict]:
        """Run a script."""
        service_data = {"entity_id": entity_id}
        if variables:
            service_data["variables"] = variables
        return await self.call_service("script", "turn_on", service_data)

    async def script_turn_off(self, entity_id: str) -> list[dict]:
        """Stop a running script."""
        return await self.call_service("script", "turn_off", {"entity_id": entity_id})

    # ==================== Automation ====================

    async def automation_trigger(self, entity_id: str, skip_condition: bool = False) -> list[dict]:
        """Trigger an automation."""
        service_data = {"entity_id": entity_id}
        if skip_condition:
            service_data["skip_condition"] = True
        return await self.call_service("automation", "trigger", service_data)

    async def automation_turn_on(self, entity_id: str) -> list[dict]:
        """Enable an automation."""
        return await self.call_service("automation", "turn_on", {"entity_id": entity_id})

    async def automation_turn_off(self, entity_id: str) -> list[dict]:
        """Disable an automation."""
        return await self.call_service("automation", "turn_off", {"entity_id": entity_id})

    async def automation_reload(self) -> list[dict]:
        """Reload automations."""
        return await self.call_service("automation", "reload")

    # ==================== Input Helpers ====================

    async def input_boolean_turn_on(self, entity_id: str) -> list[dict]:
        """Turn on an input boolean."""
        return await self.call_service("input_boolean", "turn_on", {"entity_id": entity_id})

    async def input_boolean_turn_off(self, entity_id: str) -> list[dict]:
        """Turn off an input boolean."""
        return await self.call_service("input_boolean", "turn_off", {"entity_id": entity_id})

    async def input_number_set(self, entity_id: str, value: float) -> list[dict]:
        """Set an input number value."""
        return await self.call_service(
            "input_number", "set_value", {"entity_id": entity_id, "value": value}
        )

    async def input_select_set(self, entity_id: str, option: str) -> list[dict]:
        """Set an input select option."""
        return await self.call_service(
            "input_select", "select_option", {"entity_id": entity_id, "option": option}
        )

    async def input_text_set(self, entity_id: str, value: str) -> list[dict]:
        """Set an input text value."""
        return await self.call_service(
            "input_text", "set_value", {"entity_id": entity_id, "value": value}
        )

    async def input_datetime_set(
        self,
        entity_id: str,
        date: Optional[str] = None,
        time: Optional[str] = None,
        datetime: Optional[str] = None,
    ) -> list[dict]:
        """Set an input datetime value."""
        service_data = {"entity_id": entity_id}
        if date:
            service_data["date"] = date
        if time:
            service_data["time"] = time
        if datetime:
            service_data["datetime"] = datetime
        return await self.call_service("input_datetime", "set_datetime", service_data)

    # ==================== Notify ====================

    async def notify(
        self,
        message: str,
        title: Optional[str] = None,
        target: Optional[str] = None,
        data: Optional[dict] = None,
        service: str = "notify",
    ) -> list[dict]:
        """Send a notification."""
        service_data = {"message": message}
        if title:
            service_data["title"] = title
        if target:
            service_data["target"] = target
        if data:
            service_data["data"] = data
        return await self.call_service("notify", service, service_data)

    # ==================== Home Assistant Core ====================

    async def homeassistant_restart(self) -> list[dict]:
        """Restart Home Assistant."""
        return await self.call_service("homeassistant", "restart")

    async def homeassistant_stop(self) -> list[dict]:
        """Stop Home Assistant."""
        return await self.call_service("homeassistant", "stop")

    async def homeassistant_reload_core_config(self) -> list[dict]:
        """Reload core configuration."""
        return await self.call_service("homeassistant", "reload_core_config")

    async def homeassistant_reload_config_entry(self, entry_id: str) -> list[dict]:
        """Reload a config entry."""
        return await self.call_service(
            "homeassistant", "reload_config_entry", {"entry_id": entry_id}
        )

    # ==================== Lock ====================

    async def lock_lock(self, entity_id: str, code: Optional[str] = None) -> list[dict]:
        """Lock a lock."""
        service_data = {"entity_id": entity_id}
        if code:
            service_data["code"] = code
        return await self.call_service("lock", "lock", service_data)

    async def lock_unlock(self, entity_id: str, code: Optional[str] = None) -> list[dict]:
        """Unlock a lock."""
        service_data = {"entity_id": entity_id}
        if code:
            service_data["code"] = code
        return await self.call_service("lock", "unlock", service_data)

    # ==================== Alarm Control Panel ====================

    async def alarm_arm_home(self, entity_id: str, code: Optional[str] = None) -> list[dict]:
        """Arm alarm in home mode."""
        service_data = {"entity_id": entity_id}
        if code:
            service_data["code"] = code
        return await self.call_service("alarm_control_panel", "alarm_arm_home", service_data)

    async def alarm_arm_away(self, entity_id: str, code: Optional[str] = None) -> list[dict]:
        """Arm alarm in away mode."""
        service_data = {"entity_id": entity_id}
        if code:
            service_data["code"] = code
        return await self.call_service("alarm_control_panel", "alarm_arm_away", service_data)

    async def alarm_arm_night(self, entity_id: str, code: Optional[str] = None) -> list[dict]:
        """Arm alarm in night mode."""
        service_data = {"entity_id": entity_id}
        if code:
            service_data["code"] = code
        return await self.call_service("alarm_control_panel", "alarm_arm_night", service_data)

    async def alarm_disarm(self, entity_id: str, code: Optional[str] = None) -> list[dict]:
        """Disarm alarm."""
        service_data = {"entity_id": entity_id}
        if code:
            service_data["code"] = code
        return await self.call_service("alarm_control_panel", "alarm_disarm", service_data)

    async def alarm_trigger(self, entity_id: str) -> list[dict]:
        """Trigger alarm."""
        return await self.call_service(
            "alarm_control_panel", "alarm_trigger", {"entity_id": entity_id}
        )

    # ==================== Fan ====================

    async def fan_set_percentage(self, entity_id: str, percentage: int) -> list[dict]:
        """Set fan speed percentage."""
        return await self.call_service(
            "fan", "set_percentage", {"entity_id": entity_id, "percentage": percentage}
        )

    async def fan_set_preset_mode(self, entity_id: str, preset_mode: str) -> list[dict]:
        """Set fan preset mode."""
        return await self.call_service(
            "fan", "set_preset_mode", {"entity_id": entity_id, "preset_mode": preset_mode}
        )

    async def fan_oscillate(self, entity_id: str, oscillating: bool) -> list[dict]:
        """Set fan oscillation."""
        return await self.call_service(
            "fan", "oscillate", {"entity_id": entity_id, "oscillating": oscillating}
        )

    async def fan_set_direction(self, entity_id: str, direction: str) -> list[dict]:
        """Set fan direction."""
        return await self.call_service(
            "fan", "set_direction", {"entity_id": entity_id, "direction": direction}
        )

    # ==================== Vacuum ====================

    async def vacuum_start(self, entity_id: str) -> list[dict]:
        """Start vacuum."""
        return await self.call_service("vacuum", "start", {"entity_id": entity_id})

    async def vacuum_stop(self, entity_id: str) -> list[dict]:
        """Stop vacuum."""
        return await self.call_service("vacuum", "stop", {"entity_id": entity_id})

    async def vacuum_pause(self, entity_id: str) -> list[dict]:
        """Pause vacuum."""
        return await self.call_service("vacuum", "pause", {"entity_id": entity_id})

    async def vacuum_return_to_base(self, entity_id: str) -> list[dict]:
        """Return vacuum to base."""
        return await self.call_service("vacuum", "return_to_base", {"entity_id": entity_id})

    async def vacuum_locate(self, entity_id: str) -> list[dict]:
        """Locate vacuum."""
        return await self.call_service("vacuum", "locate", {"entity_id": entity_id})

    async def vacuum_clean_spot(self, entity_id: str) -> list[dict]:
        """Start spot cleaning."""
        return await self.call_service("vacuum", "clean_spot", {"entity_id": entity_id})

    # ==================== Utility ====================

    async def ping(self) -> bool:
        """Check connectivity to Home Assistant."""
        try:
            result = await self.get_api_status()
            return result.get("message") == "API running."
        except Exception:
            return False

    async def get_entities_by_domain(self, domain: str) -> list[dict]:
        """Get all entities for a specific domain."""
        states = await self.get_states()
        return [s for s in states if s["entity_id"].startswith(f"{domain}.")]

    async def get_entity_domains(self) -> list[str]:
        """Get list of unique entity domains."""
        states = await self.get_states()
        domains = set()
        for state in states:
            domain = state["entity_id"].split(".")[0]
            domains.add(domain)
        return sorted(list(domains))
