"""Local launcher for the private dashboard."""

import os
import socket
import webbrowser
from threading import Timer

import uvicorn

HOST = "127.0.0.1"
PORT = 8000


def main(*, open_browser=True):
    from backend.api import app

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        if os.name == "nt":
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            listener.bind((HOST, PORT))
        except OSError:
            raise SystemExit(
                "Local dashboard port unavailable. Close any other instance."
            ) from None

        config = uvicorn.Config(
            app,
            host=HOST,
            port=PORT,
            proxy_headers=False,
            access_log=False,
            server_header=False,
            log_level="critical",
            ws="none",
            limit_concurrency=32,
        )
        print(
            "VPN Detector · http://localhost:8000/ · Press Ctrl+C to stop.", flush=True
        )
        if open_browser:
            timer = Timer(1, webbrowser.open, args=(f"http://{HOST}:{PORT}/",))
            timer.daemon = True
            timer.start()
        uvicorn.Server(config).run(sockets=[listener])


if __name__ == "__main__":
    main()
