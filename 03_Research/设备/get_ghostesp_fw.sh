#!/bin/bash
# 下载 GhostESP 的 Cardputer ADV 现成固件包 + 抓取刷机说明
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
OUT=/opt/data/workspace/03_Research/设备/固件包/GhostESP
mkdir -p "$OUT"

echo "=== 1. GitHub releases 列表 ==="
curl -sL --max-time 40 "https://api.github.com/repos/GhostESP-Revival/GhostESP/releases" -o "$OUT/releases.json"
python3 - "$OUT" <<'PY'
import json,sys,os
OUT=sys.argv[1]
d=json.load(open(os.path.join(OUT,"releases.json")))
d=[d] if isinstance(d,dict) else d
hits=[]
for r in d[:8]:
    print("TAG:",r.get("tag_name"),"| published",r.get("published_at"))
    for a in r.get("assets",[]):
        n=a.get("name","")
        print("   ",n,a.get("size"),a.get("browser_download_url"))
        if any(k in n.lower() for k in ("cardputer","adv","s3")):
            hits.append((n,a.get("browser_download_url")))
print("=== CARDPUTER/ADV 命中 ===")
for n,u in hits: print("HIT",n,u)
json.dump(hits,open(os.path.join(OUT,"hits.json"),"w"),ensure_ascii=False,indent=2)
PY

echo "=== 2. 刷机说明(esp-atlas) ==="
curl -sL --max-time 30 "https://esp-atlas.com/firmware/ghostesp" -o "$OUT/flash_guide.html"
python3 - "$OUT" <<'PY'
import sys,os,re,html
p=os.path.join(sys.argv[1],"flash_guide.html")
t=open(p,encoding="utf-8",errors="ignore").read()
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
t=re.sub(r'<[^>]+>',' ',t)
t=html.unescape(t)
t=re.sub(r'\n\s*\n+','\n',t)
for kw in ("Cardputer ADV","flash","esptool","ST25R3916","PORT.A","0x50"):
    i=t.find(kw)
    if i>=0: print("...",t[max(0,i-200):i+400].replace("\n"," ")[:600],"...\n")
PY

echo "=== DONE ==="
