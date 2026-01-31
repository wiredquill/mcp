"""MCP Home Assistant - Streamable HTTP transport for Home Assistant."""

import json
from typing import Any, Optional, Tuple
from fastmcp import FastMCP

from .config import settings
from .clients import HomeAssistantClient

# Initialize FastMCP server
mcp = FastMCP("MCP Home Assistant")

# Initialize client
hass = HomeAssistantClient()


def safe_json_loads(value: Optional[str], param_name: str) -> Tuple[Any, Optional[str]]:
    """Safely parse JSON, returning (parsed_value, error_message)."""
    if not value:
        return None, None
    try:
        return json.loads(value), None
    except json.JSONDecodeError as e:
        return None, f"Invalid JSON for {param_name}: {value}. Error: {str(e)}"


# ==================== Core API ====================


@mcp.tool()
async def hass_get_config() -> str:
    """Get Home Assistant configuration."""
    result = await hass.get_config()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_check_config() -> str:
    """Validate Home Assistant configuration.yaml."""
    result = await hass.check_config()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_get_components() -> str:
    """Get list of loaded Home Assistant components."""
    result = await hass.get_components()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_ping() -> str:
    """Check connectivity to Home Assistant."""
    result = await hass.ping()
    return json.dumps({"connected": result})


# ==================== States ====================


@mcp.tool()
async def hass_get_states() -> str:
    """Get all entity states from Home Assistant."""
    result = await hass.get_states()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_get_state(entity_id: str) -> str:
    """Get state of a specific entity."""
    result = await hass.get_state(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_set_state(entity_id: str, state: str, attributes: Optional[str] = None) -> str:
    """Set state of an entity. attributes should be JSON object string e.g. '{"key": "value"}'."""
    attrs, err = safe_json_loads(attributes, "attributes")
    if err:
        return json.dumps({"error": err})
    result = await hass.set_state(entity_id, state, attrs)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_get_entities_by_domain(domain: str) -> str:
    """Get all entities for a specific domain (e.g., light, switch, sensor)."""
    result = await hass.get_entities_by_domain(domain)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_get_entity_domains() -> str:
    """Get list of unique entity domains."""
    result = await hass.get_entity_domains()
    return json.dumps(result, indent=2)


# ==================== Services ====================


@mcp.tool()
async def hass_get_services() -> str:
    """Get list of available Home Assistant services."""
    result = await hass.get_services()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_call_service(domain: str, service: str, service_data: Optional[str] = None) -> str:
    """Call a Home Assistant service. service_data should be JSON object string e.g. '{"entity_id": "light.living_room"}'."""
    data, err = safe_json_loads(service_data, "service_data")
    if err:
        return json.dumps({"error": err})
    result = await hass.call_service(domain, service, data)
    return json.dumps(result, indent=2)


# ==================== Events ====================


@mcp.tool()
async def hass_get_events() -> str:
    """Get list of available Home Assistant events."""
    result = await hass.get_events()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_fire_event(event_type: str, event_data: Optional[str] = None) -> str:
    """Fire an event on the Home Assistant event bus. event_data should be JSON object string."""
    data, err = safe_json_loads(event_data, "event_data")
    if err:
        return json.dumps({"error": err})
    result = await hass.fire_event(event_type, data)
    return json.dumps(result, indent=2)


# ==================== History & Logbook ====================


@mcp.tool()
async def hass_get_history(
    entity_ids: Optional[str] = None,
    timestamp: Optional[str] = None,
    end_time: Optional[str] = None,
) -> str:
    """Get history for entities. entity_ids should be comma-separated. timestamps in ISO format."""
    ids = entity_ids.split(",") if entity_ids else None
    result = await hass.get_history(timestamp, ids, end_time)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_get_logbook(
    entity_id: Optional[str] = None,
    timestamp: Optional[str] = None,
    end_time: Optional[str] = None,
) -> str:
    """Get logbook entries. timestamps in ISO format."""
    result = await hass.get_logbook(timestamp, entity_id, end_time)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_get_error_log() -> str:
    """Get Home Assistant error log."""
    result = await hass.get_error_log()
    return result


# ==================== Template ====================


@mcp.tool()
async def hass_render_template(template: str) -> str:
    """Render a Jinja2 template in Home Assistant."""
    result = await hass.render_template(template)
    return result


# ==================== Calendar ====================


@mcp.tool()
async def hass_get_calendars() -> str:
    """Get list of calendar entities."""
    result = await hass.get_calendars()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_get_calendar_events(calendar_entity_id: str, start: str, end: str) -> str:
    """Get events from a calendar. start and end in ISO format."""
    result = await hass.get_calendar_events(calendar_entity_id, start, end)
    return json.dumps(result, indent=2)


# ==================== Generic Control ====================


@mcp.tool()
async def hass_turn_on(entity_id: str) -> str:
    """Turn on an entity."""
    result = await hass.turn_on(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_turn_off(entity_id: str) -> str:
    """Turn off an entity."""
    result = await hass.turn_off(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_toggle(entity_id: str) -> str:
    """Toggle an entity."""
    result = await hass.toggle(entity_id)
    return json.dumps(result, indent=2)


# ==================== Light Control ====================


@mcp.tool()
async def hass_light_turn_on(
    entity_id: str,
    brightness: Optional[int] = None,
    brightness_pct: Optional[int] = None,
    color_name: Optional[str] = None,
    rgb_color: Optional[str] = None,
    color_temp: Optional[int] = None,
    kelvin: Optional[int] = None,
    transition: Optional[float] = None,
    effect: Optional[str] = None,
) -> str:
    """Turn on a light with optional parameters. rgb_color should be JSON array [r,g,b] e.g. '[255,0,0]'."""
    rgb, err = safe_json_loads(rgb_color, "rgb_color")
    if err:
        return json.dumps({"error": err})
    result = await hass.light_turn_on(
        entity_id=entity_id,
        brightness=brightness,
        brightness_pct=brightness_pct,
        color_name=color_name,
        rgb_color=rgb,
        color_temp=color_temp,
        kelvin=kelvin,
        transition=transition,
        effect=effect,
    )
    return json.dumps(result, indent=2)


# ==================== Climate Control ====================


@mcp.tool()
async def hass_climate_set_temperature(
    entity_id: str,
    temperature: Optional[float] = None,
    target_temp_high: Optional[float] = None,
    target_temp_low: Optional[float] = None,
    hvac_mode: Optional[str] = None,
) -> str:
    """Set climate temperature."""
    result = await hass.climate_set_temperature(
        entity_id, temperature, target_temp_high, target_temp_low, hvac_mode
    )
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_climate_set_hvac_mode(entity_id: str, hvac_mode: str) -> str:
    """Set climate HVAC mode (heat, cool, auto, off, etc.)."""
    result = await hass.climate_set_hvac_mode(entity_id, hvac_mode)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_climate_set_preset_mode(entity_id: str, preset_mode: str) -> str:
    """Set climate preset mode (away, home, eco, etc.)."""
    result = await hass.climate_set_preset_mode(entity_id, preset_mode)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_climate_set_fan_mode(entity_id: str, fan_mode: str) -> str:
    """Set climate fan mode."""
    result = await hass.climate_set_fan_mode(entity_id, fan_mode)
    return json.dumps(result, indent=2)


# ==================== Cover Control ====================


@mcp.tool()
async def hass_cover_open(entity_id: str) -> str:
    """Open a cover."""
    result = await hass.cover_open(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_cover_close(entity_id: str) -> str:
    """Close a cover."""
    result = await hass.cover_close(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_cover_stop(entity_id: str) -> str:
    """Stop a cover."""
    result = await hass.cover_stop(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_cover_set_position(entity_id: str, position: int) -> str:
    """Set cover position (0-100)."""
    result = await hass.cover_set_position(entity_id, position)
    return json.dumps(result, indent=2)


# ==================== Media Player Control ====================


@mcp.tool()
async def hass_media_player_play(entity_id: str) -> str:
    """Start media playback."""
    result = await hass.media_player_play(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_media_player_pause(entity_id: str) -> str:
    """Pause media playback."""
    result = await hass.media_player_pause(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_media_player_stop(entity_id: str) -> str:
    """Stop media playback."""
    result = await hass.media_player_stop(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_media_player_next(entity_id: str) -> str:
    """Skip to next track."""
    result = await hass.media_player_next(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_media_player_previous(entity_id: str) -> str:
    """Skip to previous track."""
    result = await hass.media_player_previous(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_media_player_set_volume(entity_id: str, volume_level: float) -> str:
    """Set media player volume (0.0-1.0)."""
    result = await hass.media_player_set_volume(entity_id, volume_level)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_media_player_mute(entity_id: str, is_volume_muted: bool) -> str:
    """Mute/unmute media player."""
    result = await hass.media_player_mute(entity_id, is_volume_muted)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_media_player_play_media(
    entity_id: str, media_content_type: str, media_content_id: str
) -> str:
    """Play specific media on a media player."""
    result = await hass.media_player_play_media(entity_id, media_content_type, media_content_id)
    return json.dumps(result, indent=2)


# ==================== Scene & Script ====================


@mcp.tool()
async def hass_scene_turn_on(entity_id: str, transition: Optional[float] = None) -> str:
    """Activate a scene."""
    result = await hass.scene_turn_on(entity_id, transition)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_script_turn_on(entity_id: str, variables: Optional[str] = None) -> str:
    """Run a script. variables should be JSON object string e.g. '{"var1": "value1"}'."""
    vars_dict, err = safe_json_loads(variables, "variables")
    if err:
        return json.dumps({"error": err})
    result = await hass.script_turn_on(entity_id, vars_dict)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_script_turn_off(entity_id: str) -> str:
    """Stop a running script."""
    result = await hass.script_turn_off(entity_id)
    return json.dumps(result, indent=2)


# ==================== Automation ====================


@mcp.tool()
async def hass_automation_trigger(entity_id: str, skip_condition: bool = False) -> str:
    """Trigger an automation."""
    result = await hass.automation_trigger(entity_id, skip_condition)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_automation_turn_on(entity_id: str) -> str:
    """Enable an automation."""
    result = await hass.automation_turn_on(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_automation_turn_off(entity_id: str) -> str:
    """Disable an automation."""
    result = await hass.automation_turn_off(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_automation_reload() -> str:
    """Reload all automations."""
    result = await hass.automation_reload()
    return json.dumps(result, indent=2)


# ==================== Input Helpers ====================


@mcp.tool()
async def hass_input_boolean_turn_on(entity_id: str) -> str:
    """Turn on an input boolean."""
    result = await hass.input_boolean_turn_on(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_input_boolean_turn_off(entity_id: str) -> str:
    """Turn off an input boolean."""
    result = await hass.input_boolean_turn_off(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_input_number_set(entity_id: str, value: float) -> str:
    """Set an input number value."""
    result = await hass.input_number_set(entity_id, value)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_input_select_set(entity_id: str, option: str) -> str:
    """Set an input select option."""
    result = await hass.input_select_set(entity_id, option)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_input_text_set(entity_id: str, value: str) -> str:
    """Set an input text value."""
    result = await hass.input_text_set(entity_id, value)
    return json.dumps(result, indent=2)


# ==================== Notifications ====================


@mcp.tool()
async def hass_notify(
    message: str,
    title: Optional[str] = None,
    target: Optional[str] = None,
    service: str = "notify",
) -> str:
    """Send a notification."""
    result = await hass.notify(message, title, target, service=service)
    return json.dumps(result, indent=2)


# ==================== Lock ====================


@mcp.tool()
async def hass_lock_lock(entity_id: str, code: Optional[str] = None) -> str:
    """Lock a lock."""
    result = await hass.lock_lock(entity_id, code)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_lock_unlock(entity_id: str, code: Optional[str] = None) -> str:
    """Unlock a lock."""
    result = await hass.lock_unlock(entity_id, code)
    return json.dumps(result, indent=2)


# ==================== Alarm ====================


@mcp.tool()
async def hass_alarm_arm_home(entity_id: str, code: Optional[str] = None) -> str:
    """Arm alarm in home mode."""
    result = await hass.alarm_arm_home(entity_id, code)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_alarm_arm_away(entity_id: str, code: Optional[str] = None) -> str:
    """Arm alarm in away mode."""
    result = await hass.alarm_arm_away(entity_id, code)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_alarm_arm_night(entity_id: str, code: Optional[str] = None) -> str:
    """Arm alarm in night mode."""
    result = await hass.alarm_arm_night(entity_id, code)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_alarm_disarm(entity_id: str, code: Optional[str] = None) -> str:
    """Disarm alarm."""
    result = await hass.alarm_disarm(entity_id, code)
    return json.dumps(result, indent=2)


# ==================== Fan ====================


@mcp.tool()
async def hass_fan_set_percentage(entity_id: str, percentage: int) -> str:
    """Set fan speed percentage (0-100)."""
    result = await hass.fan_set_percentage(entity_id, percentage)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_fan_set_preset_mode(entity_id: str, preset_mode: str) -> str:
    """Set fan preset mode."""
    result = await hass.fan_set_preset_mode(entity_id, preset_mode)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_fan_oscillate(entity_id: str, oscillating: bool) -> str:
    """Set fan oscillation on/off."""
    result = await hass.fan_oscillate(entity_id, oscillating)
    return json.dumps(result, indent=2)


# ==================== Vacuum ====================


@mcp.tool()
async def hass_vacuum_start(entity_id: str) -> str:
    """Start vacuum."""
    result = await hass.vacuum_start(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_vacuum_stop(entity_id: str) -> str:
    """Stop vacuum."""
    result = await hass.vacuum_stop(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_vacuum_pause(entity_id: str) -> str:
    """Pause vacuum."""
    result = await hass.vacuum_pause(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_vacuum_return_to_base(entity_id: str) -> str:
    """Return vacuum to base."""
    result = await hass.vacuum_return_to_base(entity_id)
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_vacuum_locate(entity_id: str) -> str:
    """Locate vacuum (plays sound)."""
    result = await hass.vacuum_locate(entity_id)
    return json.dumps(result, indent=2)


# ==================== Home Assistant Core ====================


@mcp.tool()
async def hass_restart() -> str:
    """Restart Home Assistant."""
    result = await hass.homeassistant_restart()
    return json.dumps(result, indent=2)


@mcp.tool()
async def hass_reload_core_config() -> str:
    """Reload Home Assistant core configuration."""
    result = await hass.homeassistant_reload_core_config()
    return json.dumps(result, indent=2)


def main():
    """Run the MCP server with Streamable HTTP transport."""
    mcp.run(
        transport="streamable-http",
        host=settings.server.host,
        port=settings.server.port,
    )


if __name__ == "__main__":
    main()
