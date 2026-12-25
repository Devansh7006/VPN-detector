"""Optional offline website estimate. This module never examines the server's adapters."""

import time
from ipaddress import ip_address

from vpn_status import CONNECTED, DISCONNECTED, StatusUnavailable


def check_visitor_ip(visitor_ip: str, database: str) -> str:
    """Check one public client IP against a local GeoIP2 Anonymous IP database.

    The caller must supply the trusted client address and a fixed server-side file path.
    A negative result means no matching VPN listing, not proof of a direct connection.
    """
    if not isinstance(visitor_ip, str) or "%" in visitor_ip:
        raise StatusUnavailable()
    try:
        ip = ip_address(visitor_ip)
        ip = getattr(ip, "ipv4_mapped", None) or ip
        if not ip.is_global or ip.is_multicast or ip.is_reserved:
            raise StatusUnavailable()
        import maxminddb
    except (ValueError, ImportError):
        raise StatusUnavailable() from None

    try:
        with maxminddb.open_database(database) as db:
            meta = db.metadata()
            if meta.database_type != "GeoIP2-Anonymous-IP":
                raise StatusUnavailable()
            if not 0 <= time.time() - meta.build_epoch <= 30 * 86400:
                raise StatusUnavailable()
            if ip.version > meta.ip_version:
                raise StatusUnavailable()
            record = db.get(str(ip))
            if record is None:
                return DISCONNECTED
            if (
                not isinstance(record, dict)
                or type(record.get("is_anonymous_vpn", False)) is not bool
            ):
                raise StatusUnavailable()
            return CONNECTED if record.get("is_anonymous_vpn") else DISCONNECTED
    except Exception:  # noqa: BLE001, S110 - privacy boundary, no raw exception logs
        # Never forward a database exception, which can contain a path or IP.
        pass
    raise StatusUnavailable()
