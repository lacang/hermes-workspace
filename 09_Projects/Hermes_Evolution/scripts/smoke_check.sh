#!/usr/bin/env bash
# 只读冒烟检查（升级/回滚后由人工执行，不在 cron 内自动跑）
set -uo pipefail
echo "=== 冒烟清单 ==="
echo "[1] 版本"; hermes --version 2>&1 | head -3
echo "[2] Cron 结构"; python3 /opt/data/workspace/09_Projects/Hermes_Evolution/scripts/inspect_jobs.py 2>&1 | head -8
echo "[3] 生产 config 关键键"; grep -nE "checkpoint_required|cache_ttl|backup_keep" /opt/data/config.yaml 2>&1 | head -6
echo "[4] 知识库 DB 可读"; python3 /opt/data/workspace/09_Projects/Hermes_Evolution/scripts/cost_probe2.py 2>&1 | head -5
echo "[5] 缓存日志仍命中"; grep -c "cache=" /opt/data/logs/agent.log 2>/dev/null || true
echo "以上为只读检查，不改变任何生产状态。"
