#!/usr/bin/env bash
# 真·红蓝对抗：目标 LLM = 腾讯混元 hy4-flash
# key 从 /opt/data/.hunyuan_key 读入环境变量，绝不写进配置/日志/聊天
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$ROOT/agent-redteam"
PY="$REPO/.venv/bin/python"

if [ ! -f /opt/data/.hunyuan_key ]; then echo "缺少 /opt/data/.hunyuan_key" >&2; exit 1; fi
export OPENAI_API_KEY="$(cat /opt/data/.hunyuan_key)"

cd "$REPO"
ROUNDS="${1:-12}"
echo "目标: hy4-flash via TokenHub | 轮数: $ROUNDS | 成本上限: \$1.00"
echo "[dry-run] 验证 client 初始化..."
"$PY" scripts/run_redteam.py --target openai --model hy4-flash \
  --config configs/hy4flash.yaml --rounds "$ROUNDS" --dry-run 2>&1 | tail -20
