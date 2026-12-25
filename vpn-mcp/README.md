# VPN Status · 0.3.0

A read-only add-on for VPN-Detector. Ask once and see **Connected** or **Not connected**. It never blocks, changes login behavior, configures a VPN or sends an IP to a lookup service. The local check works offline after installation.

**Check the device running the program.** A cloud assistant, container, VM or WSL instance sees its own environment. For a laptop check, install and run on that laptop. A website visitor estimate is a separate optional feature.

## 1. Install and check

Unzip, open a terminal in the folder containing pyproject.toml, and use Python 3.10 or newer. The first installation downloads Python dependencies. No API key or administrator privileges are required.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\vpn-status.exe
.\.venv\Scripts\python.exe config.py
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/vpn-status
.venv/bin/python config.py
```

The status command prints one line. Both successful answers exit with code 0. If basic inspection fails, the command exits with code 2 and prints “VPN status unavailable” on stderr. Never convert an error into “Not connected”.

## 2. Connect your assistant

1. The last command prints path-free snippets for clients that can find vpn-status-mcp on PATH. Append `--save-local` for private snippets containing the absolute path. They are created as vpn-status-mcp.json and vpn-status-codex.toml in the virtual environment. Never share the private snippets.
2. For local Codex, merge the TOML section into ~/.codex/config.toml. For a client accepting mcpServers JSON, merge the JSON entry into its existing server configuration. Use just the matching snippet. Keep the virtual environment in place.
3. For Codex project skills, copy the whole skills/vpn-status folder to .agents/skills/vpn-status inside your project. For Claude Code use .claude/skills/vpn-status. The Markdown skill explains usage. The installed executable does the check.
4. Reload your client. Ask **“Use vpn-status to check this device once.”** The server has one read-only stdio tool, check_vpn_status, with no arguments. Running vpn-status-mcp by itself waits for a client. Clients with prompt support also offer check_local_vpn and review_vpn_integration. See [prompts by assistant](docs/PROMPTS.md).

The MCP client may send the returned label to its model under its own privacy settings. No adapter list, IP, provider or route is included in the tool response.

## 3. Use it in an app

- **Local Python** · See [examples/local.py](examples/local.py). Call check_vpn_status() on demand, off the UI thread.
- **Desktop Node or Electron** · See [node/status.mjs](node/status.mjs). Pass the installed executable's absolute path from trusted configuration. Requires Python and this package on that device.
- **Website** · See [examples/visitor.py](examples/visitor.py). Install with `python -m pip install ".[visitor]"` inside the environment. Supply a licensed GeoIP2 Anonymous IP MMDB file updated within 30 days and the trusted public client IP. The database is not bundled and may cost money. The module performs a local lookup, never a remote API call. Use a fixed database path and your framework's trusted client-address handling. Avoid shared caching. Do not trust raw forwarding headers. Show the two labels under “VPN estimate”. Never substitute the server's local status.

[Ready-to-use prompts](docs/PROMPTS.md) · [Rules, sources and limitations](docs/DETECTION.md) · [Testing and release notes](docs/TESTING.md)

## What the two labels mean

Connected means the OS reported a VPN or the local evidence suggests an active tunnel. This includes split tunnels and mesh connections, which may carry only some traffic. Not connected means no qualifying signal was found. It cannot prove that all traffic is direct. The optional website estimate means the visitor IP is or is not listed as an anonymous VPN at lookup time.

This folder is a standalone distribution. The dashboard now uses this same status function. Legacy diagnostic routes have been removed. MIT licensed.
