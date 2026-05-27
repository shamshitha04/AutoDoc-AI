import pytest

from utils.offline_guard import OfflineGuardError, enable_offline_guard


def test_offline_guard_blocks_requests():
    enable_offline_guard()
    try:
        import requests  # type: ignore
    except Exception:
        pytest.skip("requests not available")

    with pytest.raises(OfflineGuardError):
        requests.get("https://example.com")


def test_offline_guard_blocks_httpx():
    enable_offline_guard()
    try:
        import httpx  # type: ignore
    except Exception:
        pytest.skip("httpx not available")

    with pytest.raises(OfflineGuardError):
        httpx.get("https://example.com")


def test_offline_guard_blocks_socket():
    enable_offline_guard()
    import socket

    with pytest.raises(OfflineGuardError):
        socket.create_connection(("example.com", 80))
