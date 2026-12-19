import socket
import threading

import pytest

from monitor import CheckResult, check_host, parse_target, uptime_percent


def test_parse_target_valid():
    assert parse_target("example.com:443") == ("example.com", 443)


@pytest.mark.parametrize("bad", ["example.com", ":80", "host:abc", "host:0", "host:70000"])
def test_parse_target_invalid(bad):
    with pytest.raises(ValueError):
        parse_target(bad)


def test_check_host_up_against_local_server():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]
    threading.Thread(target=server.accept, daemon=True).start()
    result = check_host("127.0.0.1", port, timeout=2)
    server.close()
    assert result.up is True
    assert result.latency_ms is not None


def test_check_host_down_when_nothing_listens():
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()  # port is now free, so the connection is refused
    result = check_host("127.0.0.1", port, timeout=1)
    assert result.up is False
    assert result.error


def test_uptime_percent():
    ups = [CheckResult("h", 1, True, 1.0), CheckResult("h", 1, False, None, "x")]
    assert uptime_percent(ups) == 50.0
    assert uptime_percent([]) == 0.0
