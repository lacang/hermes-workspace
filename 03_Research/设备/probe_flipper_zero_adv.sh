#!/bin/bash
# 探查 Flipper-Zero-ESP32-ADV：拉源码 + 找现成刷机包 + 确认 NFC 芯片兼容性
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
export no_proxy=localhost,127.0.0.1
OUT=/opt/data/workspace/03_Research/设备/flipper-zero-adv-探查
ROOT=/opt/data/workspace/03_Research/设备/stopwatch-src
mkdir -p "$OUT"

echo "=== 1. GitHub releases(找现成包) ==="
curl -sL --max-time 40 "https://api.github.com/repos/0xhalloween/Flipper-Zero-ESP32-ADV/releases" -o "$OUT/releases.json"
python3 - "$OUT/releases.json" <<'PY'
import json,sys
try:
    d=json.load(open(sys.argv[1]))
    if isinstance(d,dict): d=[d]
    for r in d[:6]:
        print("TAG:",r.get("tag_name"),"|",r.get("name"))
        for a in r.get("assets",[]):
            print("   ",a.get("name"),a.get("size"),a.get("browser_download_url"))
except Exception as e: print("ERR",repr(e))
PY

echo "=== 2. clone 源码(浅) ==="
cd "$ROOT"
if [ ! -d flipper-zero-adv/.git ]; then
  GIT_HTTP_VERSION=1.1 git -c http.postBuffer=524288000 clone --depth 1 https://github.com/0xhalloween/Flipper-Zero-ESP32-ADV.git flipper-zero-adv 2>&1 | tail -6
fi

F="$ROOT/flipper-zero-adv"
echo "=== 3. NFC 芯片支持(ST25R3916 vs PN532) ==="
grep -rniE "ST25R3916|st25r3916|PN532|pn532" "$F" --include="*.c" --include="*.h" --include="*.yml" --include="*.md" --include="*.cmake" --include="Makefile" --include="*.mk" --include="*.conf" 2>/dev/null | head -50 > "$OUT/nfc_hardware.txt"
cat "$OUT/nfc_hardware.txt"

echo "=== 4. Cardputer ADV 板型/配置文件 ==="
find "$F" \( -iname "*cardputer*" -o -iname "*adv*" \) 2>/dev/null | grep -v '/.git/' | head -40

echo "=== 5. 现成 bin ==="
find "$F" -name "*.bin" 2>/dev/null | head -20

echo "=== DONE ==="
