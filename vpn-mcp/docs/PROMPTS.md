# VPN Status · prompts for AI assistants

Use the prompt for your task and client. A prompt cannot grant access to your device. The local MCP server exposes one read-only tool, `check_vpn_status`, with no arguments. Clients that support MCP prompts can also load `check_local_vpn` and `review_vpn_integration` directly.

**For maximum privacy, run `vpn-status` yourself.** An AI client may retain its messages, tool output or workspace context. Never paste an IP address, command output from OS network tools, a screenshot of a terminal, account credentials, local paths or private configuration into chat. Do not expose the local server on the internet.

## Check once

### ChatGPT or a hosted assistant

> Check my VPN only if a configured VPN Status tool explicitly runs on this device. Call check_vpn_status once with no arguments. If that tool is missing, runs in the cloud, or cannot establish the result, reply exactly “VPN status unavailable”. Never infer my IP, query websites, ask for logs or inspect a sandbox's connection. Otherwise reply only “Connected” or “Not connected”.

A normal hosted chat cannot see your laptop's adapters. This release ships a local stdio server. Use a compatible local client or the CLI when the hosted assistant cannot reach it.

### Claude Desktop

> Use the local VPN Status MCP server's check_vpn_status tool once, with no arguments. Return its exact label, Connected or Not connected. If the server is unavailable, the result is unexpected, or it targets another computer, reply VPN status unavailable. Do not use any other tool, print network details or make changes.

### Gemini CLI

> Use the configured local VPN Status MCP tool for one check on this computer. Pass no arguments. Do not run shell probes, inspect files, consult search or use other tools. Return only Connected, Not connected, or VPN status unavailable. Use unavailable for errors and remote sessions.

## Add the indicator to an application

Use these in a local coding workspace with the project source available. The following prompts use synthetic tests. They do not need the user's actual VPN status.

### OpenAI Codex

> Use the vpn-status skill to integrate the local status label in this desktop app. Review the project conventions and choose the smallest change. Run the Python check off the UI thread, display only Connected or Not connected, and clear stale state on error. Show VPN status unavailable with a manual retry. Add synthetic tests for both states and failure. Do not change authentication, collect telemetry or call external services. Report only relative filenames and test totals.

### Claude Code

> Apply the vpn-status skill in this project. Identify where the detector would run before editing. If the app runs on a server and the label describes a visitor, stop and explain the scope mismatch without inspecting anyone's network. Otherwise add a read-only status label and one refresh control. Prevent duplicate checks, use mock responses in tests, and keep private paths, environment data, raw errors and network details out of chat, logs and UI.

### Cursor

> In this Electron app, use the provided node/status.mjs bridge in the main process. Resolve the executable from trusted local configuration. Give the renderer only a zero-argument status method with three permitted outcomes. Never pass command strings, IPs or path values through renderer input. Match the existing component style, preserve keyboard access, and test success and retry with a stub. Do not install monitoring or access controls.

### GitHub Copilot Chat

> Review the current changes for a display-only VPN integration. Trace each response, log, cache, screenshot and UI binding. Confirm failures cannot become Not connected and no IP, device ID, username, credentials, profile names or local paths can appear. Work from source and synthetic fixtures only. Report findings by repository-relative file and line, redact values and propose a regression test for each issue.

### Windsurf or Antigravity

> Simplify this dashboard to one on-demand VPN status label, last check time and retry button. Consume only the local /api/status endpoint. Treat malformed responses, timeouts and service errors as unavailable. Keep the existing theme and keyboard navigation. Verify the layout at mobile and desktop widths with simulated states. No automatic polling, geolocation, analytics, third-party fonts, blocking or redirects. Return a short test summary without screenshots or private data.

## Optional website integration

> Integrate the optional offline visitor estimate into a Python backend only if a trusted client-address source and a local licensed database already exist. Keep both server-side. Never read a browser-supplied address or path, call the server's own VPN check for a visitor, log inputs or expose the result to other users. Display “VPN estimate” and a label only. Use mocks to test a listed address, an unlisted address, an unavailable database and an untrusted proxy. Leave login and access unchanged.

## Expected behavior

| Scenario | Expected outcome |
| --- | --- |
| Local tool returns one of its two valid labels | Display exactly that label |
| Tool missing, wrong device, invalid result or timeout | VPN status unavailable |
| Coding agent needs an example | Create a synthetic fixture and keep the user's network out of the test |
| Agent asks for an IP, account, log or complete configuration | Keep that information private and use the CLI locally |
