#!/bin/bash
# 拉 M5Launcher Cardputer ADV 包 + 现成应用生态,整理成 SD 卡目录结构
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
OUT=/opt/data/workspace/03_Research/设备/ADV应用商店/SD卡目录
mkdir -p "$OUT/apps" "$OUT/启动器"
cd "$OUT"

echo "=== 1. M5Launcher releases(找 Cardputer ADV 包) ==="
curl -sL --max-time 40 "https://api.github.com/repos/bmorcelli/M5Launcher/releases" -o m5launcher_releases.json
python3 - <<'PY'
import json
try:
    d=json.load(open('m5launcher_releases.json'))
    d=[d] if isinstance(d,dict) else d
    for r in d[:4]:
        print("TAG",r.get('tag_name'))
        for a in r.get('assets',[]):
            n=a.get('name','')
            print("   ",n,a.get('size'),a.get('browser_download_url'))
except Exception as e: print("ERR",repr(e)[:120])
PY

echo "=== 2. 现成应用生态 releases ==="
# 每个应用查最新 release 的 bin/zip
python3 - <<'PY'
import json,urllib.request,urllib.parse,os
op=urllib.request.build_opener(urllib.request.ProxyHandler({'https':'http://127.0.0.1:7890','http':'http://127.0.0.1:7890'}))
op.addheaders=[('User-Agent','Mozilla/5.0'),('Accept','application/vnd.github+json')]
repos=["GhostBeacon/takt","NeXoDevLab/GameBoyCardputerADV","AFetisa/pocket-wui","tkaminski21-beep/-PHANTOM-OS-"]
res={}
for rp in repos:
    try:
        d=json.load(op.open(f"https://api.github.com/repos/{rp}/releases/latest",timeout=25))
        print("===",rp,"|",d.get('tag_name'))
        assets=[]
        for a in d.get('assets',[]):
            print("   ",a.get('name'),a.get('size'),a.get('browser_download_url'))
            assets.append({"name":a.get('name'),"url":a.get('browser_download_url'),"size":a.get('size')})
        res[rp]=assets
    except Exception as e:
        print("===",rp,"ERR",repr(e)[:80]); res[rp]=[]
json.dump(res,open('apps_releases.json','w'),ensure_ascii=False,indent=2)
PY

echo "=== 3. 生成 SD 卡目录说明 ==="
cat > README.txt <<'EOF'
Cardputer ADV 应用管理器 - SD 卡目录
========================================
用法:
1. 把 FAT32 格式的 SD 卡插进 ADV
2. 开机进 M5Launcher 启动器
3. 菜单里选应用,点启动(会把选中的 bin 刷进 flash 并重启)
4. 玩完回到启动器再选下一个

目录结构:
  启动器/   - M5Launcher 本体固件
  apps/     - 各应用 .bin 包(从 releases 下载后放这里)

注意: 切换应用 = 刷机+重启,一次几十秒,属正常现象。
EOF
echo "SD 卡目录已建: $OUT"
find "$OUT" -maxdepth 2 -type f | head -20
echo "=== DONE ==="
