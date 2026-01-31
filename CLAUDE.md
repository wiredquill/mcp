# MCP Server Development Standards

This repository contains Model Context Protocol (MCP) servers developed by SUSE for deployment on Rancher Kubernetes clusters.

## Repository Overview

Each MCP server is a standalone project that provides AI assistants with tools to interact with external services. All servers follow SUSE standards and are designed for easy deployment via:

- **Rancher UI** (with `questions.yaml` for configuration)
- **Rancher Fleet** (GitOps-based deployment)
- **Helm Charts** (standard Kubernetes packaging)
- **MCP Registry** (SUSE AI integration)

## Standards Summary

| Requirement | Standard |
|-------------|----------|
| Base Image | `registry.suse.com/bci/python:3.11` |
| Framework | FastMCP >= 2.0.0 |
| Transport | Streamable HTTP |
| Port | 8080 |
| Endpoint | `/mcp` |
| Package Manager | `zypper` (NOT apt) |
| User Creation | Group first, then user |
| Python Executable | `python3` (NOT python) |

---

## Project Structure

Each MCP server MUST follow this structure:

```
mcp-{name}/
├── CLAUDE.md                    # Optional: project-specific instructions
├── Dockerfile                   # SUSE BCI Python 3.11 base
├── pyproject.toml              # Python package definition
├── README.md                   # Documentation
├── mcp_{name}/                 # Python package (underscores)
│   ├── __init__.py
│   ├── config.py               # Pydantic settings
│   ├── server.py               # FastMCP server & tools
│   └── clients/
│       ├── __init__.py
│       └── {service}.py        # API client
└── chart/                      # Helm chart
    ├── Chart.yaml
    ├── values.yaml
    ├── questions.yaml          # Rancher UI configuration
    └── templates/
        ├── _helpers.tpl
        ├── configmap.yaml
        ├── secret.yaml
        ├── deployment.yaml
        └── service.yaml
```

### Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Directory | `mcp-{name}` (hyphens) | `mcp-hue` |
| Python Package | `mcp_{name}` (underscores) | `mcp_hue` |
| Namespace | `mcp-{name}` | `mcp-hue` |
| Docker Image | `mcp-{name}` | `mcp-hue:latest` |
| Helm Chart | `mcp-{name}` | `mcp-hue` |
| Tool Names | `{name}_{action}` | `hue_get_lights` |
| Env Vars (Service) | `{NAME}_*` (uppercase) | `HUE_HOST`, `HUE_API_KEY` |
| Env Vars (MCP) | `MCP_*` | `MCP_HOST`, `MCP_PORT` |

---

## SUSE BCI Requirements

**CRITICAL: This repository uses SUSE Base Container Images (BCI). All system commands MUST be SUSE/openSUSE compatible.**

### Package Management

```dockerfile
# CORRECT: Use zypper
RUN zypper refresh && \
    zypper install -y --no-recommends gcc python311-devel && \
    zypper clean -a

# WRONG: Never use apt
RUN apt update && apt install -y python3-dev  # FAILS
```

### User Creation

```dockerfile
# CORRECT: Create group first, then user (SUSE requirement)
RUN groupadd -g 1000 appuser && \
    useradd -m -u 1000 -g appuser appuser && \
    chown -R appuser:appuser /app

# WRONG: SUSE doesn't auto-create groups
RUN useradd -m appuser  # FAILS: group doesn't exist
```

### Python Executable

```dockerfile
# CORRECT: Use python3
CMD ["python3", "-m", "mcp_hue.server"]

# WRONG: python not available by default
CMD ["python", "-m", "mcp_hue.server"]  # FAILS
```

---

## Dockerfile Template

```dockerfile
FROM registry.suse.com/bci/python:3.11

LABEL maintainer="mcp-{name}"
LABEL description="MCP server for {Service} with Streamable HTTP transport"

WORKDIR /app

COPY pyproject.toml .
COPY mcp_{name}/ ./mcp_{name}/

RUN pip install --no-cache-dir .

RUN groupadd -g 1000 appuser && \
    useradd -m -u 1000 -g appuser appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8080

ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8080
ENV MCP_DEBUG=false

CMD ["mcp-{name}"]
```

---

## Tool Design Guidelines

1. **Return JSON strings**: All tools return `json.dumps(result, indent=2)`
2. **Async by default**: All tool functions are `async def`
3. **Descriptive docstrings**: Each tool needs a clear docstring (becomes tool description)
4. **Naming convention**: Use `{name}_{action}` pattern (e.g., `hue_get_lights`)
5. **Error handling**: Let exceptions propagate - FastMCP handles them
6. **Input validation**: Validate inputs and return error JSON for invalid values

---

## Resources

- [MCP Specification](https://modelcontextprotocol.io/)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [SUSE BCI Registry](https://registry.suse.com/)
- [SUSE BCI Documentation](https://documentation.suse.com/container/)
- [Rancher Fleet Documentation](https://fleet.rancher.io/)
- [Helm Chart Best Practices](https://helm.sh/docs/chart_best_practices/)
