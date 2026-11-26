#!/bin/bash
D=/opt/data/workspace/03_Research/设备/stopwatch-src
R=/opt/data/workspace/03_Research/设备/StopWatch-编译环境检查.md
mkdir -p "$D"
clone() {
  local name=$1 url=$2
  if [ -d "$D/$name/.git" ]; then echo "$name 已存在,跳过"; return; fi
  echo "clone $name ..."
  timeout 150 git -c http.proxy=http://127.0.0.1:7890 -c https.proxy=http://127.0.0.1:7890 clone --depth 1 "$url" "$D/$name" 2>&1 | tail -3
}
{
echo "# StopWatch 固件源码与编译环境检查"
echo "生成: $(date '+%F %T')"
echo ""
echo "## 源码"
clone codex-micro-stopwatch https://github.com/digitsisyph/codex-micro-stopwatch.git
clone stopwatch-hub https://github.com/wujin941005/stopwatch-hub.git
clone m5stack-official https://github.com/m5stack/M5StopWatch-UserDemo.git
echo ""
echo "## 源码落位"
du -sh "$D"/* 2>/dev/null
echo ""
echo "## 编译工具链(容器内)"
for t in "idf.py --version" "pio --version" "arduino-cli version"; do
  echo "--- $t"; timeout 15 bash -c "$t" 2>&1 | head -3
done
echo ""
echo "## Mac 侧工具链(隧道,只读检查)"
ssh -i /opt/data/.ssh/id_vault -o StrictHostKeyChecking=no -o ConnectTimeout=8 root@120.53.91.20 \
  "ssh -o ConnectTimeout=6 mac 'echo esptool:; python3 -m esptool version 2>&1|head -1; echo pio:; pio --version 2>&1|head -1; echo idf:; idf.py --version 2>&1|head -1'" 2>&1 | head -12
} > "$R"
echo "环境检查报告: $R"
