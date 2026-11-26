#!/bin/bash
# 拉候选方案 + 结构分析，选出能当 C152 底座的成熟方案
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
export GIT_HTTP_VERSION=1.1
export PLATFORMIO_CORE_DIR=/opt/data/tools/.platformio
BASE=/opt/data/workspace/03_Research/设备/stopwatch-src
mkdir -p "$BASE"
cd "$BASE"

clone(){ n=$1; u=$2; if [ -d "$n/.git" ]; then echo "SKIP $n"; return; fi
  echo "CLONE $n <- $u"
  timeout 300 git -c http.postBuffer=524288000 -c http.lowSpeedLimit=0 -c http.lowSpeedTime=999 clone --depth 1 "$u" "$n" >/tmp/clone_$n.log 2>&1
  echo "  exit=$? $(tail -1 /tmp/clone_$n.log 2>/dev/null)"
}
clone soRound_os  https://github.com/soBigRice/soRound_os.git &
clone grokwatch    https://github.com/sunnysdady/grokwatch.git &
clone iris         https://github.com/drgncabe/m5stack-stopwatch-iris.git &
clone flore        https://github.com/flore2003/m5-stopwatch.git &
clone dialtoolkit  https://github.com/haydn9000/m5stack-dial-toolkit.git &
clone motonav      https://github.com/nongxl/MotoNav_stopwatch.git &
wait

echo "===== 结构分析 ====="
for d in soRound_os grokwatch iris flore dialtoolkit motonav; do
  echo "### $d"
  if [ ! -d "$d" ]; then echo "  (未拉到)"; continue; fi
  du -sh "$d" 2>/dev/null
  find "$d" -maxdepth 4 \( -name platformio.ini -o -name CMakeLists.txt -o -name sdkconfig.defaults \) 2>/dev/null | head -8
  # 看是不是 C152 / esp32s3 目标
  grep -rihE 'board *=|BOARD|stopwatch|esp32s3|M5STICK' "$d"/platformio.ini "$d"/README* 2>/dev/null | head -5
done
echo "===== DONE ====="
