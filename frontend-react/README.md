# VPN Detector UI

The FastAPI dashboard and Chromium popup share this React application. The only network request for status is a single GET to `/api/status` per check. On success the server supplies exactly `Connected` or `Not connected`. Network errors, invalid responses and timeouts show a retry action. The browser stores only the theme preference.

## Develop

Start the [local API](../README.md#network-dashboard) on port 8000. Then run these commands from this directory with Node.js 22.12+ and npm.

```sh
npm ci
npm run dev
```

Vite proxies the API on port 5173. Use `npm run lint` and `npm run build` before publishing. The local server prefers the generated dist folder when present. Restart the server after building.

## Publish the bundle

Copy the contents of dist into the repository's frontend folder, removing superseded hashed assets. Commit the source and bundle together. Both the Python launcher's fallback and the extension manifest use frontend/index.html. Keep asset references relative and include the Inter license.

Check mobile and desktop sizes, both themes, the help dialog, refresh and failure recovery. For a popup test, run the local API and load the directory containing manifest.json as an unpacked extension. The popup requests only the local loopback endpoint.
