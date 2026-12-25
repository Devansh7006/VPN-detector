# How the detector makes its decision

## Local decision

1. Read interface state and addresses once via psutil. Ignore hardware addresses, loopback, link-local, multicast and unspecified IPs. No packet capture, peer probes or public address queries.
2. Prefer an explicit active OS VPN profile when available. An installed app or disconnected profile does not qualify.
3. Otherwise require a live interface with a usable address. Look for known tunnel types, bounded adapter names or driver descriptions. Exclude common bridge, VM and container link types where the OS reports them.
4. Look for relevant routes on that interface, including split and policy routes. Exclude self-address routes and scoped macOS default routes that can occur on idle system tunnels. If corresponding route tables are available but show no qualifying routes, do not count the adapter. Route presence does not confirm successful delivery.
5. If optional OS utilities are missing or time out, fall back to distinctive product names, recognized secure tunnel types or a typed point-to-point tun device. Generic utun and TAP names alone are insufficient. A failed primary adapter read or inconsistent address snapshot raises an error.

On Linux the detector reads active NetworkManager VPN profiles where available, plus iproute2 JSON for link kinds and both IP families across routing tables. On macOS it reads scutil network connections and netstat routes. On Windows it reads current and all-user VPN profiles, active adapter descriptions and routes through a fixed noninteractive PowerShell command. Only the final label leaves the MCP tool. Local commands are optional and time bounded.

## Why the rules differ from the legacy diagnostic API

In the original VPN-detector checkout ec88e87, backend/signatures.py could mark a hosting network, a proxy flag or the presence of a listed adapter as a VPN. The first status tool relied heavily on names. This release deliberately excludes DNS resolver choice, ISP, standalone MTU, foreign location, hosting status and generic proxy flags. They are common in ordinary networks. A DNS-only Cloudflare setup, for instance, does not establish a device traffic tunnel.

## What public documentation supports

| Public source | Implication for detection |
|---|---|
| [WireGuard](https://www.wireguard.com/quickstart/) and [Linux TUN/TAP](https://www.kernel.org/doc/html/latest/networking/tuntap.html) | Inspect OS device type when possible. A generic virtual device alone is ambiguous. |
| [OpenVPN 2.6](https://openvpn.net/community-docs/community-articles/openvpn-2-6-manual/) | Traffic can use more specific routes while the original default remains. Inspect split routes too. |
| [NetworkManager](https://networkmanager.pages.freedesktop.org/NetworkManager/NetworkManager/nmcli.html), [Microsoft VPN profiles](https://learn.microsoft.com/en-us/powershell/module/vpnclient/get-vpnconnection), [macOS scutil manual](https://www.manpagez.com/man/8/scutil/) | Distinguish a configured service from a currently active connection. |
| [Cloudflare client modes](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/configure/modes/) | DNS-only and proxy modes have different scope from traffic tunneling. |
| [Proton VPN Stealth](https://protonvpn.com/blog/stealth-vpn-protocol), [NordVPN](https://support.nordvpn.com/hc/en-us/articles/19615332252561), [ExpressVPN Lightway](https://www.expressvpn.com/lightway) | Transport behavior varies and some products obscure recognizable network patterns. Prefer local OS evidence without guessing a protocol from traffic. |
| [Tailscale userspace mode](https://tailscale.com/docs/concepts/userspace-networking) | Some configurations function as application proxies with no visible tunnel adapter. |
| [MaxMind Anonymous IP](https://dev.maxmind.com/geoip/docs/databases/anonymous-ip/) | A registered anonymous VPN range is a specific flag. A hosting provider or proxy alone does not establish VPN usage. |

These are public references and engineering inferences. They do not disclose private provider rules. Product-name matches are heuristics, not certification by those providers.

## What can still go wrong

- Router VPNs and upstream gateways can look exactly like normal Wi-Fi to the device.
- Some browser-only services, app-specific tunnels, IPsec policies and custom drivers may have no recognized interface or profile.
- A mesh network can be active while the browser still uses the ordinary ISP. A stale interface can retain an address and routes after the peer stops responding.
- A virtual interface with a qualifying route may support another network service. Missing OS tools, restricted permissions and localized output can reduce coverage.
- A website can see a shared public address. Database entries can be missing, delayed or reassigned. The 30-day cutoff is a local freshness rule, not a vendor guarantee.

No result establishes identity, intent, encryption, full traffic protection or a live handshake. Do not use the labels as access-control decisions.
