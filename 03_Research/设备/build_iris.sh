#!/bin/bash
# 编译 iris 作为 C152 主底座，复用已验证的 pio 环境与代理/git 修复
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
export PLATFORMIO_CORE_DIR=/opt/data/tools/.platformio
export PATH=/opt/data/tools/pio-venv/bin:$PATH
PIO=/opt/data/tools/pio-venv/bin/pio
SRC=/opt/data/workspace/03_Research/设备/stopwatch-src/iris
LOG=/opt/data/workspace/03_Research/设备/StopWatch-iris-编译.log

cd "$SRC"
echo "===== 编译 iris ($(date)) =====" | tee "$LOG"
# 复用之前验证过的 git 修复：HTTP/1.1 + postBuffer + 重试
git config --global http.version HTTP/1.1
git config --global http.postBuffer 524288000

for i in 1 2 3; do
  echo "--- 第 $i 次尝试 ---" | tee -a "$LOG"
  "$PIO" run -e m5stack-stopwatch 2>&1 | tee -a "$LOG"
  rc=${PIPESTATUS[0]}
  if [ "$rc" = "0" ]; then
    echo "BUILD_OK exit=0" | tee -a "$LOG"
    FW=$(find .pio/build/m5stack-stopwatch -name firmware.bin -printf "%p %s bytes\n" 2>/dev/null)
    echo "FIRMWARE: $FW" | tee -a "$LOG"
    exit 0
  fi
  echo "--- 第 $i 次失败 rc=$rc，重试 ---" | tee -a "$LOG"
  sleep 5
done
echo "BUILD_FAIL" | tee -a "$LOG"
exit 1
