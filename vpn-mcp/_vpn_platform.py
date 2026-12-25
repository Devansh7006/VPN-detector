"""Optional, read-only OS evidence. Never send adapter, profile or route data to MCP."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from ipaddress import ip_network
from pathlib import Path


@dataclass
class Evidence:
    connected: bool = False
    kinds: dict[str, str] = field(default_factory=dict)
    descriptions: dict[str, str] = field(default_factory=dict)
    routed: set[str] = field(default_factory=set)
    routes_known: set[int] = field(default_factory=set)


def _run(executable: str, *args: str) -> str | None:
    # Fixed OS binaries only. No shell, no PATH lookup or user-supplied commands.
    paths = [
        Path(root, executable) for root in ("/usr/sbin", "/usr/bin", "/sbin", "/bin")
    ]
    if sys.platform == "win32":
        paths = [
            Path(
                os.environ.get("SystemRoot", r"C:\Windows"),
                "System32",
                "WindowsPowerShell",
                "v1.0",
                "powershell.exe",
            )
        ]
    for path in paths:
        if not path.is_file():
            continue
        try:
            return subprocess.run(
                [str(path), *args],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                timeout=5 if sys.platform == "win32" else 1.5,
                check=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env={**os.environ, "LC_ALL": "C", "LANGUAGE": "C"},
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            ).stdout
        except (OSError, subprocess.SubprocessError):
            return None
    return None


def _json(raw):
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return None


def _route(dst: str, own: set[str]) -> bool:
    if dst == "default":
        return True
    try:
        net = ip_network(dst.split("%")[0] if "%" in dst else dst, strict=False)
    except ValueError:
        return False
    if net.prefixlen == 0:
        return True
    return not (
        net.is_loopback
        or net.is_link_local
        or net.is_multicast
        or str(net.network_address) == "255.255.255.255"
        or (net.network_address.is_unspecified and net.prefixlen > 1)
        or (net.num_addresses == 1 and str(net.network_address) in own)
    )


def _linux(own):
    found = Evidence()
    active = _run("nmcli", "-t", "-f", "TYPE", "connection", "show", "--active")
    found.connected = "vpn" in (active or "").splitlines()
    links = _json(_run("ip", "-j", "-d", "link", "show"))
    for row in links if isinstance(links, list) else []:
        if isinstance(row, dict) and isinstance(row.get("linkinfo"), dict):
            name = row.get("ifname")
            kind = row["linkinfo"].get("info_kind")
            if isinstance(name, str) and isinstance(kind, str):
                found.kinds[name] = kind
    for family in (4, 6):
        rows = _json(_run("ip", "-j", f"-{family}", "route", "show", "table", "all"))
        if not isinstance(rows, list):
            continue
        found.routes_known.add(family)
        for row in rows:
            if not isinstance(row, dict) or row.get("type", "unicast") != "unicast":
                continue
            if row.get("table") == "local" or "linkdown" in (row.get("flags") or []):
                continue
            name, dst = row.get("dev"), row.get("dst")
            if isinstance(name, str) and isinstance(dst, str) and _route(dst, own):
                found.routed.add(name)
    return found


def _mac(own):
    services = _run("scutil", "--nc", "list") or ""
    found = Evidence(
        connected=bool(re.search(r"(?m)^\s*\*?\s*\(Connected\)", services))
    )
    table = _run("netstat", "-rn")
    if not table:
        return found
    index = None
    family = None
    for line in table.splitlines():
        cols = line.split()
        if line.strip() in {"Internet:", "Internet6:"}:
            family = 6 if "6" in line else 4
            index = None
            continue
        if "Netif" in cols and "Destination" in cols:
            index = cols.index("Netif")
            if family:
                found.routes_known.add(family)
            continue
        if (
            index is None
            or len(cols) <= max(index, 2)
            or "U" not in cols[2]
            or "R" in cols[2]
        ):
            continue
        dst = cols[0]
        if dst == "default" and "I" in cols[2]:
            # macOS may maintain scoped IPv6 defaults on idle system utuns.
            continue
        if re.fullmatch(r"\d+(?:\.\d+){0,2}(?:/\d+)?", dst):
            # BSD netstat abbreviates 0/1 and 128.0/1, among others.
            part, _, mask = dst.partition("/")
            dst = (
                part
                + ".0" * (3 - part.count("."))
                + "/"
                + (mask or str((part.count(".") + 1) * 8))
            )
        if _route(dst, own):
            found.routed.add(cols[index])
    return found


# Emit only aggregate state and the names needed to match psutil. No profile details.
_WINDOWS = r"""
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$WarningPreference='SilentlyContinue'
$ProgressPreference='SilentlyContinue'
$ErrorActionPreference='SilentlyContinue'
$profiles = @(Get-VpnConnection) + @(Get-VpnConnection -AllUserConnection)
$active = @($profiles | Where-Object { $_.ConnectionStatus -eq 'Connected' }).Count -gt 0
$adapters = @(Get-NetAdapter | Where-Object { $_.Status -eq 'Up' } |
  Select-Object Name,InterfaceDescription)
$routes = @(Get-NetRoute -PolicyStore ActiveStore | Where-Object { $_.State -ne 'Unreachable' } |
  Select-Object InterfaceAlias,DestinationPrefix)
@{connected=$active; adapters=$adapters; routes=$routes} | ConvertTo-Json -Depth 4 -Compress
"""


def _windows(own):
    raw = _run("powershell.exe", "-NoProfile", "-NonInteractive", "-Command", _WINDOWS)
    data = _json(raw)
    found = Evidence()
    if not isinstance(data, dict):
        return found
    found.connected = data.get("connected") is True
    for key in ("adapters", "routes"):
        rows = data.get(key)
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict):
                continue
            name, desc = row.get("Name"), row.get("InterfaceDescription")
            if isinstance(name, str) and isinstance(desc, str):
                found.descriptions[name] = desc
            name, dst = row.get("InterfaceAlias"), row.get("DestinationPrefix")
            if isinstance(name, str) and isinstance(dst, str):
                if dst.endswith("/0"):
                    found.routes_known.add(6 if ":" in dst else 4)
                if _route(dst, own):
                    found.routed.add(name)
    return found


def collect(own: set[str]) -> Evidence:
    if sys.platform == "linux":
        return _linux(own)
    if sys.platform == "darwin":
        return _mac(own)
    if sys.platform == "win32":
        return _windows(own)
    return Evidence()
