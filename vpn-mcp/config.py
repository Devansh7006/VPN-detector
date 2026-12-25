"""Print client configuration for the current Python environment. Writes nothing."""

import json
import sys
import sysconfig
from pathlib import Path


def main():
    command = Path(sysconfig.get_path("scripts")) / (
        "vpn-status-mcp.exe" if sys.platform == "win32" else "vpn-status-mcp"
    )
    if not command.is_file():
        raise SystemExit(
            "Install in this Python environment first with python -m pip install ."
        )
    print("MCP JSON")
    print(
        json.dumps({"mcpServers": {"vpn-status": {"command": str(command)}}}, indent=2)
    )
    print("\nCodex TOML")
    print("[mcp_servers.vpn-status]")
    print("command = " + json.dumps(str(command), ensure_ascii=False))


if __name__ == "__main__":
    main()
