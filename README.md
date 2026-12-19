# Network Host Monitor

A command-line tool, written in Python, that checks whether network services are reachable, logs latency, and reports uptime.

## Features
- TCP connectivity checks against any `host:port`
- Latency measurement in milliseconds
- Timestamped logging to `monitor.log` and the console
- Handles timeouts, refused connections and DNS failures without crashing
- Uptime percentage summary per target
- Input validation for targets

## Run it
```bash
python monitor.py --hosts example.com:443 8.8.8.8:53 --rounds 3 --interval 2
```

## Test it
```bash
pip install pytest
pytest -v
```
The tests start a local server to check the "up" case and use a closed port to check the "down" case.

## Tech
Python (socket, argparse, logging, dataclasses), pytest
