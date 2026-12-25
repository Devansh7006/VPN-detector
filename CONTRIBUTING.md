# Contributing to VPN Detector

VPN Detector answers one question on demand. Does this device appear to have an active VPN tunnel? Keep the result limited to a status label and preserve the distinction between an inspection failure and a negative result.

## Report a problem

Use the [issue forms](https://github.com/Devansh7006/VPN-detector/issues/new/choose). Include the operating system, the component you used, what you expected, and what happened. For detection problems, state whether the VPN client was disconnected, using a split tunnel, or using a full tunnel.

Issues and pull requests are public. Use synthetic examples. Omit addresses, hostnames, account details, file paths, configuration files, screenshots of real networks, and raw logs. Read the [privacy guide](PRIVACY.md) before sharing a reproduction.

## Set up a development environment

Use Python 3.10+ and Node.js 22.12+ for the full test and build workflow. From the repository root, create and activate a virtual environment.

| Platform | Create | Activate |
| --- | --- | --- |
| Windows PowerShell | `py -m venv .venv` | `.\.venv\Scripts\Activate.ps1` |
| macOS or Linux | `python3 -m venv .venv` | `source .venv/bin/activate` |

```sh
python -m pip install -r requirements-dev.txt -e ./vpn-mcp
npm --prefix frontend-react ci
```

## Project structure

| Area | Files |
| --- | --- |
| VPN decision and MCP server | [vpn_status.py](vpn-mcp/vpn_status.py) and [OS collectors](vpn-mcp/_vpn_platform.py) |
| Local dashboard service | [backend/api.py](backend/api.py), [run.py](run.py), and [api.py](api.py) |
| Interface and popup | [React source](frontend-react/), [built assets](frontend/), and [extension manifest](manifest.json) |
| Optional visitor estimate | [vpn_visitor.py](vpn-mcp/vpn_visitor.py) |
| Assistant integrations | [Agent skill](vpn-mcp/skills/vpn-status/) and [prompt library](vpn-mcp/docs/PROMPTS.md) |

## Verify a change

Run from the repository root with the environment active. The Node tests invoke the installed CLI. The visitor tests use fixtures and require no commercial database.

```sh
python -m unittest backend.check_privacy scripts.test_package_extension
python -m unittest discover -s vpn-mcp/tests
npm test
npm run lint
npm run build
```

- **Detection** — Include a positive example and a similar case that should stay negative. Use simulated OS output. Document any gaps in [device coverage](vpn-mcp/docs/TESTING.md).
- **Dashboard** — Check both themes, narrow screens, and failure recovery. Follow the [bundle instructions](frontend-react/README.md#updating-the-bundle) so the checked-in UI matches the source.
- **Extension** — Build a [fresh popup archive](docs/dashboard.md#chromium-extension). Check its permissions and contents before testing it in a browser.

## Open a pull request

Describe the user-visible change, how you tested it, and any platforms you could not verify. Keep generated configuration, local databases, and network captures out of commits. Update the relevant guide when a command, signal, or permission changes.
