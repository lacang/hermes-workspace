#!/usr/bin/env bash
# 探测 Mac 反向隧道是否可用：
#   本机 ssh mac  -> 127.0.0.1:2222（跳板 root@120.53.91.20 转发）-> Mac 的 22 端口
# 成功：exit 0；失败：exit 1，并在 stderr 给出定位线索。
set -uo pipefail

SSH_CONFIG="${SSH_CONFIG:-/opt/data/.ssh/config}"
SSH_HOST="${SSH_HOST:-mac}"
TIMEOUT=8
QUIET=0

usage() {
    cat <<'EOF'
用法: ./probe_mac_tunnel.sh [选项]

选项:
  -q, --quiet        静默成功（只留 exit code，失败仍打印到 stderr）
  -t, --timeout N    SSH 连接超时秒数（默认 8）
  -h, --help         显示帮助

可用环境变量:
  SSH_CONFIG         ssh 配置文件（默认 /opt/data/.ssh/config）
  SSH_HOST           ssh 目标别名（默认 mac）

示例:
  ./probe_mac_tunnel.sh
  ./probe_mac_tunnel.sh -q && echo 隧道通
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        -q|--quiet) QUIET=1; shift ;;
        -t|--timeout) TIMEOUT="${2:-}"; shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) echo "未知参数: $1（用 --help 查看用法）" >&2; exit 2 ;;
    esac
done

case "$TIMEOUT" in
    ''|*[!0-9]*) echo "--timeout 必须是正整数" >&2; exit 2 ;;
esac
if [ ! -r "$SSH_CONFIG" ]; then
    echo "SSH 配置不可读: $SSH_CONFIG（可用 SSH_CONFIG 环境变量覆盖）" >&2
    exit 2
fi

out=$(ssh -F "$SSH_CONFIG" \
        -o BatchMode=yes \
        -o ConnectTimeout="$TIMEOUT" \
        -o StrictHostKeyChecking=no \
        -o UserKnownHostsFile=/dev/null \
        -o LogLevel=ERROR \
        -o ServerAliveInterval=30 \
        "$SSH_HOST" 'printf "MAC_OK host=%s user=%s\n" "$(hostname)" "$(whoami)"' 2>&1)
rc=$?

if [ "$rc" -eq 0 ]; then
    [ "$QUIET" -eq 0 ] && printf 'TUNNEL_OK  %s\n' "$out"
    exit 0
fi

{
    echo "TUNNEL_FAIL rc=$rc  ($(date '+%F %T'))"
    echo "原始错误: $out"
    echo "排查提示:"
    echo "  1. 若报 'Connection timed out during banner exchange'：服务器 2222 有 LISTEN 但到 Mac 的转发半死。"
    echo "     在 Mac 上重建自愈反向隧道（需 Mac 在能上网的 WiFi 下）:"
    echo "       caffeinate -i bash -c 'while true; do ssh -R 2222:localhost:22 -N tunnel@120.53.91.20; sleep 3; done' </dev/null >/tmp/tunnel.log 2>&1 & disown"
    echo "  2. 或在跳板服务器上 kill 僵死的 tunnel sshd 会话，触发 Mac 侧自愈重连。"
    echo "  3. 链路参数: 跳板 root@120.53.91.20 -> 127.0.0.1:2222；Mac 用户 xuanbo；"
    echo "     Mac key /opt/data/.ssh/mac_ed25519，跳板 key /opt/data/.ssh/id_vault。"
} >&2
exit 1
