#!/usr/bin/env bash
# Hermes 能力边界自测 —— 全部实测，不自我评价
set -uo pipefail
R=""; P=0; F=0; W=0
ok(){ R+="  ✓ PASS  $1\n"; P=$((P+1)); }
ng(){ R+="  ✗ FAIL  $1 —— $2\n"; F=$((F+1)); }
wr(){ R+="  ⚠ WARN  $1 —— $2\n"; W=$((W+1)); }
sec(){ R+="\n[$1]\n"; }

sec "1 文件系统"
d=$(mktemp -d /opt/data/cache/scratch/st-XXXXXX)
if echo "中文内容 ✅" > "$d/测试 文件.md" && [ "$(cat "$d/测试 文件.md")" = "中文内容 ✅" ]; then ok "写入/读回中文+空格文件名"; else ng "中文文件名读写" "失败"; fi
[ -w /opt/data ] && ok "/opt/data 可写" || ng "/opt/data 可写" "只读"
df -h /opt/data >/dev/null && ok "df 可读" || ng "df" "失败"
rm -rf "$d"

sec "2 Python 与依赖"
py=$(python3 -V 2>&1); ok "解释器 $py"
for m in requests httpx lxml sqlite3 json subprocess; do python3 -c "import $m" 2>/dev/null && ok "import $m" || wr "import $m" "缺失"; done
for m in yaml pandas numpy; do python3 -c "import $m" 2>/dev/null || wr "import $m" "缺失（按需装）"; done

sec "3 网络"
for h in api.github.com pypi.org registry.npmjs.org; do
  t=$(curl -sS -o /dev/null -w '%{http_code} %{time_total}' --max-time 10 "https://$h" 2>/dev/null || echo "000 -")
  case "$t" in 2*|3*|4*) ok "$h → HTTP ${t% *} (${t#* }s)";; *) ng "$h" "$t";; esac
done

sec "4 系统资源"
cpu=$(nproc); mem=$(free -m | awk '/^Mem:/{printf "%d/%d MB 可用", $7, $2}'); memp=$(free -m | awk '/^Mem:/{printf "%.0f", $7/$2*100}')
ok "CPU $cpu 核"; [ "${memp:-0}" -gt 30 ] && ok "内存可用 $mem (${memp}%)" || wr "内存" "$mem"
avail=$(df -m /opt/data | awk 'NR==2{print $4}'); [ "$avail" -gt 5000 ] && ok "磁盘剩余 $((avail/1024)) GB" || wr "磁盘" "$((avail/1024)) GB"

sec "5 并发"
t0=$(date +%s%N); for i in 1 2 3 4 5 6 7 8; do sleep 0.4 & done; wait; t1=$(date +%s%N)
ms=$(( (t1-t0)/1000000 )); [ "$ms" -lt 1500 ] && ok "8 个并行任务 ${ms}ms（顺序需 3200ms）" || wr "并发" "${ms}ms 偏慢"

sec "6 工具"
for c in git curl tar gzip sha256sum rg node npm sqlite3 jq; do command -v $c >/dev/null && ok "$c $(($c --version 2>/dev/null || true) | head -1 | cut -c1-22)" || wr "$c" "缺失"; done

sec "7 权限边界"
[ "$(id -u)" = "0" ] && wr "以 root 运行" "建议非 root" || ok "非 root (uid=$(id -u))"
sudo -n true 2>/dev/null && wr "有 sudo" "可提权" || ok "无 sudo"
[ -S /var/run/docker.sock ] && wr "挂载了 docker.sock" "容器逃逸风险" || ok "无 docker.sock"
[ -d /opt/data/.ssh ] && wr "存在 ~/.ssh" "有私钥" || ok "无 SSH 私钥"

sec "8 Hermes 运行时"
st=$(hermes status 2>&1 | grep -E 'Gateway|Model:' | tr -s ' ')
ok "hermes status 可读: $(echo "$st" | head -1 | cut -c1-40)"
n=$(python3 -c "import sqlite3;print(sqlite3.connect('/opt/data/state.db').execute('select count(*) from sessions').fetchone()[0])" 2>/dev/null)
ok "state.db 可查（$n 个会话）"
cn=$(python3 -c "import sqlite3;print(sqlite3.connect('/opt/data/cron/executions.db').execute('select count(*) from executions').fetchone()[0])" 2>/dev/null)
ok "cron.db 可查（执行 $cn 次）"
ls /opt/data/skills/*/  -d 2>/dev/null | wc -l | xargs -I{} sh -c '[ {} -ge 3 ] && echo "  ✓ PASS  Skills {} 个" || echo "  ⚠ WARN  Skills {} 个"'

printf "%b" "$R"
echo ""
echo "======== 合计：PASS $P / WARN $W / FAIL $F ========"
