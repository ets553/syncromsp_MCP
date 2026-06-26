# SyncroMSP MCP — Docker install

This package contains a Model Context Protocol (MCP) server that lets Claude
(Desktop or Code) talk to SyncroMSP. You build it as a Docker image once, then
point your MCP client at it.

## Prerequisites

- Docker Desktop (Windows/macOS) or Docker Engine (Linux), running.
- A Syncro API token: in Syncro, go to **Admin → API Tokens** and create one
  with permissions for the endpoints you want to use (customers, tickets,
  assets, invoices, RMM alerts).
- Your Syncro subdomain — the part before `.syncromsp.com` in your login URL.
  E.g. for `https://acme.syncromsp.com`, the subdomain is `acme`.

## 1. Build the image

Unzip this package, open a terminal in the unzipped folder, and run:

```bash
docker build -t syncromsp-mcp:latest .
```

First build takes ~1–2 minutes. The final image is ~200 MB.

## 2. Sanity-check the container

This sends one MCP `initialize` request to the server and prints the reply.
It doesn't need your Syncro credentials — it just confirms the container
boots and speaks MCP.

**Linux / macOS / Git Bash:**

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' | docker run -i --rm syncromsp-mcp:latest
```

**Windows PowerShell:**

```powershell
'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' | docker run -i --rm syncromsp-mcp:latest
```

You should see a single line of JSON back containing `"serverInfo":{"name":"syncromsp",...}`.
If you do, the container works. Move on.

## 3. Wire it into your MCP client

### Claude Desktop

Edit your `claude_desktop_config.json`:

- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

Add (or merge) this block:

```json
{
  "mcpServers": {
    "syncromsp": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "-e", "SYNCRO_SUBDOMAIN",
        "-e", "SYNCRO_API_KEY",
        "syncromsp-mcp:latest"
      ],
      "env": {
        "SYNCRO_SUBDOMAIN": "your-subdomain",
        "SYNCRO_API_KEY": "your-token-here"
      }
    }
  }
}
```

Replace the two values, save, and restart Claude Desktop.

### Claude Code

```bash
claude mcp add syncromsp -- docker run -i --rm \
  -e SYNCRO_SUBDOMAIN=your-subdomain \
  -e SYNCRO_API_KEY=your-token-here \
  syncromsp-mcp:latest
```

## 4. Verify in Claude

Start a new conversation in Claude and ask something like:

> "List my first 5 Syncro customers."

Claude should call the `list_customers` tool. If it does and you get real
data back, you're done.

## What's exposed

The server provides 19 tools across:

- **Customers** — list, get, create, update
- **Contacts** — list, create
- **Tickets** — list, get, create, update, comment
- **Assets** — list, get, create
- **Invoices** — list, get
- **RMM alerts** — list, mute, resolve

`add_ticket_comment` defaults to private/no-email so the model can't
accidentally email a customer. Pass `hidden=false` and `do_not_email=false`
when you actually want a public reply.

## Troubleshooting

**"Cannot connect to the Docker daemon"** — Docker Desktop isn't running. Start it.

**Step 2 returns nothing** — the build didn't include the source. Re-run
`docker build -t syncromsp-mcp:latest .` from the unzipped folder (not a parent
directory) and try again.

**Claude says the server failed to start** — check that `docker` is on your
system PATH. Open a fresh terminal and run `docker --version`. If that works
but Claude still can't find it, restart Claude Desktop after a reboot, or use
the full path to `docker.exe` in the `command` field of the JSON config.

**Authentication errors when calling tools** — the token is wrong, expired, or
lacks permissions for that endpoint. Regenerate it in Syncro and confirm the
permissions match the tools you're calling.

**Updating to a new version** — drop in the new package, rebuild with the same
`docker build` command, and restart Claude. Image rebuilds replace the old one
under the same tag.
