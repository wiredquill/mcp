# MCP Apple TV

MCP server for Apple TV that retrieves currently playing media information using [pyatv](https://pyatv.dev/). Designed for tracking watched movies and TV shows.

## Features

- **Scan for Apple TV devices** on your network
- **Get currently playing** media with full metadata:
  - Title, artist, album, genre
  - Series name, season number, episode number (for TV shows)
  - Media type, playback state
  - Duration and position
  - App information
- **Dedicated tools** for checking if watching a movie or TV show
- **List installed apps** on your Apple TV

## MCP Tools

| Tool | Description |
|------|-------------|
| `appletv_ping` | Check connectivity to Apple TV |
| `appletv_scan` | Scan network for Apple TV devices |
| `appletv_get_playing` | Get all currently playing metadata |
| `appletv_get_device_info` | Get Apple TV device information |
| `appletv_get_apps` | List installed apps |
| `appletv_is_watching_movie` | Check if watching a movie |
| `appletv_is_watching_tv_show` | Check if watching a TV show episode |

## Setup

### 1. Pairing (Required for full metadata)

Before deploying, you need to pair with your Apple TV to get credentials:

```bash
# Install pyatv locally
pip install pyatv

# Run the pairing wizard
atvremote wizard
```

Follow the prompts to pair with your Apple TV. This will generate credentials for MRP, AirPlay, and Companion protocols.

### 2. Configuration

Update `k8s/deployment.yaml` with your Apple TV details:

```yaml
# In the ConfigMap - specify your Apple TV
APPLETV_HOST: "192.168.1.100"  # IP address of your Apple TV

# In the Secret - add credentials from pairing
APPLETV_MRP_CREDENTIALS: "your-mrp-credentials"
APPLETV_AIRPLAY_CREDENTIALS: "your-airplay-credentials"
APPLETV_COMPANION_CREDENTIALS: "your-companion-credentials"
```

### 3. Build & Deploy

```bash
# Build container
docker build -t registry.infra.wiredquill.com/repo/mcp-appletv:latest .

# Push to registry
docker push registry.infra.wiredquill.com/repo/mcp-appletv:latest

# Deploy to Kubernetes
kubectl apply -f k8s/deployment.yaml
```

## Claude Desktop Configuration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "appletv-mcp": {
      "command": "mcp-proxy",
      "args": ["--transport", "streamablehttp", "http://YOUR_LOAD_BALANCER_IP:8080/mcp"]
    }
  }
}
```

## Example Usage

Ask Claude:
- "What's currently playing on my Apple TV?"
- "Am I watching a movie or TV show right now?"
- "Log what I'm watching to my watch list"
- "Scan for Apple TV devices on my network"

## Integration with Watcharr

This MCP can be combined with Watcharr for automatic watch tracking:

1. Use `appletv_is_watching_movie` or `appletv_is_watching_tv_show` to detect content
2. Use the title/series information to search in Watcharr
3. Mark the content as watched

## Protocol Notes

- **MRP Protocol**: Required for full TV show metadata (series_name, season_number, episode_number)
- Modern Apple TVs (4th gen and later) support MRP
- Older devices (Apple TV 3) use DMAP which has limited metadata support

## Troubleshooting

### Can't discover Apple TV
- Ensure the MCP server is on the same network/VLAN as your Apple TV
- Try setting `APPLETV_HOST` to the IP address directly
- May need `hostNetwork: true` in Kubernetes for mDNS discovery

### Missing TV show metadata
- Ensure you're paired using MRP protocol
- The streaming app must provide the metadata (some apps don't)
- Check that `APPLETV_MRP_CREDENTIALS` is set correctly
