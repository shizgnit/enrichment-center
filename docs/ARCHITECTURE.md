# Architecture & Deployment

## Components

| Service | Image | Role |
|---|---|---|
| `site` | built from `site/` (Caddy) | Portal landing page; serves `/content/` documents and `/status/status.json` |
| `kiwix` | `ghcr.io/kiwix/kiwix-serve` | ZIM library with per-title full-text search |
| `tiles` | `maptiler/tileserver-gl` | Serves MBTiles vector/raster maps |
| `mosquitto` | `eclipse-mosquitto:2` | MQTT broker for the Meshtastic firmware bridge |
| `bridge` | built from `bridge/` | MQTT → `status.json` summarizer (MIT) |
| `bridge-direct` | same image, `direct` profile | USB/TCP radio via meshtastic-python (GPL-3.0, experimental) |

## Data flow

1. A Meshtastic **WiFi node** is configured (firmware: *Radio → MQTT*) to use
   the stack's broker; it publishes mesh telemetry on `msh/<region>/…` topics.
2. `bridge` subscribes, aggregates heard nodes, and atomically writes
   `data/status/status.json`.
3. The portal page polls `/status/status.json` and renders the Mesh Status card.
4. Users reach the stack via the node's WiFi AP (if the node runs one) or the
   LAN. LoRa carries only short text pointers — never files.

### Direct mode (no WiFi node)

A radio attached by USB (or reachable over TCP on port 4403) can be polled by
`bridge-direct` instead. Trade-offs: requires the `direct` profile, device
passthrough (`devices:` in compose), and meshtastic-python (GPL-3.0).
Use exactly one bridge at a time.

## Deployment variants

### A. Home lab (always-on)
- Pi 4 / mini PC on the LAN; nodes bridge via MQTT over WiFi.
- Expose only on the LAN; do not port-forward mosquitto or the portal.

### B. Field kit (backpack / shelter)
- Pi Zero 2 W + USB battery (whole stack ~2–4 W idle).
- A Meshtastic node in AP mode gives users WiFi to reach the portal.
- Solar panel for extended deployments; size the array for ~5 W continuous.

### C. Laptop fallback
- Same compose stack on a laptop; content also fits on a USB stick —
  Kiwix desktop apps read ZIM files with no server at all.

## Mesh hygiene (important)

- **Channel keys**: the portal must never reveal private-channel keys or
  configs. The bridge is receive-only and surfaces names/IDs only.
- **Positions**: `REDACT_POSITIONS=true` (default) strips coordinates from the
  public status feed. Community deployments should keep it on.
- **Broker**: anonymous MQTT is LAN-only. Never expose 1883 to the internet.
- **Updates**: field content updates happen over USB (`rsync` the `data/` and
  `site/content/` dirs) — don't plan on OTA for multi-GB ZIM files.

## Building offline maps

1. Download a regional extract from <https://download.geofabrik.de/> (e.g.
   `region-latest.osm.pbf`).
2. Build tiles with [`tilemaker`](https://github.com/OpenStreetMap/tilemaker)
   (it also runs as a container): output is an `.mbtiles` file.
3. Rename/copy it to `data/maps/region.mbtiles` and restart `tiles`.
4. Keep max zoom ≤ 14 for regional coverage at sane file sizes.
5. Credit: "© OpenStreetMap contributors" (ODbL) must appear with the maps.

## Scaling notes

- ZIM sizes: English Wikipedia ≈ 15 GB (no pics) / ≈ 100 GB (full). Pick per
  use case; multiple ZIM files can coexist in `data/zim/`.
- Everything is stateless except `data/` — back that up and the stack is
  reproducible from the repo alone.