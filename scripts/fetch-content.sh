#!/usr/bin/env bash
# Download public-domain reference documents into site/content/pdfs/.
#
# Best-effort: official URLs move around; every failure is a warning, not a
# fatal error. Each download must correspond to an entry in
# site/content/MANIFEST.md — update the fetch log there afterwards.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/site/content/pdfs"
mkdir -p "$OUT"

fetch() {
  local url="$1" dest="$2"
  if [[ -s "$OUT/$dest" ]]; then
    echo "skip (exists): $dest"
    return 0
  fi
  echo "fetch: $dest"
  if ! curl -fL --retry 3 --connect-timeout 15 -o "$OUT/$dest" "$url"; then
    echo "WARN: failed to fetch $url — find the current URL at the source site" >&2
    rm -f "$OUT/$dest"
    return 0
  fi
}

# --- U.S. government works (public domain) --------------------------------

# HHS/CDC nuclear detonation guidance
fetch "https://remm.hhs.gov/PlanningGuidanceNuclearDetonation.pdf" \
  "nuclear-detonation-guidance.pdf"

# FEMA "Are You Ready?" citizen preparedness guide.
# If this URL 404s, get the current one from https://www.ready.gov/
fetch "https://www.ready.gov/sites/default/files/2020-05/are-you-prepared-guide.pdf" \
  "are-you-ready-guide.pdf"

# --- Fetch manually (indexes move; see MANIFEST.md) ------------------------
#
# USDA NCHFP canning guides (7 volumes):
#   https://nchfp.uga.edu/publications/complete_publications.html
# US Army ATP 3-05.70 / FM 21-76 Survival:
#   https://www.armypubs.army.mil/  (search "ATP 3-05.70")
# NWS hazard sheets (incl. Spanish editions):
#   https://www.weather.gov/  /  https://www.nws.noaa.gov/

echo
echo "Done. Review $OUT and update the fetch log in site/content/MANIFEST.md."