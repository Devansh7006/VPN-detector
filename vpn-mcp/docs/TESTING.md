# Verification

## Run the package tests

From the `vpn-mcp` directory with a clean virtual environment activated, run the following.

```sh
python -m pip install .
python -m unittest discover -s tests -v
node --test node/status.test.mjs
python config.py
vpn-status
```

The Node tests require Node 20+ and the installed CLI on PATH. The Python suite uses only the base dependencies and built-in unittest. The website tests mock database records and do not require a license. A source snapshot of an installed project can shadow installed modules, so also try the CLI from outside the project folder.

## Test coverage for version 0.3.0

- Linux, Python 3.12 and 3.13 · 32 Python tests including a real MCP stdio initialization, discovery and invocation. Fixtures cover product names, custom interfaces, split routes, IPv6, unrelated virtual networks, inactive profiles, incorrect addresses, and error handling. The MCP tests check that one tool is exposed and that a successful result does not include private fixture values.
- Linux, Node 24 · 2 tests covering the installed CLI and a missing executable.
- Optional database reader · Additional smoke check using [MaxMind's synthetic test file](https://github.com/maxmind/MaxMind-DB/blob/main/test-data/GeoIP2-Anonymous-IP-Test.mmdb), with the test clock set near its build date. Both a flagged and an unflagged fixture were checked. No production database is included.
- Privacy checks · The main project includes six dashboard tests. They verify local-only access, response redaction, asset restrictions, cache headers, retired routes and concurrent requests. They run separately from the MCP suite.
- Packaging · Three tests verify the extension archive includes only current assets, rejects missing assets, and produces identical bytes across repeated builds.
- Browser checks · The Linux Chromium dashboard was exercised at seven widths with a real local server. Refresh, theme, help, failed responses and malformed results were checked. Administrative policy prevented an actual unpacked extension test.

## Device validation

Windows and macOS parsing used simulated OS output. Commercial VPN clients were not installed or switched. No client-specific accuracy or false-positive rate has been measured. The prompts are integration instructions, not a live cross-client certification.

For device validation, record the OS, VPN app version and expected state from its native UI. Run `vpn-status` before connecting, while connected and after disconnecting. Repeat on full and split tunnels and with an installed but idle adapter. Test a non-VPN baseline including virtual machines and DNS-only modes. Record mismatches separately. Do not include user addresses or credentials in reports.
