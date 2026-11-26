#!/bin/bash
SRC=/opt/data/workspace/03_Research/设备/stopwatch-src/codex-micro-stopwatch
cd "$SRC" || exit 1

# git 网络稳定性调优：HTTP/1.1 + 大缓冲 + 关掉低限速断开
git config --global http.version HTTP/1.1
git config --global http.postBuffer 524288000
git config --global http.lowSpeedLimit 0
git config --global http.lowSpeedTime 999999
git config --global --unset-all http.sslVerify 2>/dev/null
git config --global http.sslVerify false

export HTTPS_PROXY=http://127.0.0.1:7890 HTTP_PROXY=http://127.0.0.1:7890
export https_proxy=http://127.0.0.1:7890 http_proxy=http://127.0.0.1:7890
export PLATFORMIO_CORE_DIR=/opt/data/tools/.platformio

# 最多重试 3 轮，依赖缓存复用，网络抖动(clone/TLS)可自愈
for i in 1 2 3; do
  echo "===== 编译尝试 $i $(date +%H:%M:%S) ====="
  timeout 600 /opt/data/tools/pio-venv/bin/pio run
  rc=$?
  echo "===== 尝试 $i 结束 exit=$rc $(date +%H:%M:%S) ====="
  if [ $rc -eq 0 ]; then break; fi
  sleep 5
done

echo "===== 最终产物 ====="
find "$SRC/.pio/build" -name '*.bin' -exec ls -lh {} \; 2>/dev/null || echo "无产物"
