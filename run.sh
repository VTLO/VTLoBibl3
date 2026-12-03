#!/usr/bin/env bash
# Usage : ./run.sh [chemin/du/zip]   — reconstruit toute la chaîne VTLoBibl3
set -euo pipefail
cd "$(dirname "$0")"
ZIP="${1:-input/awesome-scalability.zip}"; W=build; rm -rf "$W"; mkdir -p "$W" dist
PY="python3 -I"
$PY pipeline/01_extract.py "$ZIP" "$W/src"
$PY pipeline/02_parse.py "$W/src/README.md" "$W/raw.json"
$PY pipeline/03_enrich.py "$W/raw.json" "$W/enriched.json"
$PY pipeline/04_playbooks.py "$W/enriched.json" "$W/playbooks.json"
$PY pipeline/05_export_db.py "$W/enriched.json" "$W/playbooks.json" dist
$PY pipeline/07_build_app.py "$W/src"
$PY pipeline/06_validate.py "$W/src"
$PY -m unittest discover -s tests -q
echo "✔ VTLoBibl3 prêt : dist/index.html (ouvrir dans un navigateur) + dist/vtlobibl3.sqlite"
