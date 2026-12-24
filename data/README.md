# Runtime data (not committed — see .gitignore)

Layout (directories are created automatically):

- `zim/`       — drop Kiwix ZIM files here (served by the `kiwix` service on `:8081`)
- `maps/`      — put `region.mbtiles` here (served by the `tiles` service on `:8082`)
- `status/`    — `status.json` written by the bridge, served at `/status/status.json`
- `mosquitto/` — broker persistence state

Populate `zim/` and `maps/` before the first `make up`.
See [`site/content/MANIFEST.md`](../site/content/MANIFEST.md) for sources and
licensing, and [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md) for how to
build MBTiles from a Geofabrik extract.