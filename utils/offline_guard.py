from __future__ import annotations

import socket
from typing import Any, Callable


class OfflineGuardError(RuntimeError):
    pass


def enable_offline_guard() -> None:
    _patch_requests()
    _patch_httpx()
    _patch_urllib()
    _patch_socket()


def _is_localhost(host: str | None) -> bool:
    return host in {"localhost", "127.0.0.1", "::1"}


def _raise_offline_error(host: str | None = None, *args: Any, **kwargs: Any) -> None:
    if host and _is_localhost(host):
        return
    raise OfflineGuardError("Network calls are blocked in offline mode.")


def _patch_requests() -> None:
    try:
        import requests
        from urllib3.connection import HTTPConnection
    except Exception:
        return

    original_connect = HTTPConnection.connect

    def patched_connect(self, *args, **kwargs):
        if not _is_localhost(self.host):
            raise OfflineGuardError(f"Network call to {self.host} blocked in offline mode.")
        return original_connect(self, *args, **kwargs)

    HTTPConnection.connect = patched_connect


def _patch_httpx() -> None:
    try:
        import httpx
    except Exception:
        return

    original_init = httpx.Client.__init__

    def patched_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        # We can't easily patch the request method to check host without more complexity,
        # so we'll rely on the socket patch below for httpx as well.

    # httpx usually uses httpcore, which uses socket.
    pass


def _patch_urllib() -> None:
    try:
        import urllib.request
    except Exception:
        return

    original_urlopen = urllib.request.urlopen

    def patched_urlopen(*args, **kwargs):
        raise OfflineGuardError("Network calls via urllib are blocked in offline mode.")

    urllib.request.urlopen = patched_urlopen


def _patch_socket() -> None:
    original_create_connection = socket.create_connection
    original_connect = socket.socket.connect

    def patched_create_connection(address, *args, **kwargs):
        host, port = address
        if not _is_localhost(host):
            raise OfflineGuardError(f"Network call to {host} blocked in offline mode.")
        return original_create_connection(address, *args, **kwargs)

    def patched_connect(self, address, *args, **kwargs):
        if isinstance(address, tuple):
            host = address[0]
            if not _is_localhost(host):
                raise OfflineGuardError(f"Network call to {host} blocked in offline mode.")
        return original_connect(self, address, *args, **kwargs)

    socket.create_connection = patched_create_connection
    socket.socket.connect = patched_connect
