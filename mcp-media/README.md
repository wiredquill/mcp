# MCP Media

MCP server for media automation services with Streamable HTTP transport.

## Supported Services

- **Sonarr** - TV series management
- **Radarr** - Movie management
- **Plex** - Media server
- **Trailarr** - Trailer management

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SONARR_HOST` | Sonarr server hostname | `localhost` |
| `SONARR_PORT` | Sonarr server port | `8989` |
| `SONARR_API_KEY` | Sonarr API key | (required) |
| `SONARR_SSL` | Use HTTPS for Sonarr | `false` |
| `RADARR_HOST` | Radarr server hostname | `localhost` |
| `RADARR_PORT` | Radarr server port | `7878` |
| `RADARR_API_KEY` | Radarr API key | (required) |
| `RADARR_SSL` | Use HTTPS for Radarr | `false` |
| `PLEX_HOST` | Plex server hostname | `localhost` |
| `PLEX_PORT` | Plex server port | `32400` |
| `PLEX_TOKEN` | Plex authentication token | (required) |
| `PLEX_SSL` | Use HTTPS for Plex | `false` |
| `TRAILARR_HOST` | Trailarr server hostname | `localhost` |
| `TRAILARR_PORT` | Trailarr server port | `7889` |
| `TRAILARR_API_KEY` | Trailarr API key | (required) |
| `TRAILARR_SSL` | Use HTTPS for Trailarr | `false` |
| `MCP_HOST` | MCP server bind address | `0.0.0.0` |
| `MCP_PORT` | MCP server port | `8080` |
| `MCP_DEBUG` | Enable debug logging | `false` |

## Deployment

### Docker

```bash
# Build
docker build -t mcp-media:latest .

# Run
docker run -p 8080:8080 \
  -e SONARR_HOST="192.168.1.100" \
  -e SONARR_API_KEY="your-sonarr-key" \
  -e RADARR_HOST="192.168.1.100" \
  -e RADARR_API_KEY="your-radarr-key" \
  -e PLEX_HOST="192.168.1.100" \
  -e PLEX_TOKEN="your-plex-token" \
  mcp-media:latest
```

### Kubernetes (Helm)

Install using Helm:

```bash
helm install mcp-media ./chart \
  --set sonarr.host="192.168.1.100" \
  --set sonarr.apiKey="your-sonarr-key" \
  --set radarr.host="192.168.1.100" \
  --set radarr.apiKey="your-radarr-key" \
  --set plex.host="192.168.1.100" \
  --set plex.token="your-plex-token"
```

Or configure values in the Rancher UI using the questions.yaml form.

### Building the Container

```bash
docker build -t registry.infra.wiredquill.com/repo/mcp-media:latest .
docker push registry.infra.wiredquill.com/repo/mcp-media:latest
```

Using BuildKit:

```bash
buildctl --addr tcp://10.0.10.120:1234 build \
    --frontend dockerfile.v0 \
    --local context=. \
    --local dockerfile=. \
    --output type=image,name=registry.infra.wiredquill.com/repo/mcp-media:latest,push=true
```

## Claude Desktop Configuration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mcp-media": {
      "command": "mcp-proxy",
      "args": ["--transport", "streamablehttp", "http://10.0.10.107:8080/mcp"]
    }
  }
}
```

## License

MIT
