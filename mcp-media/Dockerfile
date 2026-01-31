FROM registry.suse.com/bci/python:3.11

LABEL maintainer="mcp-media"
LABEL description="MCP server for Sonarr, Radarr, Plex, and Trailarr with Streamable HTTP transport"

# Set working directory
WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY mcp_media/ ./mcp_media/

# Install the package
RUN pip install --no-cache-dir .

# Create non-root user for security
RUN groupadd -g 1000 appuser && \
    useradd -m -u 1000 -g appuser appuser && \
    chown -R appuser:appuser /app

USER appuser

# Expose Streamable HTTP port
EXPOSE 8080

# Set default environment variables
ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8080
ENV MCP_DEBUG=false

# Health check - use TCP since FastMCP doesn't expose /health
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import socket; s=socket.socket(); s.connect(('localhost',8080)); s.close()" || exit 1

# Run the MCP server
CMD ["mcp-media"]
