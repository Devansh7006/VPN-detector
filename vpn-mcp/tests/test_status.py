import io
import json
import socket
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from types import SimpleNamespace as NS
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import _vpn_platform as platforms
from _vpn_platform import Evidence
from vpn_status import StatusUnavailable, check_vpn_status, show


def address(ip):
    return NS(family=socket.AF_INET6 if ":" in ip else socket.AF_INET, address=ip)


def evaluate(name, ips=("10.1.1.1",), up=True, evidence=None, flags=""):
    with (
        patch("psutil.net_if_stats", return_value={name: NS(isup=up, flags=flags)}),
        patch("psutil.net_if_addrs", return_value={name: list(map(address, ips))}),
        patch("vpn_status.collect", return_value=evidence or Evidence()),
    ):
        return check_vpn_status()


class Status(unittest.TestCase):
    def test_products(self):
        for name in (
            "CloudflareWARP",
            "Cloudflare WARP",
            "NordLynx",
            "protonvpn",
            "Mullvad",
            "SurfsharkWireGuard",
            "Tailscale",
            "ZeroTier One",
            "Cisco AnyConnect",
            "OpenVPN DCO",
            "ExpressVPN",
            "FortiClient",
            "WireGuard",
            "Private Internet Access",
            "Windscribe",
            "CyberGhost",
            "wg0",
            "AmneziaWG",
            "GlobalProtect",
        ):
            with self.subTest(name=name):
                self.assertEqual(evaluate(name), "Connected")
                self.assertEqual(evaluate(name, up=False), "Not connected")
                self.assertEqual(evaluate(name, ips=[]), "Not connected")

    def test_noise(self):
        for name in (
            "Fortune WiFi",
            "Ethernet",
            "Wi-Fi",
            "docker0",
            "Bluetooth",
            "Proton Mail",
            "Tapestry",
            "Cisco Ethernet",
            "zt123",
            "warp drive",
            "veth1",
            "ppp0",
            "utun8",
            "tap0",
        ):
            with self.subTest(name=name):
                self.assertEqual(evaluate(name), "Not connected")

    def test_address_quality(self):
        for ip in (
            "fe80::1%utun2",
            "::",
            "0.0.0.0",
            "127.0.0.1",
            "169.254.12.2",
            "ff02::1",
            "::1",
        ):
            with self.subTest(ip=ip):
                self.assertEqual(evaluate("wg0", [ip]), "Not connected")
        self.assertEqual(evaluate("wg0", ["fe80::1", "fd00::2"]), "Connected")

    def test_unrouted(self):
        self.assertEqual(
            evaluate("wg0", evidence=Evidence(routes_known={4})), "Not connected"
        )

    def test_route_with_no_tunnel(self):
        self.assertEqual(
            evaluate("eth0", evidence=Evidence(routed={"eth0"})), "Not connected"
        )

    def test_virtual_bridge(self):
        ev = Evidence(kinds={"wg0": "bridge"}, routed={"wg0"})
        self.assertEqual(evaluate("wg0", evidence=ev), "Not connected")

    def test_generic_with_route(self):
        for name in ("tun0", "utun2", "tap3", "ipsec0", "vpn-work"):
            with self.subTest(name=name):
                self.assertEqual(
                    evaluate(name, evidence=Evidence(routed={name})), "Connected"
                )

    def test_nonstandard_wireguard(self):
        ev = Evidence(kinds={"office": "wireguard"}, routed={"office"})
        self.assertEqual(evaluate("office", evidence=ev), "Connected")

    def test_profile_without_tunnel(self):
        self.assertEqual(
            evaluate("eth0", evidence=Evidence(connected=True)), "Connected"
        )

    def test_windows_description(self):
        ev = Evidence(descriptions={"Ethernet 2": "TAP-Windows Adapter V9"})
        self.assertEqual(evaluate("Ethernet 2", evidence=ev), "Connected")

    def test_inspection_denied(self):
        with (
            patch("psutil.net_if_stats", side_effect=PermissionError("sensitive")),
            self.assertRaisesRegex(StatusUnavailable, "^VPN status unavailable$"),
        ):
            check_vpn_status()

    def test_missing_snapshot(self):
        for states in ({}, {"other": NS(isup=True)}):
            with (
                patch("psutil.net_if_stats", return_value=states),
                patch(
                    "psutil.net_if_addrs", return_value={"wg0": [address("10.0.0.1")]}
                ),
                patch("vpn_status.collect", return_value=Evidence()),
                self.assertRaises(StatusUnavailable),
            ):
                check_vpn_status()

    def test_cli(self):
        for value in ("Connected", "Not connected"):
            with (
                patch("vpn_status.check_vpn_status", return_value=value),
                redirect_stdout(io.StringIO()) as stream,
            ):
                self.assertEqual(show(), 0)
                self.assertEqual(stream.getvalue(), value + "\n")
        with (
            patch("vpn_status.check_vpn_status", side_effect=StatusUnavailable()),
            redirect_stderr(io.StringIO()) as err,
            redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(show(), 2)
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(err.getvalue(), "VPN status unavailable\n")


class PlatformTests(unittest.TestCase):
    def test_linux(self):
        links = [{"ifname": "office", "linkinfo": {"info_kind": "wireguard"}}]
        routes = [
            {"dst": "0.0.0.0/1", "dev": "office", "table": 51820},
            {"dst": "128.0.0.0/1", "dev": "office"},
            {"dst": "10.0.1.0/24", "dev": "tun0"},
            {"dst": "default", "dev": "old", "flags": ["linkdown"]},
            {"dst": "10.0.0.1", "dev": "own", "type": "local"},
            {"dst": "10.2.3.4", "dev": "self"},
        ]
        with patch(
            "_vpn_platform._run",
            side_effect=[
                "ethernet\nvpn\n",
                json.dumps(links),
                json.dumps(routes),
                '[{"dev":"wg2","dst":"2000::/4"}]',
            ],
        ):
            result = platforms._linux({"10.2.3.4"})
        self.assertTrue(result.connected)
        self.assertEqual(result.routed, {"office", "tun0", "wg2"})
        self.assertEqual(result.routes_known, {4, 6})
        self.assertEqual(result.kinds, {"office": "wireguard"})

    def test_missing_helpers(self):
        with patch("_vpn_platform._run", return_value=None):
            for func in (platforms._linux, platforms._mac, platforms._windows):
                self.assertEqual(func(set()), Evidence())

    def test_malformed_optional_output(self):
        with patch("_vpn_platform._run", return_value="access denied"):
            self.assertEqual(platforms._windows(set()), Evidence())
            self.assertEqual(platforms._linux(set()), Evidence())

    def test_windows(self):
        reply = {
            "connected": True,
            "adapters": [
                {"Name": "Ethernet", "InterfaceDescription": "WireGuard Tunnel"}
            ],
            "routes": [
                {"InterfaceAlias": "Ethernet", "DestinationPrefix": "0.0.0.0/0"},
                {"InterfaceAlias": "idle", "DestinationPrefix": "255.255.255.255/32"},
            ],
        }
        with patch("_vpn_platform._run", return_value=json.dumps(reply)):
            result = platforms._windows(set())
        self.assertTrue(result.connected)
        self.assertEqual(result.descriptions, {"Ethernet": "WireGuard Tunnel"})
        self.assertEqual(result.routed, {"Ethernet"})

    def test_mac(self):
        table = """Internet:
Destination Gateway Flags Netif Expire
default fe80::%utun0 UGcIg utun0
fe80::%utun0/64 link#3 Uc utun0
0/1 10.1.1.1 UGSc utun1
128.0/1 10.1.1.1 UGSc utun1
10.20/16 link#6 UCS utun2
default 192.168.1.1 UGSc en0"""
        with patch("_vpn_platform._run", side_effect=["* (Disconnected) Work", table]):
            result = platforms._mac(set())
        self.assertFalse(result.connected)
        self.assertEqual(result.routed, {"utun1", "utun2", "en0"})
        with patch("_vpn_platform._run", side_effect=[" * (Connected) Work", None]):
            self.assertTrue(platforms._mac(set()).connected)

    def test_dispatch(self):
        for platform, expected in [
            ("linux", "_linux"),
            ("win32", "_windows"),
            ("darwin", "_mac"),
        ]:
            with (
                patch.object(sys, "platform", platform),
                patch.object(
                    platforms, expected, return_value=Evidence(connected=True)
                ),
            ):
                self.assertTrue(platforms.collect(set()).connected)
        with patch.object(sys, "platform", "unknown"):
            self.assertEqual(platforms.collect(set()), Evidence())

    def test_route_filter(self):
        for value in (
            "ff02::/16",
            "fe80::/64",
            "169.254.0.0/16",
            "127.0.0.1",
            "invalid",
            "::1",
        ):
            self.assertFalse(platforms._route(value, set()))
        for value in ("default", "0.0.0.0/1", "128.0.0.0/1", "::/0", "10.0.0.0/8"):
            self.assertTrue(platforms._route(value, set()))

    def test_timeout(self):
        with (
            patch("pathlib.Path.is_file", return_value=True),
            patch("subprocess.run", side_effect=subprocess.TimeoutExpired("ip", 1)),
        ):
            self.assertIsNone(platforms._run("ip"))


class Session(unittest.IsolatedAsyncioTestCase):
    async def test_mcp_success_and_failure(self):
        from mcp.server.fastmcp.exceptions import ToolError

        from vpn_status import create_server

        server = create_server()
        with (
            patch("psutil.net_if_stats", return_value={"private": NS(isup=True)}),
            patch(
                "psutil.net_if_addrs", return_value={"private": [address("10.0.0.1")]}
            ),
            patch("vpn_status.collect", return_value=Evidence(connected=True)),
        ):
            result = await server.call_tool("check_vpn_status", {})
            self.assertIn("Connected", str(result))
            self.assertNotIn("private", str(result))
            self.assertNotIn("10.0.0.1", str(result))
        with (
            patch("psutil.net_if_stats", side_effect=PermissionError("private")),
            self.assertRaisesRegex(ToolError, "VPN status unavailable"),
        ):
            await server.call_tool("check_vpn_status", {})

    async def test_stdio(self):
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "vpn_status"]
        )
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as session,
        ):
            await session.initialize()
            tools = (await session.list_tools()).tools
            self.assertEqual([t.name for t in tools], ["check_vpn_status"])
            self.assertTrue(tools[0].annotations.readOnlyHint)
            self.assertFalse(tools[0].annotations.openWorldHint)
            self.assertEqual(tools[0].inputSchema["properties"], {})
            result = await session.call_tool(tools[0].name, {})
            self.assertFalse(result.isError)
            self.assertEqual(len(result.content), 1)
            self.assertIn(result.content[0].text, ("Connected", "Not connected"))
