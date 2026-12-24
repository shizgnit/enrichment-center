#!/usr/bin/env python3
"""Enrichment Center mesh bridge — MQTT mode (default).

Subscribes to the Meshtastic firmware's MQTT bridge topics and maintains a
status.json summarizing heard nodes for the portal site.

Receive-only in v0.1 (publishing announcements back onto the mesh is on the
roadmap). Point your node's MQTT settings (firmware: Radio -> MQTT) at the
mosquitto service in this stack, and match MQTT_TOPIC_FILTER to your region
(e.g. msh/US/#). See:
https://meshtastic.org/docs/configuration/radio/mqtt/
"""

import json
import os
import signal
import sys
import time

import paho.mqtt.client as mqtt

from status_writer import NodeStore, write_status

MQTT_HOST = os.environ.get("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
TOPIC_FILTER = os.environ.get("MQTT_TOPIC_FILTER", "msh/#")
STATUS_FILE = os.environ.get("STATUS_FILE", "/status/status.json")
STATUS_INTERVAL = int(os.environ.get("STATUS_INTERVAL", "30"))
REDACT_POSITIONS = os.environ.get("REDACT_POSITIONS", "true").lower() != "false"

# Don't rewrite status.json more often than this, no matter how busy the mesh
MIN_WRITE_INTERVAL = 5

store = NodeStore(redact_positions=REDACT_POSITIONS)
dirty = False


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe(TOPIC_FILTER, qos=0)
        print(
            f"bridge: connected to {MQTT_HOST}:{MQTT_PORT}, subscribed to {TOPIC_FILTER}",
            flush=True,
        )
    else:
        print(f"bridge: connect failed: {reason_code}", flush=True)


def on_message(client, userdata, msg):
    global dirty
    try:
        payload = json.loads(msg.payload)
    except (ValueError, UnicodeDecodeError):
        return
    # The firmware JSON feed sometimes wraps the packet under "packet"
    candidates = [payload]
    if isinstance(payload.get("packet"), dict):
        candidates.append(payload["packet"])
    for candidate in candidates:
        store.absorb(candidate)
    dirty = True


def main() -> int:
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id="enrichment-center-bridge"
    )
    client.on_connect = on_connect
    client.on_message = on_message

    while True:
        try:
            client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
            break
        except OSError as exc:
            print(
                f"bridge: cannot reach broker {MQTT_HOST}:{MQTT_PORT}: {exc}; retrying in 10s",
                flush=True,
            )
            time.sleep(10)

    client.loop_start()

    stopping = {"flag": False}

    def shutdown(signum, frame):
        stopping["flag"] = True

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)

    last_write = 0.0
    while not stopping["flag"]:
        now = time.time()
        if (dirty and now - last_write >= MIN_WRITE_INTERVAL) or (
            now - last_write >= STATUS_INTERVAL
        ):
            write_status(STATUS_FILE, store.snapshot(f"mqtt:{TOPIC_FILTER}"))
            last_write = now
            dirty = False
        time.sleep(1)

    client.loop_stop()
    client.disconnect()
    return 0


if __name__ == "__main__":
    sys.exit(main())