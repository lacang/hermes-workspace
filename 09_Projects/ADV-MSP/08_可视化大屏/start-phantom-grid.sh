#!/usr/bin/env bash
# Reusable launcher for PHANTOM-GRID (Three.js 3D cyber-threat dashboard).
#   ./start-phantom-grid.sh                 -> http://127.0.0.1:5173
#   PORT=8080 ./start-phantom-grid.sh       -> custom port
#   HOST=127.0.0.1 ./start-phantom-grid.sh  -> loopback only
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$SCRIPT_DIR/phantom-grid"
PORT="${PORT:-5173}"
HOST="${HOST:-0.0.0.0}"

command -v node >/dev/null 2>&1 || { echo "ERROR: node not found in PATH"; exit 1; }
command -v npm  >/dev/null 2>&1 || { echo "ERROR: npm not found in PATH";  exit 1; }
[ -d "$PROJECT_DIR" ] || { echo "ERROR: project dir missing: $PROJECT_DIR"; exit 1; }

cd "$PROJECT_DIR"
if [ ! -d node_modules ]; then
  echo "[setup] node_modules missing -> npm install (first run only)"
  npm install --no-audit --no-fund
fi

echo "[start] PHANTOM-GRID -> http://127.0.0.1:${PORT}  (bind ${HOST})"
echo "[hint]  stop with Ctrl-C; verify with: curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:${PORT}/"

# vite.config.ts sets server.open=true; BROWSER=none suppresses auto-open in headless.
export BROWSER=none
exec npm run dev -- --host "$HOST" --port "$PORT"
