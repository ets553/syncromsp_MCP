"""Entry point for `python -m syncromsp_mcp` and the `syncromsp-mcp` script."""

from .server import mcp


def main() -> None:
    # FastMCP defaults to stdio transport, which is what MCP clients
    # (Claude Desktop, Claude Code, etc.) expect when launching a local server.
    mcp.run()


if __name__ == "__main__":
    main()
