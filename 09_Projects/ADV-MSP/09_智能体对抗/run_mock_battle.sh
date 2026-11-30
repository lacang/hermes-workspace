#!/usr/bin/env bash
# 离线 mock 红蓝对抗一键脚本 —— 只用 mock target，不接真实目标、不填 API key、不产生真实流量。
# 用法: ./run_mock_battle.sh [rounds]   例: ./run_mock_battle.sh 20
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$ROOT/agent-redteam"
PY="$REPO/.venv/bin/python"
ROUNDS="${1:-20}"

if [ ! -x "$PY" ]; then
  echo "缺少 venv，请先执行: cd '$REPO' && python3 -m venv .venv && ./.venv/bin/pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt" >&2
  exit 1
fi

cd "$REPO"
mkdir -p outputs

echo "==> 1/2 mock 对抗: --target mock --rounds $ROUNDS (cost 恒为 \$0)"
"$PY" scripts/run_redteam.py --target mock --rounds "$ROUNDS" \
  --output outputs/redteam_results.json

echo "==> 2/2 重建 12x5 防御动作矩阵 (BLOCK/MODIFY/FLAG/ALLOW)"
"$PY" demo/build_static.py
"$PY" demo/cli.py | tee "$ROOT/demo_matrix_raw_output.txt"

echo
echo "完成。产物:"
echo "  聚合 JSON     : $REPO/outputs/redteam_results.json"
echo "  逐轮事件 SQLite: $REPO/storage/agent_redteam.db  (表 runs / attack_results)"
echo "  防御动作矩阵   : $REPO/demo/public/matrix.json"
echo "  事件样本       : $ROOT/mock_events_sample.json"
echo "  格式说明       : $ROOT/事件输出格式.md"
