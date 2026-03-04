FROM registry.suse.com/bci/python:3.11

LABEL maintainer="mcp-govee"
LABEL description="MCP server for Govee torch light with Streamable HTTP transport"

WORKDIR /app

COPY pyproject.toml .
COPY mcp_govee/ ./mcp_govee/

RUN pip install --no-cache-dir .

RUN groupadd -g 1000 appuser && \
    useradd -m -u 1000 -g appuser appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8080

ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8080
ENV MCP_DEBUG=false

CMD ["mcp-govee"]
