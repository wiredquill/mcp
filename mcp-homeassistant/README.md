# MCP Home Assistant

MCP (Model Context Protocol) server providing Claude Desktop access to Home Assistant.

## Supported Features

- **Entities** - Control lights, switches, sensors, and other devices
- **Services** - Call any Home Assistant service
- **Automations** - Manage and trigger automations
- **Scenes** - Activate scenes
- **States** - Read and monitor entity states

## Building

Build and push the Docker image:

```bash
docker build -t registry.infra.wiredquill.com/repo/mcp-homeassistant:latest ./mcp-homeassistant
docker push registry.infra.wiredquill.com/repo/mcp-homeassistant:latest
```


```bash
buildctl --addr tcp://10.0.10.120:1234 build \
    --frontend dockerfile.v0 \
    --local context=. \
    --local dockerfile=. \
    --output type=image,name=registry.infra.wiredquill.com/repo/mcp-homeassistant:latest,push=true
```



## Deploying

Apply the Kubernetes deployment:

```bash
kubectl --kubeconfig ~/.kube/wq-prod.yaml apply -f mcp-homeassistant/k8s/deployment.yaml
kubectl --kubeconfig ~/.kube/wq-prod.yaml rollout restart deployment/mcp-homeassistant -n mcp-homeassistant
```

## Configuration

Set API keys and endpoints in `k8s/deployment.yaml`:

- `HASS_TOKEN` - Home Assistant Long-Lived Access Token (Profile -> Long-Lived Access Tokens)
- `HASS_HOST` - Home Assistant host/IP
- `HASS_PORT` - Home Assistant port (default: 8123)
- `HASS_SSL` - Enable SSL (true/false)

## Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mcp-homeassistant": {
      "url": "http://10.0.10.111:8080/sse"
    }
  }
}
```

## n8n MCP Connection

Configure an MCP Client node with:

- **SSE URL**: `http://10.0.10.111:8080/sse`
- **Messages URL**: `http://10.0.10.111:8080/messages/`
