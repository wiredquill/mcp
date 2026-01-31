FROM registry.suse.com/bci/python:3.11

LABEL maintainer="mcp-appletv"
LABEL description="MCP server for Apple TV with Streamable HTTP transport"

WORKDIR /app

COPY pyproject.toml .
COPY mcp_appletv/ ./mcp_appletv/

RUN pip install --no-cache-dir .

RUN groupadd -g 1000 appuser && \
    useradd -m -u 1000 -g appuser appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8080

ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8080
ENV MCP_DEBUG=false

CMD ["mcp-appletv"]
