# Integrate VPN Detector

## Desktop applications

From the repository root, run `python -m pip install ./vpn-mcp` in the application's Python environment. The check reports the status of the device running your code. Call it on demand in a worker so system commands do not pause the UI. The application can run independently of the AI assistant.

```python
from vpn_status import StatusUnavailable, check_vpn_status

try:
    label = check_vpn_status()
except StatusUnavailable:
    label = "VPN status unavailable"

print(label)
```

For Node or Electron, use [status.mjs](../vpn-mcp/node/status.mjs) in the main process. Pass a trusted absolute path to the installed `vpn-status` executable and handle a rejected promise as unavailable. The bridge requires the local Python installation. See the [Python example](../vpn-mcp/examples/local.py) and [integration guide](../vpn-mcp/skills/vpn-status/references/integration.md).

## Website visitors

The [visitor module](../vpn-mcp/vpn_visitor.py) estimates whether a visitor's IP belongs to a known anonymous VPN range. This is a separate server-side function, outside the local MCP tool.

1. In an activated Python environment at the repository root, run `python -m pip install "./vpn-mcp[visitor]"`. Supply a licensed GeoIP2 Anonymous IP MMDB file. The database is sold separately and must be no more than 30 days old.
2. Obtain the visitor's public address through your framework's trusted proxy configuration. Use a fixed server-side database path. Never accept an arbitrary file path or trust raw forwarded headers.
3. Call [the example helper](../vpn-mcp/examples/visitor.py). Only the database's `is_anonymous_vpn` flag counts. Hosting, Tor or proxy indicators alone do not qualify.
4. Display the label under **VPN estimate**. A negative result means there was no matching VPN flag. If the IP or database is unusable, show unavailable. Avoid shared caching between visitors.
