# SyncroMSP MCP — Install

This is a Model Context Protocol (MCP) server that lets Claude (Desktop or
Code) talk to SyncroMSP. There are two ways to install it.

- **Install A — pull the pre-built image** from GitHub Container Registry.
  Fastest. Requires GitHub access to the private package.
- **Install B — build from source** using the included `Dockerfile`.
  Use this if you don't have access to the registry or want to modify the code.

## Prerequisites (both paths)

- Docker Desktop (Windows/macOS) or Docker Engine (Linux), running.
- A Syncro API token: in Syncro, go to **Admin → API Tokens** and create one
  with permissions for the endpoints you want to use (customers, tickets,
  assets, invoices, RMM alerts).
- Your Syncro subdomain — the part before `.syncromsp.com` in your login URL.
  E.g. for `https://acme.syncromsp.com`, the subdomain is `acme`.

---

## Install A: Pull from GitHub Container Registry

The image is published privately at `ghcr.io/ets553/syncromsp-mcp:latest`.

### 1. Create a GitHub Personal Access Token

You need a token with the `read:packages` scope so Docker can authenticate to GHCR:

1. Go to https://github.com/settings/tokens/new
2. Note: "ghcr pull" (or any name you'll recognize later)
3. Expiration: pick a length you're comfortable with (90 days, 1 year, no expiration)
4. Check **`read:packages`** only — no other scopes needed for pulling
5. Click "Generate token" and copy the `ghp_…` string. **You will not see it again.**

### 2. Log Docker in to GHCR

In a terminal:

```bash
echo YOUR_PAT_HERE | docker login ghcr.io -u your-github-username --password-stdin
```

(Replace `YOUR_PAT_HERE` with the token from step 1 and `your-github-username`
with your GitHub username.) Docker caches the credential so you only do this
once per machine.

### 3. Pull the image

```bash
docker pull ghcr.io/ets553/syncromsp-mcp:latest
```

### 4. Sanity-check it

This sends one MCP `initialize` request and prints the reply. No Syncro
credentials needed at this stage.

**Linux / macOS / Git Bash:**

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' | docker run -i --rm ghcr.io/ets553/syncromsp-mcp:latest
```

**Windows PowerShell:**

```powershell
'{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' | docker run -i --rm ghcr.io/ets553/syncromsp-mcp:latest
```

Expect a JSON line back containing `"serverInfo":{"name":"syncromsp",...}`.

### 5. Wire it into your MCP client → jump to ["Configure your MCP client"](#configure-your-mcp-client) below, using `ghcr.io/ets553/syncromsp-mcp:latest` as the image name.

---

## Install B: Build from source

Use this if you don't have access to the registry, or want to modify the code.

### 1. Build the image

Unzip / `cd` into the project folder, then:

```bash
docker build -t syncromsp-mcp:latest .
```

First build takes ~1–2 minutes. Final image is ~200 MB.

### 2. Sanity-check it

Same one-shot `initialize` test, just with the local tag:

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' | docker run -i --rm syncromsp-mcp:latest
```

### 3. Wire it into your MCP client → ["Configure your MCP client"](#configure-your-mcp-client) below, using `syncromsp-mcp:latest` as the image name.

---

## Configure your MCP client

The only difference between the two install paths is **which image name** you
reference. Substitute accordingly in the snippets below.

| Install path | Image name |
|--------------|------------|
| A (GHCR pull) | `ghcr.io/ets553/syncromsp-mcp:latest` |
| B (Local build) | `syncromsp-mcp:latest` |

### Claude Desktop

Edit `claude_desktop_config.json`:

- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

Add (or merge):

```json
{
  "mcpServers": {
    "syncromsp": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "-e", "SYNCRO_SUBDOMAIN",
        "-e", "SYNCRO_API_KEY",
        "ghcr.io/ets553/syncromsp-mcp:latest"
      ],
      "env": {
        "SYNCRO_SUBDOMAIN": "your-subdomain",
        "SYNCRO_API_KEY": "your-token-here"
      }
    }
  }
}
```

Replace the subdomain and token, save, restart Claude Desktop.

### Claude Code

```bash
claude mcp add syncromsp -- docker run -i --rm \
  -e SYNCRO_SUBDOMAIN=your-subdomain \
  -e SYNCRO_API_KEY=your-token-here \
  ghcr.io/ets553/syncromsp-mcp:latest
```

## Verify in Claude

Start a new conversation and ask:

> "List my first 5 Syncro customers."

Claude should call the `list_customers` tool. Real data back = you're done.

## What's exposed

19 tools across:

- **Customers** — list, get, create, update
- **Contacts** — list, create
- **Tickets** — list, get, create, update, comment
- **Assets** — list, get, create
- **Invoices** — list, get
- **RMM alerts** — list, mute, resolve

`add_ticket_comment` defaults to private/no-email so the model can't
accidentally email a customer. Pass `hidden=false` and `do_not_email=false`
when you actually want a public reply.

## Updating

**Install A (registry):** the latest image is rebuilt automatically on every
push to `main`. To grab it on a machine: `docker pull ghcr.io/ets553/syncromsp-mcp:latest`,
then restart Claude.

**Install B (local build):** drop in the new source, re-run `docker build`,
restart Claude. The same `:latest` tag gets overwritten.

## Troubleshooting

**"Cannot connect to the Docker daemon"** — Docker Desktop isn't running. Start it.

**`docker pull` returns "unauthorized" or "denied"** — your `docker login` to
ghcr.io expired, or the PAT lacks `read:packages` scope. Re-run the login step
in Install A.

**Local build sanity-check returns nothing** — the build didn't include the
source. Re-run `docker build -t syncromsp-mcp:latest .` from the project
folder (not a parent directory).

**Claude says the server failed to start** — check that `docker` is on your
system PATH. Open a fresh terminal and run `docker --version`. If that works
but Claude still can't find it, restart Claude Desktop after a reboot, or use
the full path to `docker.exe` in the `command` field of the JSON config.

**Authentication errors when calling tools** — the Syncro token is wrong,
expired, or lacks permissions for that endpoint. Regenerate it in Syncro and
confirm the permissions match the tools you're calling.
