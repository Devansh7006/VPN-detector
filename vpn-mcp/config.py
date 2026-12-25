"""Print path-free MCP examples or save private configuration in the active venv."""

import argparse
import json
import os
import sys
import sysconfig
from pathlib import Path


def snippets(command):
    quoted = json.dumps(command, ensure_ascii=False)
    return {
        "mcp.json": json.dumps(
            {"mcpServers": {"vpn-status": {"command": command}}}, indent=2
        ),
        "codex.toml": f"[mcp_servers.vpn-status]\ncommand = {quoted}",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--save-local",
        action="store_true",
        help="Save snippets with the real path inside this virtual environment.",
    )
    args = parser.parse_args()
    if not args.save_local:
        for name, snippet in snippets("vpn-status-mcp").items():
            print(name, snippet, sep="\n", end="\n\n")
        return
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Activate the project virtual environment first.")
    command = Path(sysconfig.get_path("scripts")) / (
        "vpn-status-mcp.exe" if sys.platform == "win32" else "vpn-status-mcp"
    )
    if not command.is_file():
        raise SystemExit("Install the VPN Status package in this environment first.")
    try:
        for name, snippet in snippets(str(command)).items():
            path = Path(sys.prefix, "vpn-status-" + name)
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                stream.write(snippet + "\n")
    except OSError:
        raise SystemExit(
            "Cannot create local snippets. Check for existing files or permissions."
        ) from None
    print("Private snippets saved in the virtual environment. Keep these files local.")


if __name__ == "__main__":
    main()
