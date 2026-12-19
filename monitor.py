"""Network Host Monitor.

Checks whether TCP services are reachable, logs the result with latency,
and prints an uptime summary.

Usage:
    python monitor.py --hosts example.com:443 8.8.8.8:53 --rounds 3 --interval 2
"""
import argparse
import logging
import socket
import time
from dataclasses import dataclass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler("monitor.log"), logging.StreamHandler()],
)
log = logging.getLogger("monitor")


@dataclass
class CheckResult:
    host: str
    port: int
    up: bool
    latency_ms: float | None
    error: str | None = None


def parse_target(text):
    """Turn 'host:port' into (host, port). Raises ValueError on bad input."""
    host, sep, port = text.rpartition(":")
    if not sep or not host:
        raise ValueError(f"target must look like host:port, got {text!r}")
    if not port.isdigit() or not (1 <= int(port) <= 65535):
        raise ValueError(f"invalid port in {text!r}")
    return host, int(port)


def check_host(host, port, timeout=3.0):
    """Try a TCP connection and return a CheckResult."""
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            latency = (time.perf_counter() - start) * 1000
            return CheckResult(host, port, True, round(latency, 1))
    except OSError as exc:  # covers timeouts, refused connections, DNS errors
        return CheckResult(host, port, False, None, str(exc))


def uptime_percent(results):
    if not results:
        return 0.0
    return round(100 * sum(r.up for r in results) / len(results), 1)


def run(targets, rounds, interval):
    history = {t: [] for t in targets}
    for i in range(rounds):
        for target in targets:
            host, port = parse_target(target)
            result = check_host(host, port)
            history[target].append(result)
            if result.up:
                log.info("UP   %s latency=%sms", target, result.latency_ms)
            else:
                log.warning("DOWN %s error=%s", target, result.error)
        if i < rounds - 1:
            time.sleep(interval)
    print("\nUptime summary")
    for target, results in history.items():
        print(f"  {target}: {uptime_percent(results)}% over {len(results)} checks")


def main():
    parser = argparse.ArgumentParser(description="TCP host monitor")
    parser.add_argument("--hosts", nargs="+", required=True, help="host:port entries")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--interval", type=float, default=2.0)
    args = parser.parse_args()
    for target in args.hosts:
        parse_target(target)  # fail fast on bad input
    run(args.hosts, args.rounds, args.interval)


if __name__ == "__main__":
    main()
