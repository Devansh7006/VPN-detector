<div align="center">
  <img src="icon128.png" width="76" height="76" alt="">
  <h1>VPN Detector</h1>
  <p>Check VPN status locally on Windows, macOS, and Linux.</p>
  <p>
    <a href="#quick-start">Quick start</a> ·
    <a href="#connect-an-ai-assistant">MCP setup</a> ·
    <a href="vpn-mcp/docs/DETECTION.md">Detection rules</a> ·
    <a href="docs/integration.md">App integration</a> ·
    <a href="PRIVACY.md">Privacy</a>
  </p>
  <img src="docs/dashboard.png" width="720" alt="Example dashboard showing Connected, a Check again button, and the time of the last local check">
</div>

VPN Detector reads the operating system’s VPN profiles, network interfaces, and routes on demand. The dashboard, Chromium popup, command line, and read-only MCP server use the same local check. It works offline after installation, makes no external IP lookups, and never blocks traffic or changes network settings.

## Quick start

Install **Python 3.10 or newer**. [Download the source ZIP](https://github.com/Devansh7006/VPN-detector/archive/refs/heads/main.zip) and extract it, or clone the repository. Open a terminal in the folder containing `run.py`.

### Network dashboard

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py
```

The launcher opens [the local dashboard](http://localhost:8000/). Select **Check again** after switching your VPN. Press **Ctrl+C** in the terminal to stop the service. The repository includes the built UI, so Node.js is optional.

For a [Chromium popup](docs/dashboard.md#chromium-extension), keep the local service running. The popup checks the device running the service, regardless of which website is open.

### Command line

For a single check or an MCP client, install just the [VPN Status package](vpn-mcp/). Skip the first command if you already created the environment above.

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

| Result | Meaning | CLI exit code |
| --- | --- | --- |
| **Connected** | An active VPN profile or qualifying tunnel was found. | 0 |
| **Not connected** | The available evidence showed no qualifying tunnel. | 0 |
| **VPN status unavailable** | The check failed. Retry before drawing a conclusion. | 2, message on stderr |

## Connect an AI assistant

After the command-line installation, run `.venv/bin/python vpn-mcp/config.py --save-local` on macOS or Linux, or `.\.venv\Scripts\python.exe vpn-mcp\config.py --save-local` in PowerShell. Merge the generated TOML or JSON entry into your client’s configuration, then restart the client. Keep the files in `.venv` private.

The client starts `vpn-status-mcp` and calls one tool, `check_vpn_status()`. The tool accepts no arguments and returns only the status label on success. Your client may share that label with its model.

> Check VPN status on this device once. Show only Connected or Not connected. If the check fails, say VPN status unavailable.

**Run the MCP server on the device you want to check.** A remote host, container, or WSL session can have a different network from your computer.

[Client setup and workflow](vpn-mcp/README.md#connect-an-ai-assistant) · [Agent skill](vpn-mcp/skills/vpn-status/SKILL.md) · [Prompts by assistant](vpn-mcp/docs/PROMPTS.md)

## How local detection works

1. Read interface state and usable addresses. An active OS VPN profile is sufficient for **Connected**.
2. Otherwise, identify active tunnel interfaces by type, driver, or name. Ignore known bridges and container links.
3. Check routes through each candidate, including split tunnels. When route data is incomplete, require stronger evidence such as a distinctive driver or tunnel type.
4. Return one label. A failed interface inspection produces an error so an application can show **Unavailable**.

A split tunnel can count even when web traffic still uses your usual connection. A router VPN or browser-only proxy may be invisible to the operating system. The result cannot confirm encryption, a live peer, or the path of every packet.

[Platform rules, examples, and sources](vpn-mcp/docs/DETECTION.md) · [Test coverage](vpn-mcp/docs/TESTING.md)

## Developer guides

| Goal | Guide |
| --- | --- |
| Add a status label to a desktop app | [Python, Node.js, and Electron](docs/integration.md#desktop-applications) |
| Run the dashboard or package the popup | [Local HTTP API and Chromium extension](docs/dashboard.md) |
| Estimate a website visitor’s VPN use | [Optional offline database lookup](docs/integration.md#website-visitors) |
| Build and test the project | [Contributing](CONTRIBUTING.md) · [React development](frontend-react/README.md) |

The optional visitor estimate requires a separate licensed database. It is independent of the dashboard and MCP server.

[MIT license](LICENSE) · [Privacy and upgrade notes](PRIVACY.md) · [Report an issue](https://github.com/Devansh7006/VPN-detector/issues/new/choose)
