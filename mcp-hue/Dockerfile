FROM registry.suse.com/bci/python:3.11

LABEL maintainer="mcp-hue"
LABEL description="MCP server for Philips Hue with Streamable HTTP transport"

# Set working directory
WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY mcp_hue/ ./mcp_hue/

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

# Run the MCP server
CMD ["mcp-hue"]
