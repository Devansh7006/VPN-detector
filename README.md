# VPN Detector

Check whether the current device appears to have an active VPN tunnel. Run a one-line check from a terminal, add a status label to a desktop app, or ask a coding assistant through the Model Context Protocol (MCP).

**[AI prompts](vpn-mcp/docs/PROMPTS.md) · [Privacy](PRIVACY.md) · [Quick start](#quick-start) · [Assistant setup](#connect-an-ai-assistant) · [Detection rules](#how-local-detection-works) · [App integration](#integrate-the-status-label) · [Dashboard](#network-dashboard) · [Tests](#verification)**

## Choose the right check

| What you want to know | Use | What it measures |
| --- | --- | --- |
| Is a VPN connected on this device? | [VPN Status 0.3.0](vpn-mcp/) via CLI, Python, Node or MCP | Local OS profiles, interfaces and routes |
| Can I check from a browser? | [Dashboard or extension](#network-dashboard) | The same local check on the computer running FastAPI |
| Is a website visitor's public IP associated with a VPN? | [Optional visitor estimate](#website-visitors) | A lookup in your own GeoIP2 Anonymous IP database |

> **Which device gets checked?** The local detector sees the machine running the process. A cloud assistant, container, WSL session or remote server may have a different network from your laptop. Run the detector on the device whose status you want to display.

## Quick start

Use Python 3.10 or newer. Download the source ZIP or clone the repository and open the folder containing `run.py`. The first install downloads dependencies. Status checks run locally after installation.

For the [browser dashboard](#network-dashboard), install the dashboard dependencies. For the CLI and MCP, follow the quick start below. The two installations can share a virtual environment.

Run the commands for your platform from the repository root.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install ./vpn-mcp
.\.venv\Scripts\vpn-status.exe
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install ./vpn-mcp
.venv/bin/vpn-status
```

| Output | Meaning | CLI behavior |
| --- | --- | --- |
| `Connected` | The OS reports an active VPN, or an interface meets the tunnel rules below. | Standard output, exit 0 |
| `Not connected` | The available checks found no qualifying tunnel. | Standard output, exit 0 |
| `VPN status unavailable` | The detector could not complete basic inspection reliably. | Standard error, exit 2 |

The exit code tells you whether the check succeeded. Read the output to distinguish the two successful results. Each invocation takes one snapshot. It never blocks access, changes authentication, modifies routes or connects to a VPN.

## Connect an AI assistant

The **MCP server** runs the local check. The **agent skill** teaches a coding assistant when to call it and how to add the same label to an application.

1. **Generate configuration.** Run `.venv/bin/python vpn-mcp/config.py` on macOS or Linux, or `.\.venv\Scripts\python.exe vpn-mcp\config.py` in PowerShell. The script prints path-free examples for clients that can find `vpn-status-mcp` on PATH. For a GUI client that needs an absolute path, add `--save-local` to create `vpn-status-mcp.json` and `vpn-status-codex.toml` inside the virtual environment. Keep those private snippets on this machine.
2. **Register the server.** Merge the TOML section into `~/.codex/config.toml` for local Codex, or use the JSON entry for clients supporting `mcpServers`. Keep the virtual environment in place. The client starts `vpn-status-mcp` over standard input and output.
3. **Install the optional skill.** Copy the entire [vpn-status folder](vpn-mcp/skills/vpn-status/), including its references, into your target project's `.agents/skills/vpn-status/` for Codex or `.claude/skills/vpn-status/` for Claude Code.
4. **Reload the client** and confirm it lists one tool, `check_vpn_status`. It accepts no arguments. Clients supporting MCP prompts can discover `check_local_vpn` and `review_vpn_integration`. The [copyable prompt library](vpn-mcp/docs/PROMPTS.md) covers ChatGPT, Codex, Claude Desktop, Claude Code, Cursor, Gemini CLI, Copilot, Windsurf and Antigravity. A hosted assistant needs a supported connection to the intended device.

> Use vpn-status to check this device once. Show only Connected or Not connected. If the check fails, say VPN status unavailable.

```mermaid
sequenceDiagram
    actor User
    participant Client as Local AI client
    participant MCP as VPN Status MCP
    participant OS as Operating system
    User->>Client: Check this device
    Client->>MCP: check_vpn_status()
    MCP->>OS: Read interface state, profiles and routes
    OS-->>MCP: Available local evidence
    alt Successful check
        MCP-->>Client: Connected or Not connected
        Client-->>User: Display one label
    else Inspection failed
        MCP-->>Client: Tool error
        Client-->>User: VPN status unavailable
    end
```

The tool returns only the label on success. IPs, device names and routes stay out of the result. Your AI client may share the label with its model according to its own settings. For a purely local check, use the CLI or Python function directly.

[More prompts for integration and review](vpn-mcp/docs/PROMPTS.md) · [Skill instructions](vpn-mcp/skills/vpn-status/SKILL.md)

## How local detection works

The CLI, MCP server and Python applications call the same [decision function](vpn-mcp/vpn_status.py). The [platform collector](vpn-mcp/_vpn_platform.py) reads OS-specific evidence. No packet capture, third-party IP lookup or AI inference is involved in this decision.

| Platform | Evidence used when available |
| --- | --- |
| Windows | Connected user and system VPN profiles from `Get-VpnConnection`, active adapter descriptions and routes from PowerShell |
| macOS | Connected services from `scutil --nc list` and routes from `netstat -rn` |
| Linux | Active NetworkManager VPN profiles, kernel link types and IPv4/IPv6 routes across tables via `nmcli` and `ip` |

### Decision order

1. **Read interfaces.** The detector reads interface states and addresses with `psutil`. It ignores MAC addresses, loopback, unspecified, multicast and link-local addresses. If basic inspection fails, it reports an error.
2. **Check active profiles.** A connected OS VPN profile is sufficient for `Connected`. Merely installing a client or saving a profile is insufficient.
3. **Find tunnel candidates.** Otherwise, an interface must be up, have a usable IP and match a tunnel type, driver description or recognized name. The rules exclude known virtual bridges and container links. A custom-named Linux interface can qualify through its WireGuard link type.
4. **Check routes.** A qualifying route through a candidate counts, including routes to selected subnets. The detector skips self-address routes and certain idle macOS routes. If the route tables cover all its address families and there is no qualifying route, the candidate is rejected.
5. **Handle missing evidence.** If route information is incomplete, the detector accepts narrower signals such as a recognized product name, certain tunnel types or a point-to-point Linux TUN interface. A generic `utun` or `tap` name alone is insufficient. If no candidate qualifies, a usable snapshot produces `Not connected`. Inconsistent interface data can produce an error.

### Examples and limits

| Observation | Expected local result | Reason |
| --- | --- | --- |
| A work VPN routes only a private subnet | `Connected` | A split tunnel can carry selected traffic while the ordinary default route remains active. |
| A saved VPN profile is disconnected and its adapter is down | `Not connected` | Neither the saved profile nor an inactive adapter counts. |
| The only candidate is an idle macOS tunnel with a link-local address | `Not connected` | The interface has no usable address for this check. |
| The OS denies access to the interface snapshot | `VPN status unavailable` | An inspection error is kept separate from a negative result. |

These examples assume no other active tunnels. Mesh connections can count even when web traffic uses the normal ISP. A stale interface can retain routes after a peer stops responding. Router-level VPNs, browser-only proxies and some custom tunnels may be invisible. The label cannot establish a live handshake, encryption or which path every packet takes.

[Detection research, public references and limitations](vpn-mcp/docs/DETECTION.md)

## Integrate the status label

### Desktop applications

Install the package into the application's Python environment. Call it on demand in a worker so system commands do not pause the UI. The application can run independently of the AI assistant.

```python
from vpn_status import StatusUnavailable, check_vpn_status

try:
    label = check_vpn_status()
except StatusUnavailable:
    label = "VPN status unavailable"

print(label)
```

For Node or Electron, use [status.mjs](vpn-mcp/node/status.mjs) in the main process. Pass a trusted absolute path to the installed `vpn-status` executable and handle a rejected promise as unavailable. The bridge requires the local Python installation. See the [Python example](vpn-mcp/examples/local.py) and [integration guide](vpn-mcp/skills/vpn-status/references/integration.md).

### Website visitors

The [visitor module](vpn-mcp/vpn_visitor.py) estimates whether a visitor's IP belongs to a known anonymous VPN range. This is a separate server-side function, outside the local MCP tool.

1. In an activated Python environment at the repository root, run `python -m pip install "./vpn-mcp[visitor]"`. Supply a licensed GeoIP2 Anonymous IP MMDB file. The database is sold separately and must be no more than 30 days old.
2. Obtain the visitor's public address through your framework's trusted proxy configuration. Use a fixed server-side database path. Never accept an arbitrary file path or trust raw forwarded headers.
3. Call [the example helper](vpn-mcp/examples/visitor.py). Only the database's `is_anonymous_vpn` flag counts. Hosting, Tor or proxy indicators alone do not qualify.
4. Display the label under **VPN estimate**. A negative result means there was no matching VPN flag. If the IP or database is unusable, show unavailable. Avoid shared caching between visitors.

## Network dashboard

The dashboard and Chromium popup display a single local VPN result. Open the page for an initial check, then select **Check again** after changing your VPN. The timestamp records the last successful result. **Unavailable** means the check failed. Select **Try again** once the local service is available.

### Run locally

From the project root, create and activate a virtual environment if needed. On macOS or Linux use `python3 -m venv .venv` and `source .venv/bin/activate`. On Windows use `py -m venv .venv` and `.\.venv\Scripts\Activate.ps1`. Then run the following.

```sh
python -m pip install -r requirements.txt
python run.py
```

The launcher opens [VPN Detector](http://localhost:8000/). No Node installation or external IP lookup is needed. The page requests only `GET /api/status` for its result. The endpoint uses the same local Python function as the CLI and MCP server and sends a non-cacheable response. A failed inspection returns HTTP 503.

For the optional Chromium popup, extract the extension ZIP and load the unpacked folder containing [manifest.json](manifest.json) in a browser that permits developer extensions. Keep the local server running on port 8000. The popup checks the server's device, even when the active browser tab points to a remote site.

### Local API and privacy

`GET /api/status` returns only `{"status":"Connected"}` or `{"status":"Not connected"}`. An unavailable or busy check returns HTTP 503 with a generic message. No request body, credentials or query parameters are needed.

This release retires the earlier reports, exports, provider lookups and diagnostic routes. The launchers bind to loopback, turn off request logging and serve a fixed set of UI assets. Use the dashboard on a trusted single-user computer. Other local processes can access the status. Public hosting is outside the supported deployment model.

[Privacy and upgrade notes](PRIVACY.md) · [Frontend development](frontend-react/README.md)

## Verification

With the status package installed, activate the virtual environment using `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Run these from the repository root. The Node tests require Node.js 20+ and the CLI on PATH.

```sh
python -m pip install -r requirements-dev.txt ./vpn-mcp
python -m unittest backend.check_privacy -v
python -m unittest discover -s vpn-mcp/tests -v
node --test vpn-mcp/node/status.test.mjs
```

The suite includes simulated interfaces, split routes, unavailable data, database fixtures and a real MCP session. Windows and macOS checks use simulated OS output. Live detection accuracy across commercial VPN clients remains unmeasured. See [test results and the device validation checklist](vpn-mcp/docs/TESTING.md).

## License

[MIT](LICENSE)
