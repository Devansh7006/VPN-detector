"""One on-demand status. No IP lookups, background tasks or policy actions."""

import re
import socket
import sys
from ipaddress import ip_address

import psutil
from _vpn_platform import collect

CONNECTED = "Connected"
DISCONNECTED = "Not connected"
UNAVAILABLE = "VPN status unavailable"

# Family and product tokens must be bounded. Do not match 'proton', 'zt', 'cisco',
# 'tap' or 'tun' as arbitrary substrings of ordinary adapter names.
BRAND = re.compile(
    r"(?:^|[^a-z0-9])(?:wireguard|wintun|openvpn|ovpn-dco|tap-windows|"
    r"cloudflare[ -]?warp|nordlynx|nordvpn|proton[ -]?vpn|proton[ -]?wireguard|"
    r"mullvad|surfshark(?:wireguard|tun)?|tailscale|zerotier|anyconnect|"
    r"cisco secure client|globalprotect|pangp virtual ethernet adapter|"
    r"forticlient|fortinet ssl vpn|expressvpn|lightway|windscribe|cyberghost|"
    r"private internet access|pia[ -]?(?:wireguard|vpn)|hamachi|openconnect|"
    r"softether|checkpoint vpn|check point virtual network adapter|"
    r"pulse secure|ivanti secure access|tunnelblick|tunnelbear|strongswan|"
    r"amneziawg|amneziavpn|netbird|twingate|headscale|wg)(?:\d+)?(?:$|[^a-z0-9])",
    re.IGNORECASE,
)
GENERIC = re.compile(
    r"(?:u?tun|tap|ipsec|xfrm|vpn|wg|awg)\d+|(?:wg|tun|vpn)-[\w.-]+", re.IGNORECASE
)
EXCLUDED = {
    "bridge",
    "veth",
    "vlan",
    "macvlan",
    "ipvlan",
    "bond",
    "dummy",
    "vxlan",
    "vrf",
    "team",
}


class StatusUnavailable(RuntimeError):
    def __init__(self):
        super().__init__(UNAVAILABLE)


def _address(entry):
    if entry.family not in (socket.AF_INET, socket.AF_INET6):
        return None
    ip = ip_address(entry.address.split("%")[0])
    if ip.is_link_local or ip.is_loopback or ip.is_unspecified or ip.is_multicast:
        return None
    return ip


def _match(name, state, versions, evidence):
    kind = evidence.kinds.get(name)
    if kind in EXCLUDED:
        return False
    description = evidence.descriptions.get(name, "")
    branded = BRAND.search(name) or BRAND.search(description)
    typed = kind in {"wireguard", "tun", "xfrm", "ovpn-dco", "ovpn", "amneziawg"}
    generic = GENERIC.fullmatch(name)
    if not (typed or branded or generic):
        return False
    if not state.isup:
        return False
    if name in evidence.routed:
        return True
    # An addressed but unrouted device can survive disconnection.
    if versions.issubset(evidence.routes_known):
        return False
    # No route source available. Require a strong device type or product signal.
    # Generic TAP and Apple utun devices are also used by unrelated system services.
    return bool(
        branded
        or (
            kind == "tun"
            and name.startswith("tun")
            and "pointopoint" in getattr(state, "flags", "")
        )
        or kind in {"wireguard", "amneziawg", "ovpn", "ovpn-dco"}
    )


def check_vpn_status() -> str:
    """Check only the MCP host for an active VPN or mesh tunnel. Returns Connected or Not connected."""
    try:
        states = psutil.net_if_stats()
        addresses = psutil.net_if_addrs()
        if not states or not addresses:
            raise StatusUnavailable()
        usable = {
            name: [ip for entry in entries if (ip := _address(entry)) is not None]
            for name, entries in addresses.items()
        }
        evidence = collect({str(ip) for ips in usable.values() for ip in ips})
        if evidence.connected:
            return CONNECTED
        incomplete = False
        for name, ips in usable.items():
            if not ips:
                continue
            if name not in states:
                incomplete = True
                continue
            if _match(name, states[name], {ip.version for ip in ips}, evidence):
                return CONNECTED
        if incomplete:
            raise StatusUnavailable()
        return DISCONNECTED
    except Exception:  # noqa: BLE001, S110 - privacy boundary, no raw exception logs
        # Provider errors can carry addresses, hostnames and paths. Raise outside
        # the handler so even exception chaining cannot reveal native details.
        pass
    raise StatusUnavailable()


def show():
    try:
        print(check_vpn_status())
    except StatusUnavailable:
        print(UNAVAILABLE, file=sys.stderr)
        return 2
    return 0


def create_server():
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations

    server = FastMCP("VPN Status", log_level="CRITICAL", debug=False)
    server.tool(
        annotations=ToolAnnotations(
            readOnlyHint=True,
            destructiveHint=False,
            openWorldHint=False,
            idempotentHint=True,
        )
    )(check_vpn_status)

    @server.prompt()
    def check_local_vpn() -> str:
        """Check this computer once without sharing network details."""
        return (
            "Use check_vpn_status once with no arguments, only on the requested local device. "
            "Return exactly Connected or Not connected. If unavailable, unexpected or on a "
            "different device, return VPN status unavailable. Do not call other tools, "
            "inspect IPs, request logs or change settings."
        )

    @server.prompt()
    def review_vpn_integration() -> str:
        """Review a display-only integration with synthetic fixtures."""
        return (
            "Review the status integration using only source and synthetic test fixtures. "
            "Verify that only a label is returned, failures clear stale status, and no "
            "network identifiers are exposed or logged. Never run a live probe, change "
            "access or repeat personal data. Report relative file names and test totals."
        )

    return server


def serve():
    create_server().run(transport="stdio")


if __name__ == "__main__":
    serve()
