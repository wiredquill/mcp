# MCP Media

MCP (Model Context Protocol) server providing Claude Desktop access to media automation services.

## Supported Services

- **Sonarr** - TV series management
- **Radarr** - Movie management
- **Plex** - Media server
- **Trailarr** - Trailer management

## Building

Build and push the Docker image:

```bash
docker build -t registry.infra.wiredquill.com/repo/mcp-media:latest ./mcp-media
docker push registry.infra.wiredquill.com/repo/mcp-media:latest
```

```bash
buildctl --addr tcp://10.0.10.120:1234 build \
    --frontend dockerfile.v0 \
    --local context=. \
    --local dockerfile=. \
    --output type=image,name=registry.infra.wiredquill.com/repo/mcp-media:latest,push=true
```

## Deploying

Apply the Kubernetes deployment:

```bash
kubectl --kubeconfig ~/.kube/wq-prod.yaml apply -f mcp-media/k8s/deployment.yaml
kubectl --kubeconfig ~/.kube/wq-prod.yaml rollout restart deployment/mcp-media -n mcp-media
```

## Configuration

Set API keys and endpoints in `k8s/deployment.yaml`:

- `SONARR_API_KEY`, `SONARR_HOST`, `SONARR_PORT`
- `RADARR_API_KEY`, `RADARR_HOST`, `RADARR_PORT`
- `PLEX_TOKEN`, `PLEX_HOST`, `PLEX_PORT`
- `TRAILARR_API_KEY`, `TRAILARR_HOST`, `TRAILARR_PORT`

## Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mcp-media": {
      "url": "http://10.0.10.107:8080/sse"
    }
  }
}
```

## n8n MCP Connection

Configure an MCP Client node with:

- **SSE URL**: `http://10.0.10.107:8080/sse`
- **Messages URL**: `http://10.0.10.107:8080/messages/`
