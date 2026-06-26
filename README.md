# syncromsp_MCP

A [Model Context Protocol](https://modelcontextprotocol.io) server that exposes the
[SyncroMSP](https://syncromsp.com) REST API as tools an LLM can call.

## Install

The recommended path is Docker. See [INSTALL.md](INSTALL.md) for the full
walkthrough — it covers both pulling the pre-built image from
`ghcr.io/ets553/syncromsp-mcp` (private; requires GitHub access) and
building from source.

A bare Python install is also fine for development — see "Python install"
at the bottom of this file.

## What's exposed

| Area | Tools |
|------|-------|
| Customers | `list_customers`, `get_customer`, `create_customer`, `update_customer` |
| Contacts | `list_contacts`, `create_contact` |
| Tickets | `list_tickets`, `get_ticket`, `create_ticket`, `update_ticket`, `add_ticket_comment` |
| Assets | `list_assets`, `get_asset`, `create_asset` |
| Invoices | `list_invoices`, `get_invoice` |
| RMM alerts | `list_rmm_alerts`, `mute_rmm_alert`, `resolve_rmm_alert` |

## Python install

For development without Docker. Requires Python 3.10+.

```bash
pip install -e .
```

Set credentials (or copy `.env.example` to `.env` and load it however you prefer):

```bash
export SYNCRO_SUBDOMAIN=acme         # https://acme.syncromsp.com
export SYNCRO_API_KEY=your-token     # Admin → API Tokens in Syncro
```

The token must have permissions for the endpoints you intend to call.

## Running

Standalone (stdio transport):

```bash
syncromsp-mcp
# or
python -m syncromsp_mcp
```

### Claude Desktop / Claude Code

Add to your MCP config (e.g. `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "syncromsp": {
      "command": "syncromsp-mcp",
      "env": {
        "SYNCRO_SUBDOMAIN": "acme",
        "SYNCRO_API_KEY": "your-token"
      }
    }
  }
}
```

## Notes

- `add_ticket_comment` defaults to `hidden=True` and `do_not_email=True` so an LLM
  can't accidentally email a customer. Pass both as `False` for a public reply.
- All list tools accept `page` and `per_page` and pass query filters straight
  through to Syncro.
- API errors are returned as `{"error": ..., "status": ..., "payload": ...}` so the
  model can read and react instead of the call hard-failing.
