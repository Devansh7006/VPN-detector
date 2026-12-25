# Integration choices

Use the source folder with pyproject.toml from the VPN Status release. The skill alone does not install the executable. Install the trusted local folder into the target Python environment with `python -m pip install /path/to/vpn-mcp`. Avoid assuming any similarly named public package is this project.

## Desktop

- Python 3.10+. Import `check_vpn_status` and `StatusUnavailable` from `vpn_status`. Call in a worker on demand, then render the returned text. On StatusUnavailable clear the old label and show “VPN status unavailable”. See examples/local.py.
- Node or Electron. Use node/status.mjs in the main process with a trusted absolute path to the installed vpn-status executable. Await checkVpnStatus(path). Send just the label to the view. Catch failures. Do not expose arbitrary command execution to the renderer.
- Expose a user-triggered refresh. Avoid overlapping checks. No polling, logging or actions based on status.

## Website visitors

Use this only when a visitor estimate is explicitly requested. Never use check_vpn_status in a server route to describe a visitor. Keep the optional MMDB on the server. Install the release folder with the visitor extra. From vpn_visitor import check_visitor_ip and call it with a trusted client IP and a fixed deployment-configured absolute database path. See examples/visitor.py. Do not accept a path or arbitrary IP from the browser. Honor forwarding headers only through the application's explicitly trusted proxy configuration. If the client IP cannot be established, show unavailable.

Render under “VPN estimate”. A listing is an IP association. A miss means no listing. Do not use this for access decisions. Avoid shared response caching between users. Test missing database, stale data, nonpublic addresses and forwarding configuration.
