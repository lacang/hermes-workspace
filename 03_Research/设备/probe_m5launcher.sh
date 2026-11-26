#!/bin/bash
# 查 M5Launcher(多固件启动器)对 Cardputer ADV 的支持 + SD 卡存包方案
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
OUT=/opt/data/workspace/03_Research/设备/m5launcher-探查
mkdir -p "$OUT"
python3 - "$OUT" <<'PY'
import sys, urllib.request, json, os
OUT=sys.argv[1]
def get(url):
    op=urllib.request.build_opener(urllib.request.ProxyHandler({'https':'http://127.0.0.1:7890','http':'http://127.0.0.1:7890'}))
    op.addheaders=[('User-Agent','Mozilla/5.0'),('Accept','application/vnd.github+json')]
    return json.load(op.open(url,timeout=30))
for q in ["M5Launcher","M5Launcher cardputer","bmorcelli M5Launcher"]:
    try:
        d=get("https://api.github.com/search/repositories?q="+urllib.parse.quote(q))
        print("=== QUERY",q,"===")
        for i in d.get('items',[])[:5]:
            print(" ",i['full_name'],"★",i['stargazers_count'],"|",(i.get('description') or '')[:120])
    except Exception as e: print("ERR",repr(e)[:80])
PY
echo "=== README(Cardputer 相关行) ==="
for U in \
  "https://raw.githubusercontent.com/bmorcelli/M5Launcher/master/README.md" \
  "https://raw.githubusercontent.com/bmorcelli/M5Launch-/main/README.md"; do
  curl -sL --max-time 25 "$U" -o "$OUT/readme.md"
  if [ -s "$OUT/readme.md" ]; then echo "GOT $U"; grep -iE 'cardputer|adv|sd card|supported|devices' "$OUT/readme.md" | head -25; break; fi
done
echo "=== DONE ==="
