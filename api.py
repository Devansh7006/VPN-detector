"""Compatibility entry point for the local, browser-free server."""

from backend.api import app
from run import main

__all__ = ["app"]

if __name__ == "__main__":
    main(open_browser=False)
