# How the detector makes its decision

The CLI, MCP server and Python applications call the same [decision function](../vpn_status.py). The [platform collector](../_vpn_platform.py) reads OS-specific evidence. No packet capture, third-party IP lookup or AI inference is involved in this decision.

| Platform | Evidence used when available |
| --- | --- |
| Windows | Connected user and system VPN profiles from `Get-VpnConnection`, active adapter descriptions and routes from PowerShell |
| macOS | Connected services from `scutil --nc list` and routes from `netstat -rn` |
| Linux | Active NetworkManager VPN profiles, kernel link types and IPv4/IPv6 routes across tables via `nmcli` and `ip` |

## Decision order

1. **Read interfaces.** The detector reads interface states and addresses with `psutil`. It ignores MAC addresses, loopback, unspecified, multicast and link-local addresses. If basic inspection fails, it reports an error.
2. **Check active profiles.** A connected OS VPN profile is sufficient for `Connected`. Merely installing a client or saving a profile is insufficient.
3. **Find tunnel candidates.** Otherwise, an interface must be up, have a usable IP and match a tunnel type, driver description or recognized name. The rules exclude known virtual bridges and container links. A custom-named Linux interface can qualify through its WireGuard link type.
4. **Check routes.** A qualifying route through a candidate counts, including routes to selected subnets. The detector skips self-address routes and certain idle macOS routes. If the route tables cover all its address families and there is no qualifying route, the candidate is rejected.
5. **Handle missing evidence.** If route information is incomplete, the detector accepts narrower signals such as a recognized product name, certain tunnel types or a point-to-point Linux TUN interface. A generic `utun` or `tap` name alone is insufficient. If no candidate qualifies, a usable snapshot produces `Not connected`. Inconsistent interface data can produce an error.

## Examples

Each example assumes there are no other active tunnels.

| Observation | Expected local result | Reason |
| --- | --- | --- |
| A work VPN routes only a private subnet | `Connected` | A split tunnel can carry selected traffic while the ordinary default route remains active. |
| A saved VPN profile is disconnected and its adapter is down | `Not connected` | Neither the saved profile nor an inactive adapter counts. |
| The only candidate is an idle macOS tunnel with a link-local address | `Not connected` | The interface has no usable address for this check. |
| The OS denies access to the interface snapshot | `VPN status unavailable` | An inspection error is kept separate from a negative result. |

## Signals excluded from the decision

DNS resolver choice, ISP, location, hosting status, MTU and generic proxy flags can all occur on ordinary connections. A DNS-only configuration, for example, can change name resolution without creating a VPN tunnel. The detector never infers a VPN from those signals.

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

These rules are based on public documentation and local observations. A product name match does not imply certification by a provider.

## What can still go wrong

- Router VPNs and upstream gateways can look exactly like normal Wi-Fi to the device.
- Some browser-only services, app-specific tunnels, IPsec policies and custom drivers may have no recognized interface or profile.
- A mesh network can be active while the browser still uses the ordinary ISP. A stale interface can retain an address and routes after the peer stops responding.
- A virtual interface with a qualifying route may support another network service. Missing OS tools, restricted permissions and localized output can reduce coverage.
- A website can see a shared public address. Database entries can be missing, delayed or reassigned. The 30-day cutoff is a local freshness rule, not a vendor guarantee.

No result establishes identity, intent, encryption, full traffic protection or a live handshake. Do not use the labels as access-control decisions.
