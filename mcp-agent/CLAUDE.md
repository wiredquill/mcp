# MCP Server Agent

This agent creates Model Context Protocol (MCP) servers following wq-fleet standards.

## Standards

- **Base Image**: SUSE BCI Python 3.11 (`registry.suse.com/bci/python:3.11`)
- **Transport**: Streamable HTTP (not SSE)
- **Framework**: FastMCP >= 2.0.0
- **Port**: 8080
- **Endpoint**: `/mcp`

## Project Structure

```
mcp-{name}/
├── CLAUDE.md                    # Optional: project-specific instructions
├── Dockerfile
├── pyproject.toml
├── README.md
├── k8s/
│   └── deployment.yaml
└── mcp_{name}/
    ├── __init__.py
    ├── config.py
    ├── server.py
    └── clients/
        ├── __init__.py
        └── {service}.py
```

## Templates

### Dockerfile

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

### pyproject.toml

```toml
[build-system]
requires = ["setuptools>=68.0.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mcp-{name}"
version = "1.0.0"
description = "MCP server for {Service} with Streamable HTTP transport"
readme = "README.md"
requires-python = ">=3.11"
license = { text = "MIT" }
authors = [
    { name = "{Author}" }
]
keywords = ["mcp", "{name}", "fastmcp"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
]

dependencies = [
    "fastmcp>=2.0.0",
    "httpx>=0.27.0",
    "pydantic>=2.0.0",
    "pydantic-settings>=2.0.0",
    "uvicorn>=0.30.0",
    "starlette>=0.38.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "black>=24.0.0",
    "ruff>=0.3.0",
]

[project.scripts]
mcp-{name} = "mcp_{name}.server:main"

[tool.setuptools.packages.find]
where = ["."]
include = ["mcp_{name}*"]

[tool.black]
line-length = 100
target-version = ['py311']

[tool.ruff]
line-length = 100
target-version = "py311"
```

### mcp_{name}/__init__.py

```python
"""MCP {Service} - Streamable HTTP transport for {Service}."""

__version__ = "1.0.0"
```

### mcp_{name}/config.py

```python
"""Configuration management for MCP {Service}."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class {Service}Settings(BaseSettings):
    """{Service} configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="localhost", alias="{NAME}_HOST")
    port: int = Field(default=8080, alias="{NAME}_PORT")
    api_key: str = Field(default="", alias="{NAME}_API_KEY")
    ssl: bool = Field(default=False, alias="{NAME}_SSL")

    @property
    def base_url(self) -> str:
        protocol = "https" if self.ssl else "http"
        return f"{protocol}://{self.host}:{self.port}"


class ServerSettings(BaseSettings):
    """Server configuration."""

    model_config = SettingsConfigDict(extra="ignore")

    host: str = Field(default="0.0.0.0", alias="MCP_HOST")
    port: int = Field(default=8080, alias="MCP_PORT")
    debug: bool = Field(default=False, alias="MCP_DEBUG")


class Settings:
    """Combined settings."""

    def __init__(self):
        self.{service} = {Service}Settings()
        self.server = ServerSettings()


settings = Settings()
```

### mcp_{name}/clients/__init__.py

```python
"""API clients for MCP {Service}."""

from .{service} import {Service}Client

__all__ = ["{Service}Client"]
```

### mcp_{name}/clients/{service}.py

```python
"""{Service} API client."""

import httpx
from typing import Any, Optional
from ..config import settings


class {Service}Client:
    """Client for {Service} API."""

    def __init__(self):
        self.base_url = settings.{service}.base_url
        self.api_key = settings.{service}.api_key

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
    ) -> Any:
        """Make an API request."""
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

    async def ping(self) -> bool:
        """Check connectivity."""
        try:
            await self._request("GET", "status")
            return True
        except Exception:
            return False

    # Add service-specific methods here
```

### mcp_{name}/server.py

```python
"""MCP {Service} - Streamable HTTP transport for {Service}."""

import json
from typing import Optional
from fastmcp import FastMCP

from .config import settings
from .clients import {Service}Client

# Initialize FastMCP server
mcp = FastMCP("MCP {Service}")

# Initialize client
client = {Service}Client()


@mcp.tool()
async def {name}_ping() -> str:
    """Check connectivity to {Service}."""
    result = await client.ping()
    return json.dumps({"connected": result})


# Add more tools here following this pattern:
# @mcp.tool()
# async def {name}_get_something(param: str) -> str:
#     """Description of what this tool does."""
#     result = await client.get_something(param)
#     return json.dumps(result, indent=2)


def main():
    """Run the MCP server with Streamable HTTP transport."""
    mcp.run(
        transport="streamable-http",
        host=settings.server.host,
        port=settings.server.port,
    )


if __name__ == "__main__":
    main()
```

### k8s/deployment.yaml

```yaml
---
apiVersion: v1
kind: Namespace
metadata:
  name: mcp-{name}
---
apiVersion: v1
kind: Secret
metadata:
  name: mcp-{name}-secrets
  namespace: mcp-{name}
type: Opaque
stringData:
  {NAME}_API_KEY: ""
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: mcp-{name}-config
  namespace: mcp-{name}
data:
  MCP_HOST: "0.0.0.0"
  MCP_PORT: "8080"
  MCP_DEBUG: "false"
  {NAME}_HOST: "{service-ip}"
  {NAME}_PORT: "{service-port}"
  {NAME}_SSL: "false"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mcp-{name}
  namespace: mcp-{name}
  labels:
    app: mcp-{name}
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mcp-{name}
  template:
    metadata:
      labels:
        app: mcp-{name}
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        fsGroup: 1000
      containers:
        - name: mcp-{name}
          image: registry.infra.wiredquill.com/repo/mcp-{name}:latest
          imagePullPolicy: Always
          ports:
            - name: http
              containerPort: 8080
              protocol: TCP
          envFrom:
            - configMapRef:
                name: mcp-{name}-config
            - secretRef:
                name: mcp-{name}-secrets
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              cpu: 500m
              memory: 512Mi
          livenessProbe:
            tcpSocket:
              port: 8080
            initialDelaySeconds: 10
            periodSeconds: 30
            timeoutSeconds: 5
          readinessProbe:
            tcpSocket:
              port: 8080
            initialDelaySeconds: 5
            periodSeconds: 10
            timeoutSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: mcp-{name}
  namespace: mcp-{name}
  labels:
    app: mcp-{name}
spec:
  type: LoadBalancer
  loadBalancerIP: {LOAD_BALANCER_IP}
  ports:
    - port: 8080
      targetPort: 8080
      protocol: TCP
      name: http
  selector:
    app: mcp-{name}
```

## Claude Desktop Configuration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "{name}-mcp": {
      "command": "mcp-proxy",
      "args": ["--transport", "streamablehttp", "http://{LOAD_BALANCER_IP}:8080/mcp"]
    }
  }
}
```

## Build & Deploy

```bash
# Build container
docker build -t registry.infra.wiredquill.com/repo/mcp-{name}:latest .

# Push to registry
docker push registry.infra.wiredquill.com/repo/mcp-{name}:latest

# Deploy to Kubernetes (Fleet will auto-deploy, or manually)
kubectl apply -f k8s/deployment.yaml
```

## Tool Design Guidelines

1. **Return JSON strings**: All tools should return `json.dumps(result, indent=2)`
2. **Accept JSON for complex params**: Use `json.loads()` for list/dict parameters passed as strings
3. **Descriptive docstrings**: Each tool needs a clear docstring - this becomes the tool description
4. **Async by default**: All tool functions should be `async def`
5. **Error handling**: Let exceptions propagate - FastMCP handles them
6. **Naming convention**: Use `{name}_{action}` pattern (e.g., `sonarr_get_series`)

## Placeholder Reference

| Placeholder | Description | Example |
|-------------|-------------|---------|
| `{name}` | Lowercase project name | `media`, `homeassistant` |
| `{Name}` | Title case | `Media`, `Homeassistant` |
| `{NAME}` | Uppercase for env vars | `MEDIA`, `HASS` |
| `{Service}` | Class name | `Sonarr`, `HomeAssistant` |
| `{service}` | Lowercase for attributes | `sonarr`, `hass` |
| `{LOAD_BALANCER_IP}` | MetalLB IP | `10.0.10.107` |
