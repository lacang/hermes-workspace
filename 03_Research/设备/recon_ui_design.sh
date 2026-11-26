#!/bin/bash
OUT=/opt/data/workspace/03_Research/设备/StopWatch-UI对标调研.md
P=http://127.0.0.1:7890
{
echo "# 圆形表 UI 审美对标调研"
echo "生成: $(date '+%F %T')"
echo ""

qsearch() {
  local q="$1"; local enc=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$q")
  echo "## 搜索: $q"
  curl -s --max-time 25 -x $P -H "User-Agent: hermes-recon" \
    "https://api.github.com/search/repositories?q=${enc}&per_page=8&sort=stars" \
    | python3 -c "
import json,sys
try: d=json.load(sys.stdin)
except: print('  解析失败'); raise SystemExit
for i in d.get('items',[]):
    print('- %s ★%s' % (i['full_name'], i['stargazers_count']))
    print('  描述: %s' % ((i.get('description') or '')[:130]))
"
  echo ""
}
qsearch "smartwatch watchface UI ESP32 round display"
qsearch "round AMOLED watch face design LVGL"
qsearch "M5Stack StopWatch custom dial UI"

echo "## Top 项目 README 截图链接"
repos="digitsisyph/codex-micro-stopwatch wujin941005/stopwatch-hub ochyai/m5stack-stopwatch-simulator alexjc-tech/cc-island ericjypark/codex-island"
for r in $repos; do
  echo "--- $r"
  for br in main master; do
    txt=$(curl -s --max-time 15 -x $P -H "User-Agent: hermes-recon" "https://raw.githubusercontent.com/$r/$br/README.md")
    if echo "$txt" | grep -q '404'; then continue; fi
    echo "$txt" | grep -oE 'https?://[^ )"]+\.(png|jpg|jpeg|gif|webp)' | sort -u | head -6
    break
  done
done
} > "$OUT"
echo "完成: $OUT"
wc -l "$OUT"
