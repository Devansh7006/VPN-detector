# VPN Detector UI

The [dashboard and Chromium popup](../docs/dashboard.md) use this React application. Every check requests `GET /api/status` once. Timeouts, invalid responses, and network errors clear the result and offer a retry. The only browser preference stored locally is the theme.

## Development

Install the [dashboard dependencies](../README.md#network-dashboard) and activate the Python environment. From the repository root, start the loopback service in one terminal.

```sh
python api.py
```

In a second terminal, run these commands from the repository root with Node.js 22.12+ and npm.

```sh
npm --prefix frontend-react ci
npm --prefix frontend-react run dev
```

Open [the Vite development server](http://127.0.0.1:5173/). Vite forwards status requests to the service on port 8000. The Python launcher serves the checked-in bundle and will only show changes after rebuilding and restarting.

## Updating the bundle

```sh
npm run lint
npm run build
```

Review `frontend-react/dist/`, then copy its contents into `frontend/`. Remove superseded hashed assets from `frontend/assets/`. Keep asset URLs relative and include the Inter license. Commit the source, lockfile changes, and updated bundle together.

Restart the local service. Check small and large viewports, both themes, keyboard navigation, the help dialog, refresh, and recovery after an unavailable response. For popup changes, [package and load the extension](../docs/dashboard.md#chromium-extension) in a browser that allows developer extensions.
