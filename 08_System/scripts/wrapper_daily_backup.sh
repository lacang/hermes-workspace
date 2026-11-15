#!/usr/bin/env bash
# ============================================================================
# 每日备份看门狗（供 Hermes cron 以 no_agent 模式调用）
#   成功 -> 无输出（cron 不打扰用户）
#   失败 -> 打印退出码与关键片段（cron 会把这段直接投递到聊天）
#   退出码恒为 0：避免 cron 把"备份失败"当成任务崩溃再报一次
# ============================================================================
set -uo pipefail

SCRIPT="/opt/data/workspace/08_System/scripts/backup_workspace.sh"

if [ ! -f "$SCRIPT" ]; then
  echo "⚠ 每日备份未执行：脚本不存在 $SCRIPT"
  exit 0
fi

OUT="$(bash "$SCRIPT" 2>&1)"
RC=$?

if [ "$RC" -ne 0 ]; then
  echo "⚠ Hermes 工作台每日备份失败（退出码 $RC，$(date '+%Y-%m-%d %H:%M')）"
  printf '%s\n' "$OUT" | tail -15
  exit 0
fi

# 成功：静默。想确认时看 /opt/data/backups/workspace/backup.log
exit 0
