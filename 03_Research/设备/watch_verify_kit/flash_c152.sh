#!/usr/bin/env bash
# C152 真机刷机：把 Linux 侧 build 产物经 scp 送到 Mac，再经 ssh 在 Mac 上调 esptool。
# esptool 参数严格照 build/flash_args（idf.py build 产物）抄写。
set -uo pipefail

HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
SSH_CONFIG="${SSH_CONFIG:-/opt/data/.ssh/config}"
SSH_HOST="${SSH_HOST:-mac}"
BUILD_DIR="${C152_BUILD_DIR:-/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF/build}"
PORT="${C152_PORT:-}"
BAUD="${C152_BAUD:-921600}"
REMOTE_DIR="${C152_REMOTE_DIR:-/tmp/c152_flash}"
DRY_RUN=0
YES=0
SKIP_PROBE=0

# 与 build/flash_args 一致：--flash_mode dio --flash_freq 80m --flash_size 16MB
FILES=(
    "GeekTool.bin"
    "bootloader/bootloader.bin"
    "partition_table/partition-table.bin"
    "ota_data_initial.bin"
    "storage.bin"
)

usage() {
    cat <<'EOF'
用法: ./flash_c152.sh [选项]

流程: 探测隧道 -> 确定串口 -> 校验本地镜像 -> scp 到 Mac -> 在 Mac 上执行 esptool write_flash。
交互确认时才真正刷机；--dry-run 只打印将执行的 esptool 命令。

选项:
  --port /dev/cu.usbmodemXXXX   指定 Mac 侧串口（强烈建议显式指定；不指定时仅在唯一枚举到一个端口时自动使用）
  --baud N                      esptool 波特率（默认 921600；不稳可传 460800）
  --build-dir DIR               构建产物目录（默认 GeekTool-IDF/build）
  --remote-dir DIR              Mac 上暂存镜像的目录（默认 /tmp/c152_flash）
  --yes                         跳过交互确认（自动化用；请确认端口无误）
  --dry-run                     只打印命令，不连 Mac、不刷机
  --skip-probe                  已确认隧道通时跳过探测
  -h, --help                    显示帮助

环境变量: SSH_CONFIG, SSH_HOST, C152_PORT, C152_BAUD, C152_BUILD_DIR, C152_REMOTE_DIR

示例:
  ./flash_c152.sh --dry-run
  ./flash_c152.sh --port /dev/cu.usbmodem14201
  ./flash_c152.sh --port /dev/cu.usbmodem14201 --baud 460800 --yes
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --port) PORT="${2:-}"; shift 2 ;;
        --baud) BAUD="${2:-}"; shift 2 ;;
        --build-dir) BUILD_DIR="${2:-}"; shift 2 ;;
        --remote-dir) REMOTE_DIR="${2:-}"; shift 2 ;;
        --yes) YES=1; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        --skip-probe) SKIP_PROBE=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "未知参数: $1（用 --help 查看用法）" >&2; exit 2 ;;
    esac
done

case "$BAUD" in
    ''|*[!0-9]*) echo "--baud 必须是正整数" >&2; exit 2 ;;
esac

# --- 本地镜像预检 ---
missing=0
for rel in "${FILES[@]}"; do
    if [ ! -f "$BUILD_DIR/$rel" ]; then
        echo "缺少构建产物: $BUILD_DIR/$rel" >&2
        missing=1
    fi
done
[ "$missing" -eq 0 ] || exit 2

# --- 隧道与串口 ---
if [ "$DRY_RUN" -eq 0 ] && [ "$SKIP_PROBE" -eq 0 ]; then
    if ! "$HERE/probe_mac_tunnel.sh" -q; then
        echo "隧道不通，终止刷机。请先跑 ./probe_mac_tunnel.sh 并按提示恢复。" >&2
        exit 1
    fi
fi

if [ -z "$PORT" ]; then
    if [ "$DRY_RUN" -eq 1 ]; then
        PORT="/dev/cu.usbmodemXXXX"
        echo "[dry-run] 未指定 --port，示例占位符 $PORT；实刷前请用 list_mac_serial.sh 确认。" >&2
    else
        mapfile -t ports < <("$HERE/list_mac_serial.sh")
        if [ "${#ports[@]}" -eq 0 ]; then
            echo "没有枚举到 /dev/cu.usbmodem*，终止刷机（不要按端口名前缀猜设备）。" >&2
            exit 1
        fi
        if [ "${#ports[@]}" -gt 1 ]; then
            printf '枚举到多个串口，请用 --port 明确指定:\n%s\n' "${ports[*]}" >&2
            exit 2
        fi
        PORT="${ports[0]}"
        echo "[info] 自动使用唯一枚举到的串口: $PORT" >&2
    fi
fi

# --- 构造 esptool 命令（顺序与 build/flash_args 完全一致）---
cmd=(
    python3 -m esptool
    --chip esp32s3
    --port "$PORT"
    --baud "$BAUD"
    --before default_reset
    --after hard_reset
    write_flash
    --flash_mode dio
    --flash_freq 80m
    --flash_size 16MB
    0x0 bootloader/bootloader.bin
    0x20000 GeekTool.bin
    0x8000 partition_table/partition-table.bin
    0xf000 ota_data_initial.bin
    0xe20000 storage.bin
)

remote_cmd="cd $(printf '%q' "$REMOTE_DIR") && "
for arg in "${cmd[@]}"; do
    remote_cmd+="$(printf '%q' "$arg") "
done

echo "构建目录: $BUILD_DIR"
echo "Mac 暂存: $REMOTE_DIR"
echo "串口:     $PORT  波特率: $BAUD"
echo "esptool:  ${cmd[*]}"
echo

if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] 未连接 Mac，未复制镜像，未刷机。"
    exit 0
fi

# --- Mac 侧 esptool 可用性检查 ---
if ! ssh -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=8 \
        -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
        "$SSH_HOST" 'python3 -m esptool version >/dev/null 2>&1'; then
    echo "Mac 上 python3 -m esptool 不可用；请先在 Mac 安装 esptool（python3 -m pip install --user esptool）。" >&2
    exit 1
fi

# --- 复制镜像到 Mac（保持 build 目录内相对路径）---
remote_dirs=( "$REMOTE_DIR" "$REMOTE_DIR/bootloader" "$REMOTE_DIR/partition_table" )
ssh -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=8 \
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    "$SSH_HOST" "mkdir -p $(printf '%q' "${remote_dirs[@]}")" || exit 1

for rel in "${FILES[@]}"; do
    echo "scp  $rel"
    scp -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=8 -q \
        "$BUILD_DIR/$rel" "$SSH_HOST:$REMOTE_DIR/$rel" || {
            echo "scp 失败: $rel" >&2
            exit 1
        }
done
echo

if [ "$YES" -eq 0 ]; then
    if [ ! -t 0 ]; then
        echo "非交互终端：请确认端口 $PORT 是 C152 后加 --yes 重跑。" >&2
        exit 2
    fi
    echo "即将经 $PORT 刷写 5 个镜像（bootloader/分区表/otadata/app/storage）。"
    read -r -p "确认无误请输入 YES（其它输入取消）: " answer
    if [ "$answer" != "YES" ]; then
        echo "已取消，未刷机。"
        exit 0
    fi
fi

echo "=== 开始刷机 $(date '+%F %T') ==="
ssh -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=15 \
    -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    "$SSH_HOST" "$remote_cmd"
rc=$?
if [ "$rc" -eq 0 ]; then
    echo "=== 刷机完成 $(date '+%F %T') ==="
    echo "注意: C152 的 USB-Serial-JTAG 无法通过 --after hard_reset 退出下载模式；若串口仍显示 boot:0x3，请断电/重新上电后再看日志。"
else
    echo "=== 刷机失败 rc=$rc ===" >&2
fi
exit "$rc"
