# Prompts for the installed vpn-status skill

## Quick check

> Use vpn-status on this device once. Show only Connected or Not connected. If the tool cannot check this device, say VPN status unavailable.

## Integrate a local indicator

> Use vpn-status to add one read-only VPN label to my desktop app. Match its existing layout. Check on demand in a worker, keep the UI responsive, and clear stale results on errors. Make no changes to authentication, network settings, analytics or access. Test both labels and failure. Report the files changed and tests run.

## Integrate a website estimate

> Use vpn-status to add a visitor VPN estimate to my Python web app. Verify how this deployment obtains its trusted client IP before writing the integration. Use the configured server-side GeoIP2 Anonymous IP database only. Show a label only. No redirects, login changes, logging or shared caching. Never check the server's VPN as a fallback. Test IP attribution and unavailable data.

## Review without modifying files

> Review this VPN status integration. Trace which machine and address it actually checks. Look for stale results, unrelated virtual adapters, incorrect UI labels, exposure of private data and any side effects. Give file and line references, mark assumptions, and separate tested behavior from unverified claims.
