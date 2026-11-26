#!/bin/bash
# 查四个 MIFARE 固件对 Cardputer ADV(8MB 无PSRAM) + U219(ST25R3916) 的支持
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
OUT=/opt/data/workspace/03_Research/设备/mifare固件选型-探查
mkdir -p "$OUT"
python3 - "$OUT" <<'PY'
import sys, urllib.request, json, os
OUT=sys.argv[1]
repos=[
  ("GhostESP","https://api.github.com/search/repositories?q=GhostESP+esp32"),
  ("unigeek","https://api.github.com/search/repositories?q=unigeek+mifare+esp32"),
  ("CypherOS","https://api.github.com/search/repositories?q=Cypher+OS+cardputer+mifare"),
]
def get(url):
    op=urllib.request.build_opener(urllib.request.ProxyHandler({'https':'http://127.0.0.1:7890','http':'http://127.0.0.1:7890'}))
    op.addheaders=[('User-Agent','Mozilla/5.0'),('Accept','application/vnd.github+json')]
    return json.load(op.open(url,timeout=30))
res={}
for name,url in repos:
    try:
        d=get(url)
        items=[{"full_name":i["full_name"],"html_url":i["html_url"],"desc":(i.get("description") or "")[:200],"stars":i["stargazers_count"],"updated":i["updated_at"]} for i in d.get("items",[])[:5]]
        res[name]=items
        print("===",name,"===")
        for it in items: print(" ",it["full_name"],"★",it["stars"],"|",it["desc"][:100])
    except Exception as e:
        res[name]=[{"error":repr(e)}]; print("===",name,"ERR",repr(e)[:100])
json.dump(res,open(os.path.join(OUT,"repos.json"),"w"),ensure_ascii=False,indent=2)
print("SAVED",os.path.join(OUT,"repos.json"))
PY
echo "=== DONE ==="
