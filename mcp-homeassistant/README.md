# MCP Home Assistant

MCP server for Home Assistant with Streamable HTTP transport.

## Supported Features

- **Entities** - Control lights, switches, sensors, and other devices
- **Services** - Call any Home Assistant service
- **Automations** - Manage and trigger automations
- **Scenes** - Activate scenes
- **States** - Read and monitor entity states

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `HASS_HOST` | Home Assistant host/IP | `localhost` |
| `HASS_PORT` | Home Assistant port | `8123` |
| `HASS_TOKEN` | Long-Lived Access Token | (required) |
| `HASS_SSL` | Enable SSL | `false` |
| `MCP_HOST` | MCP server bind address | `0.0.0.0` |
| `MCP_PORT` | MCP server port | `8080` |
| `MCP_DEBUG` | Enable debug logging | `false` |

## Deployment

### Docker

```bash
# Build
docker build -t mcp-homeassistant:latest .

# Run
docker run -p 8080:8080 \
  -e HASS_HOST="192.168.1.100" \
  -e HASS_TOKEN="your-token" \
  mcp-homeassistant:latest
```

### Kubernetes (Helm)

Install using Helm:

```bash
helm install mcp-homeassistant ./chart \
  --set hass.host="192.168.1.100" \
  --set hass.token="your-long-lived-access-token"
```

Or configure values in the Rancher UI using the questions.yaml form.

### Building the Container

```bash
docker build -t registry.infra.wiredquill.com/repo/mcp-homeassistant:latest .
docker push registry.infra.wiredquill.com/repo/mcp-homeassistant:latest
```

Using BuildKit:

```bash
buildctl --addr tcp://10.0.10.120:1234 build \
    --frontend dockerfile.v0 \
    --local context=. \
    --local dockerfile=. \
    --output type=image,name=registry.infra.wiredquill.com/repo/mcp-homeassistant:latest,push=true
```

## Claude Desktop Configuration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mcp-homeassistant": {
      "command": "mcp-proxy",
      "args": ["--transport", "streamablehttp", "http://10.0.10.111:8080/mcp"]
    }
  }
}
```

## License

MIT
