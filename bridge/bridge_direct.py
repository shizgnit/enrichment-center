#!/usr/bin/env python3
"""EXPERIMENTAL — Enrichment Center mesh bridge, direct radio mode.

Talks to a Meshtastic radio directly (USB serial or WiFi TCP) using
meshtastic-python, instead of via the firmware MQTT bridge. Enable with:

    docker compose --profile direct up -d

Do NOT run alongside the MQTT-mode bridge (both write status.json).

License note: meshtastic-python is GPL-3.0, so this file is distributed
under GPL-3.0 as well (see repo README). The rest of the repo stays MIT.
"""

import os
import signal
import sys
import time

from status_writer import NodeStore, write_status

CONNECTION = os.environ.get("MESHTASTIC_CONNECTION", "tcp")
HOST = os.environ.get("MESHTASTIC_HOST", "")
TCP_PORT = int(os.environ.get("MESHTASTIC_TCP_PORT", "4403"))
DEVICE = os.environ.get("MESHTASTIC_DEVICE", "/dev/ttyUSB0")
STATUS_FILE = os.environ.get("STATUS_FILE", "/status/status.json")
STATUS_INTERVAL = int(os.environ.get("STATUS_INTERVAL", "30"))
REDACT_POSITIONS = os.environ.get("REDACT_POSITIONS", "true").lower() != "false"


def connect():
    if CONNECTION == "tcp":
        from meshtastic.tcp_interface import TCPInterface

        if not HOST:
            sys.exit("bridge-direct: set MESHTASTIC_HOST for tcp mode")
        return TCPInterface(HOST, TCP_PORT)

    from meshtastic.serial_interface import SerialInterface

    return SerialInterface(DEVICE)


def summarize(interface, store: NodeStore) -> None:
    nodes = getattr(interface, "nodes", None) or {}
    for node_num, node in nodes.items():
        if not isinstance(node, dict):
            continue
        user = node.get("user") or {}
        node_id = user.get("id") or f"!{node_num:08x}"
        entry = store.nodes.setdefault(node_id, {"id": node_id})
        store.apply_nodeinfo(entry, user)
        position = node.get("position")
        if isinstance(position, dict):
            store.apply_position(entry, position)


def main() -> int:
    store = NodeStore(redact_positions=REDACT_POSITIONS)

    interface = None
    while interface is None:
        try:
            interface = connect()
            print(f"bridge-direct: connected via {CONNECTION}", flush=True)
        except Exception as exc:  # radio not ready, wrong port, permissions...
            print(f"bridge-direct: cannot connect via {CONNECTION}: {exc}; retrying in 10s", flush=True)
            time.sleep(10)

    stopping = {"flag": False}

    def shutdown(signum, frame):
        stopping["flag"] = True

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)

    while not stopping["flag"]:
        try:
            summarize(interface, store)
            write_status(STATUS_FILE, store.snapshot(f"direct:{CONNECTION}"))
        except Exception as exc:
            print(f"bridge-direct: poll failed: {exc}", flush=True)
        time.sleep(STATUS_INTERVAL)

    try:
        interface.close()
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())