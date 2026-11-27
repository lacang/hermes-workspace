#!/usr/bin/env bash
# 隧道通了之后，列出 Mac 侧 USB 串口 /dev/cu.usbmodem*。
# stdout 只输出一行一个的设备路径（便于脚本取值）；提示信息走 stderr。
set -uo pipefail

HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
SSH_CONFIG="${SSH_CONFIG:-/opt/data/.ssh/config}"
SSH_HOST="${SSH_HOST:-mac}"
DETAIL=0

usage() {
    cat <<'EOF'
用法: ./list_mac_serial.sh [选项]

先做隧道探测，隧道通才枚举 Mac 侧串口。stdout 每行一个 /dev/cu.usbmodem*。

选项:
  -d, --detail      额外在 stderr 打印权限、USB VID/PID（核对是不是 C152）
  -h, --help        显示帮助

环境变量:
  SSH_CONFIG, SSH_HOST  同 probe_mac_tunnel.sh

示例:
  ./list_mac_serial.sh
  ./list_mac_serial.sh --detail
  PORT=$(./list_mac_serial.sh | head -1)
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        -d|--detail) DETAIL=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "未知参数: $1（用 --help 查看用法）" >&2; exit 2 ;;
    esac
done

if ! "$HERE/probe_mac_tunnel.sh" -q; then
    echo "隧道不通，未做串口枚举。请先跑 ./probe_mac_tunnel.sh 并按提示恢复。" >&2
    exit 1
fi

REMOTE='found=0
for p in /dev/cu.usbmodem*; do
    [ -e "$p" ] || continue
    printf "%s\n" "$p"
    found=1
done
if [ "$found" -eq 0 ]; then
    printf "NO_USBMODEM: Mac 侧没有 /dev/cu.usbmodem* —— 检查 USB 线/接口是否接好。\n" >&2
    exit 2
fi
'

if [ "$DETAIL" -eq 1 ]; then
    REMOTE+='printf "\n--- ls -l /dev/cu.usbmodem* ---\n" >&2
ls -l /dev/cu.usbmodem* >&2
printf "\n--- USB 设备身份（VID/PID，C152 应为 303a/1001）---\n" >&2
system_profiler SPUSBDataType 2>/dev/null | grep -iE "Product ID|Vendor ID|Manufacturer|Serial Number" >&2 || true
'
fi

ssh -F "$SSH_CONFIG" \
    -o BatchMode=yes \
    -o ConnectTimeout=8 \
    -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null \
    "$SSH_HOST" "$REMOTE"
rc=$?
if [ "$rc" -ne 0 ]; then
    echo "串口枚举失败 rc=$rc" >&2
fi
exit "$rc"
