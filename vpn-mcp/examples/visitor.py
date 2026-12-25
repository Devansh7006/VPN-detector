"""Server-side helper. Obtain the IP from your trusted framework's client-address API."""

from vpn_status import StatusUnavailable
from vpn_visitor import check_visitor_ip


def visitor_label(trusted_public_ip: str, configured_mmdb_path: str) -> str:
    try:
        return check_visitor_ip(trusted_public_ip, configured_mmdb_path)
    except StatusUnavailable:
        return "VPN status unavailable"
