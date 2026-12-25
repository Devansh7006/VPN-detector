# Dashboard and Chromium extension

[Start the dashboard](../README.md#network-dashboard) from the repository root. For the commands below, activate that environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell.

The dashboard checks once when it opens. Select **Check again** to refresh after changing your VPN. The timestamp records the last successful check. If a request fails, the page shows **Unavailable** and offers **Try again**. Only the theme preference persists in browser storage.

## Chromium extension

The Manifest V3 popup uses the same UI as the dashboard. Its only host permission is the local service on port 8000. It does not read the active tab, page content, or browsing history.

1. From the repository root, run `python scripts/package_extension.py`. The [packaging script](../scripts/package_extension.py) uses Python’s standard library and the checked-in UI bundle.
2. Extract `dist/vpn-detector-extension.zip` to a dedicated folder. Keep the extracted folder in place.
3. In Chrome, open `chrome://extensions`, enable **Developer mode**, choose **Load unpacked**, and select the extracted folder containing `manifest.json`. Managed browsers may restrict this option.
4. Keep the dashboard running, or use `python api.py` to start the service without opening a tab. Open the popup from the extensions menu to check the local device.

After updating the bundle, rebuild the ZIP, replace the extracted files, and reload the extension.

## Local HTTP API

The [FastAPI service](../backend/api.py) listens on loopback. Run only one launcher at a time. Use it on a trusted single-user computer because other local processes can request the label. Keep the service off public networks.

```sh
curl --fail http://localhost:8000/api/status
```

| HTTP response | Meaning |
| --- | --- |
| `200` with `{"status":"Connected"}` | A qualifying VPN was found. |
| `200` with `{"status":"Not connected"}` | No qualifying VPN was found. |
| `503` | Inspection failed or a check is already in progress. Retry later. |

Use `GET /api/status` without parameters, a body, or credentials. Responses disable caching. A client should treat any error or unexpected payload as unavailable.

## Troubleshooting

- **The popup is unavailable.** Open the [local dashboard](http://localhost:8000/) in a tab. If it fails to open, start the service. If the dashboard works, verify the extension has permission to contact the local service.
- **Port 8000 is busy.** Stop any earlier dashboard instance before starting another. The popup expects this port.
- **The label differs from the VPN app.** Refresh after the operating system finishes updating its routes. See the [limits of local detection](../vpn-mcp/docs/DETECTION.md#what-can-still-go-wrong).

[Privacy](../PRIVACY.md) · [React development](../frontend-react/README.md) · [Back to VPN Detector](../README.md)
