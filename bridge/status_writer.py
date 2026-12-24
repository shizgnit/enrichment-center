"""Shared node-state aggregation + atomic status.json writer.

Used by both bridge modes (MQTT and direct radio). The portal site polls
/status/status.json; keep this module small and dependency-free.
"""

import json
import os
import time

# Meshtastic portnums we summarize
NODEINFO_APP = "NODEINFO_APP"
POSITION_APP = "POSITION_APP"
TELEMETRY_APP = "TELEMETRY_APP"


class NodeStore:
    """Accumulates per-node info from mesh packets."""

    def __init__(self, redact_positions: bool = True):
        self.nodes = {}
        self.redact_positions = redact_positions

    def absorb(self, msg: dict) -> None:
        """Merge one decoded mesh message (dict) into the store."""
        if not isinstance(msg, dict):
            return
        node_id = msg.get("from")
        if not node_id:
            return

        node = self.nodes.setdefault(node_id, {"id": node_id})
        decoded = msg.get("decoded")
        if not isinstance(decoded, dict):
            # Some feeds pre-decode; look for a top-level user block
            user = msg.get("user")
            if isinstance(user, dict):
                self.apply_nodeinfo(node, user)
            return

        port = decoded.get("portnum", "")
        payload = decoded.get("payload")
        if not isinstance(payload, dict):
            return

        if port == NODEINFO_APP:
            self.apply_nodeinfo(node, payload)
        elif port == POSITION_APP:
            self.apply_position(node, payload)
        elif port == TELEMETRY_APP:
            self.apply_telemetry(node, payload)

        heard = msg.get("rx_time") or msg.get("timestamp")
        if heard:
            node["last_heard"] = heard

    def apply_nodeinfo(self, node: dict, payload: dict) -> None:
        for key in ("long_name", "short_name", "hw_model"):
            value = payload.get(key)
            if value:
                node[key] = value

    def apply_position(self, node: dict, payload: dict) -> None:
        if self.redact_positions:
            node["has_position"] = True
            return
        lat = payload.get("latitude_i") or payload.get("latitudeI") or payload.get("latitude")
        lon = payload.get("longitude_i") or payload.get("longitudeI") or payload.get("longitude")
        alt = payload.get("altitude")
        if lat is None or lon is None:
            return
        # latitude_i/longitude_i are int32 degrees * 1e-7
        scale = 1e-7 if (isinstance(lat, int) and abs(lat) > 1000) else 1.0
        node["position"] = {"latitude": lat * scale, "longitude": lon * scale, "altitude": alt}

    def apply_telemetry(self, node: dict, payload: dict) -> None:
        device = payload.get("device_metrics") or {}
        if "battery_level" in device:
            node["battery_level"] = device["battery_level"]
        if "voltage" in device:
            node["voltage"] = device["voltage"]

    def snapshot(self, source: str) -> dict:
        nodes = sorted(
            self.nodes.values(),
            key=lambda n: n.get("last_heard", 0),
            reverse=True,
        )
        return {
            "generated_at": int(time.time()),
            "source": source,
            "node_count": len(nodes),
            "nodes": nodes[:50],
        }


def write_status(path: str, snapshot: dict) -> None:
    """Atomically write the status snapshot (tmp file + rename)."""
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(snapshot, fh, indent=1)
    os.replace(tmp, path)