# VPN Status

A read-only command-line tool, Python library, and [Model Context Protocol](https://modelcontextprotocol.io/) server for [VPN Detector](https://github.com/Devansh7006/VPN-detector). Each check reads the local operating system and returns **Connected** or **Not connected**. No API key or external IP lookup is required.

[Detection rules](docs/DETECTION.md) · [AI prompts](docs/PROMPTS.md) · [Agent skill](skills/vpn-status/SKILL.md) · [Testing](docs/TESTING.md)

## Install and check

Use Python 3.10 or newer. Run these commands **inside the `vpn-mcp` folder**, next to `pyproject.toml`.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\vpn-status.exe
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/vpn-status
```

Both successful statuses exit with code 0. Read the line printed to standard output to distinguish them. If basic inspection fails, the command prints `VPN status unavailable` to standard error and exits with code 2.

## Connect an AI assistant

The MCP server runs on the machine whose network you want to check. A server inside a container, VM, WSL session, or cloud workspace sees that environment’s network.

1. Generate client configuration using the Python environment where you installed the package. Run `.venv/bin/python config.py --save-local` on macOS or Linux, or `.\.venv\Scripts\python.exe config.py --save-local` in PowerShell. From the parent repository directory, use `vpn-mcp/config.py` as the script path.
2. Choose the matching file from the virtual environment. Merge its contents with your existing configuration. Keep both files private because they include local paths.
3. Restart your client. Confirm it lists `check_vpn_status`, then ask it to check this device once.

| Client | Generated file | Where to use it |
| --- | --- | --- |
| Local Codex | `vpn-status-codex.toml` | Add the server section to `~/.codex/config.toml`. |
| Clients that accept `mcpServers` | `vpn-status-mcp.json` | Add the `vpn-status` entry to the client’s existing `mcpServers` object. |

If your client already has `vpn-status-mcp` on its executable search path, omit `--save-local` to print portable examples. The client starts the server over standard input and output (stdio). Running `vpn-status-mcp` manually waits for a client. Use `vpn-status` for a terminal check.

### Request workflow

```mermaid
sequenceDiagram
    actor User
    participant Client as Local AI client
    participant MCP as VPN Status server
    participant OS as Operating system
    User->>Client: Check this device once
    Client->>MCP: check_vpn_status()
    MCP->>OS: Read interfaces, profiles and routes
    OS-->>MCP: Local network state
    alt Successful inspection
        MCP-->>Client: Connected or Not connected
        Client-->>User: Display the label
    else Inspection failed
        MCP-->>Client: Tool error
        Client-->>User: VPN status unavailable
    end
```

The tool takes no arguments. Addresses, device names, and routes stay out of the response. The AI client may retain or forward the label according to its own settings. For local-only output, use the CLI or Python library directly.

### Optional prompts and skill

Clients supporting MCP prompts can discover `check_local_vpn` and `review_vpn_integration`. The [prompt library](docs/PROMPTS.md) includes instructions for individual assistants.

To give a coding assistant integration instructions, copy the entire [vpn-status skill](skills/vpn-status/), including its references, to `.agents/skills/vpn-status/` for Codex or `.claude/skills/vpn-status/` for Claude Code in the target project. The skill explains when to call the tool. It requires a separate server installation for live checks.

## Application integration

- **Python** — Call [`check_vpn_status()`](examples/local.py) on demand in a worker. Handle `StatusUnavailable` separately.
- **Node.js or Electron** — Use [the Node bridge](node/status.mjs) in the main process with a trusted absolute path to the installed CLI. Handle a rejected promise as unavailable.
- **Website visitors** — The optional [visitor helper](examples/visitor.py) estimates whether a trusted public client address is listed in a local GeoIP2 Anonymous IP database. Install with `python -m pip install ".[visitor]"` in an activated environment. Supply a licensed database updated within 30 days. Keep the path fixed, use trusted proxy configuration, and label the result **VPN estimate**. The database is sold separately.

[Integration guidance](skills/vpn-status/references/integration.md) · [MIT license](LICENSE)
