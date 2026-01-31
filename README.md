# SUSE MCP Servers

Model Context Protocol (MCP) servers for AI assistant integrations, built on SUSE BCI and designed for deployment on Rancher Kubernetes clusters.

## Overview

This repository contains production-ready MCP servers that enable AI assistants (like Claude) to interact with various services. All servers follow SUSE standards and support multiple deployment options:

- **Rancher UI** - Install via Apps & Marketplace with visual configuration
- **Helm CLI** - Standard Helm chart installation
- **Rancher Fleet** - GitOps-based automated deployment
- **Docker** - Standalone container deployment
- **MCP Registry** - SUSE AI integration

## Available MCP Servers

| Server | Description | Status |
|--------|-------------|--------|
| [mcp-hue](./mcp-hue) | Philips Hue smart lighting control | Ready |
| [mcp-homeassistant](./mcp-homeassistant) | Home Assistant home automation | Ready |
| [mcp-appletv](./mcp-appletv) | Apple TV remote control | Ready |
| [mcp-media](./mcp-media) | Media stack (Sonarr, Radarr, etc.) | Ready |

## Quick Start

### Option 1: Add Helm Repository to Rancher UI

1. In Rancher, go to **Apps & Marketplace** → **Repositories** → **Create**
2. Enter:
   - **Name**: `suse-mcp`
   - **Target**: `http(s) URL`
   - **Index URL**: `https://wiredquill.github.io/mcp/`
3. Click **Create**
4. Go to **Charts**, select an MCP server, and install with the visual configuration

### Option 2: Helm CLI

```bash
# Add the Helm repository
helm repo add suse-mcp https://wiredquill.github.io/mcp/
helm repo update

# Search available charts
helm search repo suse-mcp

# Install a chart
helm install mcp-hue suse-mcp/mcp-hue \
  --set hue.host="192.168.1.100" \
  --set hue.apiKey="your-api-key"
```

### Option 3: Install from Source

```bash
# Clone the repository
git clone https://github.com/wiredquill/mcp.git
cd mcp

# Install from local chart
helm install mcp-hue ./mcp-hue/chart \
  --set hue.host="192.168.1.100" \
  --set hue.apiKey="your-api-key"
```

### Option 4: Rancher Fleet (GitOps)

Apply the Fleet configuration to automatically deploy MCP servers:

```bash
kubectl apply -f fleet.yaml
```

## Standards

All MCP servers in this repository follow these standards:

| Requirement | Standard |
|-------------|----------|
| Base Image | `registry.suse.com/bci/python:3.11` |
| Framework | FastMCP >= 2.0.0 |
| Transport | Streamable HTTP |
| Port | 8080 |
| Endpoint | `/mcp` |

See [CLAUDE.md](./CLAUDE.md) for complete development guidelines.

## CI/CD

This repository includes GitHub Actions workflows:

| Workflow | Trigger | Description |
|----------|---------|-------------|
| `helm-release.yaml` | Push to main | Packages charts and publishes to GitHub Pages |
| `docker-build.yaml` | Push to main | Builds and pushes Docker images |

Charts are automatically published to: `https://wiredquill.github.io/mcp/`

## License

MIT

## Maintainer

SUSE - https://www.suse.com
