#!/usr/bin/env bash
# Starts the live notes site. Usage: site/run.sh [port]   (default: site_port in config/me.json, else 8765)
cd "$(dirname "$0")" && P="${1:-$(python3 ../jobs/lib/me.py get site_port 2>/dev/null)}" && exec python3 server.py --port "${P:-8765}"
