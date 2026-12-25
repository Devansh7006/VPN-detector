"""Call this from a local device, outside the UI thread."""

from vpn_status import StatusUnavailable, check_vpn_status


def label():
    try:
        return check_vpn_status()
    except StatusUnavailable:
        return "VPN status unavailable"


if __name__ == "__main__":
    print(label())
