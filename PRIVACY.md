# Privacy and deployment

VPN Detector is a local, single-user status checker. The intended installation is a trusted workstation. Use the CLI on a shared machine if other users should have no access to a running HTTP service.

## What each component sees

| Component | Input | Output and retention |
| --- | --- | --- |
| Local engine | In-memory interface addresses, link states and optional OS profile and routing evidence | One status label or a generic failure. No application database, packet capture or external IP lookup. |
| Dashboard | The same local status request | The browser renders a label and local check time. Only the theme preference is saved in local storage. The page makes no third-party requests. |
| Launcher | Loopback HTTP traffic | Access logging, proxy forwarding and automatic API documentation are disabled. The dashboard sends no cookies with its status request. |
| MCP | A zero-argument tool call | The status reaches the MCP client. A client may keep transcripts or forward content to a model. The two optional prompts are static text. |
| Optional website helper | A trusted public IP supplied by the calling application and a local database | One estimate, no network lookup. The embedding application controls its own logs, analytics and reverse proxy. The helper is absent from the dashboard and MCP interface. |

The operating system, browser, third-party extensions, network administrator and AI client have independent policies. Installation may contact package registries. No claim is made about those systems' logging. The product does not anonymize traffic or act as a VPN.

## Deployment rules

- Start the dashboard using `python run.py` or `python api.py`. Both bind to loopback. Stop with Ctrl+C. Do not put this device-status service behind a public reverse proxy, port forward or public tunnel.
- The HTTP server rejects remote peers, unknown hosts, ordinary cross-site browser requests and query strings. It serves only the packaged interface, its assets and `GET /api/status`. There is no authentication between processes on the same device. Local apps and appropriately permissioned browser extensions can request the label.
- Keep `.venv`, downloaded databases, private config, logs and real network dumps outside version control and releases. Use synthetic data in pull requests and issue reports. Never upload a full environment folder.
- Follow the [packaging instructions](docs/dashboard.md#chromium-extension) to build and extract the dedicated extension ZIP. The browser must permit unpacked extensions. The extension only requests access to the local HTTP service. It does not inspect open tabs or history.
- Prefer the CLI without an AI client if the connection label itself is sensitive. Client-side privacy rules still apply when using prompts. Do not paste personal details, tool logs or screenshots into an assistant.

## Upgrade from the diagnostic dashboard

The release removes the diagnostic, adapter, fingerprint, prediction, WebRTC, export and API documentation endpoints. Stop the previous server before upgrading. Replace older unpacked extensions, restart the local server, and refresh the UI. Any earlier downloaded reports, screenshots, chat messages, Git history and local caches are outside this update. Review these separately before sharing them.
