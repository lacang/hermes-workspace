#!/usr/bin/env bash
# ============================================================================
# Hermes 工作台备份脚本
#   用法：  bash backup_workspace.sh [备份目录]
#   默认：  源 /opt/data/workspace     目标 /opt/data/backups/workspace
#
#   行为：只读源目录，只写入目标目录；不改源、不删旧备份、不联网。
#   退出码：0 成功 / 1 源不存在 / 2 归档失败 / 3 完整性校验失败 / 4 目标不可写
# ============================================================================
set -uo pipefail

SRC="${WORKSPACE_DIR:-/opt/data/workspace}"
DEST="${1:-${BACKUP_DIR:-/opt/data/backups/workspace}}"
STAMP="$(date +%Y%m%d-%H%M%S)"
ARCHIVE="$DEST/workspace-$STAMP.tar.gz"
LOG="$DEST/backup.log"

say() { printf '%s\n' "$*"; }
die() { printf '失败：%s\n' "$*" >&2; exit "${2:-1}"; }

# ---------- 0. 前置检查 ----------
[ -d "$SRC" ]        || die "源目录不存在：$SRC" 1
[ -r "$SRC" ]        || die "源目录不可读：$SRC" 1
mkdir -p "$DEST" 2>/dev/null || die "无法创建备份目录：$DEST" 4
[ -w "$DEST" ]       || die "备份目录不可写：$DEST" 4

command -v tar  >/dev/null || die "未找到 tar" 2
command -v gzip >/dev/null || die "未找到 gzip" 2

# 不覆盖已有备份：同秒重名直接退出，绝不覆盖
if [ -e "$ARCHIVE" ]; then
  die "目标文件已存在，拒绝覆盖：$ARCHIVE" 2
fi

# ---------- 1. 统计源 ----------
FILE_COUNT="$(find "$SRC" -type f | wc -l)"
SRC_SIZE="$(du -sh "$SRC" 2>/dev/null | cut -f1)"

say "=== Hermes 工作台备份 ==="
say "源目录    : $SRC"
say "文件数    : $FILE_COUNT"
say "源大小    : $SRC_SIZE"
say "目标归档  : $ARCHIVE"
say ""

# ---------- 2. 打包 ----------
say "[1/4] 打包中…"
# -C 父目录 + 相对路径，恢复时不会带着 /opt/data 这层绝对路径
if ! tar -czf "$ARCHIVE" -C "$(dirname "$SRC")" "$(basename "$SRC")" 2>"$DEST/.tarerr"; then
  ERRTXT="$(tail -3 "$DEST/.tarerr" 2>/dev/null)"
  rm -f "$ARCHIVE" "$DEST/.tarerr" 2>/dev/null
  die "tar 打包失败：$ERRTXT" 2
fi
rm -f "$DEST/.tarerr" 2>/dev/null

[ -s "$ARCHIVE" ] || die "归档文件为空" 2

# ---------- 3. 完整性校验 ----------
say "[2/4] 校验归档完整性…"
# 3a 能否完整列出目录（gzip + tar 结构完好）
if ! tar -tzf "$ARCHIVE" >/dev/null 2>&1; then
  die "归档无法完整读取，可能已损坏：$ARCHIVE" 3
fi
# 3b 归档内条目数与源文件数是否一致
ARCH_COUNT="$(tar -tzf "$ARCHIVE" 2>/dev/null | grep -vc '/$')"
if [ "$ARCH_COUNT" -lt "$FILE_COUNT" ]; then
  die "条目数少于源文件数（源 $FILE_COUNT / 归档 $ARCH_COUNT），备份不完整" 3
fi
# 3c 生成校验和
SHA="$(sha256sum "$ARCHIVE" | cut -d' ' -f1)"
printf '%s  %s\n' "$SHA" "$(basename "$ARCHIVE")" > "$ARCHIVE.sha256"

# ---------- 4. 记录 ----------
ARCH_SIZE="$(du -h "$ARCHIVE" | cut -f1)"
say "[3/4] 归档大小 : $ARCH_SIZE"
say "[4/4] sha256   : $SHA"
say ""
say "备份成功。"

# 追加日志（不覆盖历史日志）
{
  printf '%s\tOK\t%s\tfiles=%s\tsize=%s\tsha256=%s\n' \
    "$(date '+%Y-%m-%d %H:%M:%S')" "$(basename "$ARCHIVE")" "$ARCH_COUNT" "$ARCH_SIZE" "$SHA"
} >> "$LOG" 2>/dev/null || say "警告：无法写入日志 $LOG（备份本身已完成）"

# 显示现存备份（只列，不删）
say ""
say "现存备份（脚本不会自动删除任何一份）："
ls -1t "$DEST"/workspace-*.tar.gz 2>/dev/null | head -10 | while read -r f; do
  printf '  %-45s %s\n' "$(basename "$f")" "$(du -h "$f" | cut -f1)"
done

exit 0
