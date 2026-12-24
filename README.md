# Enrichment Center

> *"This Enrichment Center is committed to the well-being of all members of the community."*

**Enrichment Center** is a containerized, offline-first knowledge portal for
[Meshtastic](https://meshtastic.org) mesh networks — a *library in a box* for
emergency-preparedness / SHTF scenarios. One `docker compose` stack bundles:

| Service | What it is | Default port |
|---|---|---|
| `site` | Aperture-branded static portal + document library | `8080` |
| `kiwix` | Full-text searchable offline library (Wikipedia, iFixit, Gutenberg, …) via ZIM files | `8081` |
| `tiles` | Offline OpenStreetMap tiles (MBTiles) | `8082` |
| `mosquitto` | MQTT broker for the Meshtastic firmware bridge | `1883` |
| `bridge` | Summarizes mesh nodes into `status.json` shown on the portal | — |

Part of an **Aperture Science**-themed home network (GLaDOS, the *Aperture
Science Labs* access points, …). The Enrichment Center is what GLaDOS points
people to when the internet stops working.

## Why

When the internet — or at least the *useful* internet — goes down, a community
still needs survival and first-aid knowledge, repair manuals, local maps, and a
way to see who is on the local mesh. All of that fits on a few watts of compute
and a LoRa radio, **as long as the content is public-domain or open-licensed**.
This repo is opinionated about that: see
[`site/content/MANIFEST.md`](site/content/MANIFEST.md) for the content policy
and source list.

## Architecture

```mermaid
flowchart LR
    subgraph Mesh["LoRa mesh (off-grid)"]
        N1[Meshtastic node] --- N2[Meshtastic node] --- N3[Meshtastic node]
    end
    N1 -- "WiFi MQTT bridge (firmware)" --> MQ[mosquitto]
    MQ --> B[bridge]
    B -- status.json --> SITE
    subgraph Stack["docker compose stack (Pi / home server / field kit)"]
        SITE["site — Caddy portal"]
        KIWIX["kiwix-serve — ZIM library"]
        TILES["tileserver-gl — offline maps"]
    end
    USERS((phones / laptops)) -- "node WiFi AP or LAN" --> SITE
    USERS --> KIWIX
    USERS --> TILES
```

LoRa packets are tiny (~200 bytes): **never try to ship files over the mesh.**
The mesh carries short pointers ("info at http://10.x.x.x") and status; the
bulk knowledge lives on the portal. See
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for deployment variants, power
notes, and mesh-hygiene rules.

## Quick start

```bash
git clone https://github.com/shizgnit/enrichment-center && cd enrichment-center
cp .env.example .env
make fetch-content     # optional: download public-domain reference PDFs
make build
make up                # http://localhost:8080
```

Then drop content in:

- **ZIM files** → `data/zim/` (browse <https://browse.library.kiwix.org/>)
- **Map tiles** → `data/maps/region.mbtiles` (Geofabrik extract → `tilemaker`, see MANIFEST)
- **Documents** → `site/content/pdfs/`

## Hardware (field kit)

| Item | Example | Notes |
|---|---|---|
| Compute | Raspberry Pi 4 / Zero 2 W | arm64; a Zero 2 W handles site + kiwix fine |
| Radio | Any Meshtastic node (Heltec V3, T-Beam, RAK…) | WiFi node for MQTT mode, or USB for the `direct` profile |
| Power | USB battery + solar panel | The whole stack idles around 2–4 W on a Pi |
| Storage | 64 GB+ SD/SSD | ZIM files dominate (Wikipedia ≈ 15 GB no-pics, ≈ 100 GB full) |

## Content policy (short version)

1. Public-domain or open-licensed sources only; record license per item in the MANIFEST.
2. No copyrighted commercial handbooks.
3. No weapons/explosives instructions; no unvetted medical advice presented as such.
4. Verify every download against its official source.

## Roadmap

- [ ] Bridge: publish *to* the mesh (announce portal URL, node status)
- [ ] Bridge: `direct` profile hardening (USB hotplug, reconnects)
- [ ] Search landing page federating Kiwix + the document library
- [ ] Content freshness checker (diff against official sources)
- [ ] Multi-language packs (ES/… hazard guidance)
- [ ] Signed, versioned content bundles for field updates over USB

## License

- **Code**: MIT — see [LICENSE](LICENSE).
- **Content**: per-source, see [site/content/MANIFEST.md](site/content/MANIFEST.md).
  `bridge/bridge_direct.py` is GPL-3.0 (it links against GPL-3.0
  meshtastic-python); the rest of the code stays MIT.

*We do what we must, because we can.*