# syntax=docker/dockerfile:1.7
FROM python:3.12-slim

# PYTHONUNBUFFERED is the load-bearing one for MCP: stdout is the JSON-RPC
# channel, and Python's default line buffering when stdout isn't a TTY can
# stall responses until a buffer flushes. Unbuffered = messages go out
# immediately, which is what the MCP client expects.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install .

# Run as a non-root user. The container has no need to write anywhere; this
# is just baseline hardening.
RUN adduser --system --no-create-home mcp
USER mcp

# ENTRYPOINT, not CMD: ENTRYPOINT is the command, CMD is default arguments
# to it. Using ENTRYPOINT means flags passed to `docker run` get appended as
# args rather than replacing the command — safer default.
ENTRYPOINT ["python", "-m", "syncromsp_mcp"]
