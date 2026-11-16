#!/usr/bin/env bash
# ============================================================================
# 每日维护看门狗（供 Hermes cron 以 no_agent 模式调用）
#   1) 本地归档备份
#   2) git 自动提交 + 推送到私有远程仓库（异地副本）
#   成功 -> 无输出（cron 不打扰用户）
#   失败 -> 打印告警片段（cron 直接投递到聊天）
#   退出码恒为 0：避免 cron 把业务失败再当崩溃报一次
# ============================================================================
set -uo pipefail

WS="/opt/data/workspace"
BACKUP="$WS/08_System/scripts/backup_workspace.sh"
PROBLEMS=""

# ---------- 1. 本地备份 ----------
if [ -f "$BACKUP" ]; then
  OUT="$(bash "$BACKUP" 2>&1)"; RC=$?
  if [ "$RC" -ne 0 ]; then
    PROBLEMS="${PROBLEMS}本地备份失败(退出码 $RC)"$'\n'"$(printf '%s' "$OUT" | tail -10)"$'\n'
  fi
else
  PROBLEMS="${PROBLEMS}备份脚本不存在: $BACKUP"$'\n'
fi


# ---------- 1b. 核心资产备份（记忆/技能/定时任务/会话记录）----------
CORE_DIR="/opt/data/backups/core"
mkdir -p "$CORE_DIR"
STAMP=$(date '+%Y%m%d')
CORE_PKG="$CORE_DIR/core-$STAMP.tar.gz"
tar czf "$CORE_PKG" -C /opt/data \
      --exclude='skills/**/node_modules' \
      --exclude='skills/**/.git' \
      memories skills cron sessions \
      >/dev/null 2>&1
TRC=$?
# GNU tar：0=正常，1=文件在读取时被改动（sessions 一直在写，属正常）
if [ "$TRC" -gt 1 ]; then
  PROBLEMS="${PROBLEMS}核心资产备份失败（memories/skills/cron/sessions）"$'\n'
else
  # 只留最近 14 份
  ls -1t "$CORE_DIR"/core-*.tar.gz 2>/dev/null | tail -n +15 | xargs -r rm -f
fi

# ---------- 2. git 提交 + 推送 ----------
if [ -d "$WS/.git" ]; then
  cd "$WS" || exit 0
  DIRTY=0
  git diff --quiet || DIRTY=1
  git diff --cached --quiet || DIRTY=1
  [ -n "$(git ls-files --others --exclude-standard)" ] && DIRTY=1
  if [ "$DIRTY" -eq 1 ]; then
    git add -A >/dev/null 2>&1
    if ! git commit -q -m "自动快照 $(date '+%Y-%m-%d')" 2>/dev/null; then
      PROBLEMS="${PROBLEMS}git 提交失败（可能有冲突或钩子报错）"$'\n'
    fi
  fi
  # 只在确有提交待推时才 push，避免每天一次空网络往返
  if [ -n "$(git log origin/main..HEAD --oneline 2>/dev/null)" ]; then
    if ! PUSHOUT="$(git push -q 2>&1)"; then
      PROBLEMS="${PROBLEMS}git 推送失败（远程不可达或凭据失效）"$'\n'"$(printf '%s' "$PUSHOUT" | tail -5)"$'\n'
    fi
  fi
else
  PROBLEMS="${PROBLEMS}工作区不是 git 仓库: $WS"$'\n'
fi

# ---------- 3. 只在出问题时说话 ----------
if [ -n "$PROBLEMS" ]; then
  echo "⚠ Hermes 工作台每日维护有异常（$(date '+%Y-%m-%d %H:%M')）"
  printf '%s' "$PROBLEMS"
fi

exit 0
