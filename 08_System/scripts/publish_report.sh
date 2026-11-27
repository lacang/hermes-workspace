#!/usr/bin/env bash
# 报告一键发布：md → 可复制网页 → 上传宿主机
# 用法：publish_report.sh <报告.md> [更多.md ...]
set -euo pipefail
KEY=/opt/data/.ssh/id_vault
HOST=root@120.53.91.20
OUT=/opt/data/cache/reports_out
for f in "$@"; do
  python3 /opt/data/workspace/08_System/scripts/md2report.py "$f" "$OUT"
done
ssh -i "$KEY" "$HOST" 'mkdir -p /srv/www/reports'
scp -i "$KEY" "$OUT"/*.html "$HOST":/srv/www/reports/
echo "已发布：http://120.53.91.20/reports/ （口令同 /keys/）"
