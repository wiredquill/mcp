# MCP Hue

MCP server for Philips Hue smart lighting with Streamable HTTP transport.

## Features

- **Light Control**: Turn lights on/off, set brightness, color temperature, and color
- **Room/Zone Control**: Control all lights in a room or zone together
- **Scene Activation**: Activate saved Hue scenes
- **Device Discovery**: Get all lights, rooms, zones, and devices
- **Sensor Access**: Read motion, temperature, and light level sensors
- **Entertainment**: Access Hue Entertainment configurations

## Requirements

- Philips Hue Bridge (v2 API)
- Hue Bridge API Key (Application Key)
- Network access to the Hue Bridge

## Generating a Hue API Key

1. Press the **link button** on your Hue Bridge
2. Within 30 seconds, make a POST request to your bridge:

```bash
curl -k -X POST "https://<bridge-ip>/api" \
  -H "Content-Type: application/json" \
  -d '{"devicetype":"mcp-hue#kubernetes"}'
```

3. The response contains your API key in the `username` field:

```json
[{"success":{"username":"your-api-key-here"}}]
```

4. Store this key securely - it's used for all API requests.

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `HUE_HOST` | IP address of your Hue Bridge | `localhost` |
| `HUE_API_KEY` | Hue Bridge Application Key | (required) |
| `HUE_SSL` | Use HTTPS (required for API v2) | `true` |
| `MCP_HOST` | MCP server bind address | `0.0.0.0` |
| `MCP_PORT` | MCP server port | `8080` |
| `MCP_DEBUG` | Enable debug logging | `false` |

## Available Tools

### Bridge & Connectivity

| Tool | Description |
|------|-------------|
| `hue_ping` | Check connectivity to the Hue Bridge |
| `hue_get_bridge` | Get bridge information (model, version, ID) |

### Light Control

| Tool | Description |
|------|-------------|
| `hue_get_lights` | Get all lights with states and capabilities |
| `hue_get_light` | Get details for a specific light |
| `hue_light_on` | Turn a light on |
| `hue_light_off` | Turn a light off |
| `hue_set_brightness` | Set light brightness (0-100) |
| `hue_set_color_temperature` | Set color temperature in mirek (153-500) |
| `hue_set_color_xy` | Set color using CIE xy coordinates |
| `hue_set_light_state` | Set multiple properties at once |

### Room & Zone Control

| Tool | Description |
|------|-------------|
| `hue_get_rooms` | Get all rooms |
| `hue_get_room` | Get a specific room |
| `hue_get_zones` | Get all zones |
| `hue_get_grouped_lights` | Get all grouped lights |
| `hue_grouped_light_on` | Turn on all lights in a group |
| `hue_grouped_light_off` | Turn off all lights in a group |
| `hue_set_grouped_brightness` | Set brightness for all lights in a group |

### Scenes

| Tool | Description |
|------|-------------|
| `hue_get_scenes` | Get all scenes |
| `hue_activate_scene` | Activate a scene by ID |

### Devices & Sensors

| Tool | Description |
|------|-------------|
| `hue_get_devices` | Get all devices |
| `hue_get_motion_sensors` | Get motion sensors |
| `hue_get_temperature_sensors` | Get temperature sensors |
| `hue_get_light_level_sensors` | Get light level sensors |
| `hue_get_buttons` | Get button devices |

### Entertainment

| Tool | Description |
|------|-------------|
| `hue_get_entertainment_configurations` | Get entertainment configurations |
| `hue_get_entertainment` | Get entertainment resources |

## Deployment

### Local Development

```bash
# Install dependencies
pip install -e .

# Set environment variables
export HUE_HOST="192.168.1.100"
export HUE_API_KEY="your-api-key"

# Run the server
mcp-hue
```

### Docker

```bash
# Build
docker build -t mcp-hue:latest .

# Run
docker run -p 8080:8080 \
  -e HUE_HOST="192.168.1.100" \
  -e HUE_API_KEY="your-api-key" \
  mcp-hue:latest
```

### Kubernetes (Rancher Fleet)

1. Update `k8s/deployment.yaml`:
   - Set `HUE_HOST` to your Hue Bridge IP
   - Set `HUE_API_KEY` in the Secret
   - Adjust `loadBalancerIP` if needed

2. Build and push the container:

```bash
docker build -t registry.infra.wiredquill.com/repo/mcp-hue:latest .
docker push registry.infra.wiredquill.com/repo/mcp-hue:latest
```

3. Deploy to Kubernetes:

```bash
kubectl apply -f k8s/deployment.yaml
```

Or let Fleet auto-deploy from the wq-fleet repository.

## Claude Desktop Configuration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "hue-mcp": {
      "command": "mcp-proxy",
      "args": ["--transport", "streamablehttp", "http://10.0.10.112:8080/mcp"]
    }
  }
}
```

## Color Temperature Reference

Mirek (micro reciprocal kelvin) values:

| Mirek | Kelvin | Description |
|-------|--------|-------------|
| 153 | 6500K | Cool daylight |
| 250 | 4000K | Neutral white |
| 370 | 2700K | Soft white |
| 500 | 2000K | Warm/candlelight |

## CIE xy Color Reference

Common color coordinates:

| Color | x | y |
|-------|---|---|
| Red | 0.675 | 0.322 |
| Green | 0.409 | 0.518 |
| Blue | 0.167 | 0.040 |
| White | 0.313 | 0.329 |
| Orange | 0.600 | 0.380 |
| Pink | 0.415 | 0.192 |

## License

MIT
