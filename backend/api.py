"""Loopback-only dashboard with one read-only, status-only endpoint."""

import re
import sys
from ipaddress import ip_address
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "vpn-mcp"))
from vpn_status import CONNECTED, DISCONNECTED, UNAVAILABLE, check_vpn_status

app = FastAPI(
    title="VPN Detector",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    redirect_slashes=False,
)
_busy = Lock()
HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'none'; script-src 'self'; style-src 'self'; "
        "img-src 'self'; font-src 'self' data:; connect-src 'self'; "
        "base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
    ),
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}
LOCAL_HOST = re.compile(r"(?:localhost|127\.0\.0\.1|\[::1\])(?::[0-9]{1,5})?")
EXTENSION = re.compile("chrome-extension://[a-p]{32}")


def _local_request(request: Request) -> bool:
    try:
        if not request.client or not ip_address(request.client.host).is_loopback:
            return False
    except ValueError:
        return False
    host = request.headers.get("host", "").lower()
    if not LOCAL_HOST.fullmatch(host):
        return False
    origin = request.headers.get("origin")
    extension = bool(origin and EXTENSION.fullmatch(origin))
    if origin and not extension and origin != f"http://{host}":
        return False
    if extension:
        # Authorized Chromium extensions perform privileged fetches without CORS.
        return request.url.path == "/api/status"
    return request.headers.get("sec-fetch-site") in {None, "same-origin", "none"}


@app.middleware("http")
async def privacy_boundary(request: Request, call_next):
    if not _local_request(request):
        return Response(status_code=403, headers=HEADERS)
    if request.scope.get("query_string"):
        return Response(status_code=400, headers=HEADERS)
    try:
        response = await call_next(request)
    except Exception:  # noqa: BLE001 - redact all failures at the HTTP boundary
        # Never pass a filesystem path or native error into a response or traceback.
        return Response(status_code=500, headers=HEADERS)
    response.headers.update(HEADERS)
    return response


def unavailable():
    return JSONResponse({"detail": UNAVAILABLE}, status_code=503)


@app.get("/api/status")
def local_status():
    """Allow only one local snapshot at a time. Never cache a previous result."""
    if not _busy.acquire(blocking=False):
        return unavailable()
    try:
        value = check_vpn_status()
        if type(value) is str and value in (CONNECTED, DISCONNECTED):
            return {"status": value}
        return unavailable()
    except Exception:  # noqa: BLE001 - redact all failures at the HTTP boundary
        return unavailable()
    finally:
        _busy.release()


def dashboard_files():
    # Read only the current build's known assets, never a path supplied by a request.
    root = BASE / "frontend"
    index = (root / "index.html").read_bytes()
    files = {"/": (index, "text/html"), "/index.html": (index, "text/html")}
    for name, mime in [
        ("favicon.svg", "image/svg+xml"),
        ("Inter-LICENSE.txt", "text/plain"),
    ]:
        files["/" + name] = ((root / name).read_bytes(), mime)
    for name in re.findall(r'"\./(assets/[A-Za-z0-9_-]+\.(?:js|css))"', index.decode()):
        mime = "text/css" if name.endswith(".css") else "text/javascript"
        files["/" + name] = ((root / name).read_bytes(), mime)
    return files


FILES = dashboard_files()


@app.get("/{path:path}")
async def static_content(path: str):
    asset = FILES.get("/" + path)
    if asset is None:
        return Response(status_code=404)
    content, media_type = asset
    return Response(content, media_type=media_type)
