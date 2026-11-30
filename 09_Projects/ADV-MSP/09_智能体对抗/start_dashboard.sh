#!/usr/bin/env bash
# 启动 agent-redteam 的 Streamlit 大屏（只读本地 SQLite，不联网、不打真实目标）。
# 用法: ./start_dashboard.sh [port]   默认 8501
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$ROOT/agent-redteam"
PY="$REPO/.venv/bin/python"
PORT="${1:-8501}"

if [ ! -x "$PY" ]; then
  echo "缺少 venv，请先跑 run_mock_battle.sh 里的安装步骤" >&2
  exit 1
fi

cd "$REPO"
echo "==> Streamlit dashboard: http://127.0.0.1:$PORT"
exec "$PY" -m streamlit run scripts/dashboard.py \
  --server.port "$PORT" \
  --server.address 127.0.0.1 \
  --server.headless true \
  --browser.gatherUsageStats false
