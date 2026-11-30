#!/usr/bin/env bash
# ============================================================================
# 一键复活（灾后重建）
# 场景：服务器炸了/换机器。新机器装好 Ubuntu 22/24 且能上网后，跑这一条命令。
# 前置：本目录从私有仓库 hermes-workspace 拉下来（含 .backup_key 与百度登录态）。
# 作用：装基础软件 → 从百度云拉最新全服务器备份 → 解密 → 铺回原位 → 起服务 → 验收。
# 注意：机器自身装系统这一步无法自动（除非另买云厂商整机快照，收费）。
# ============================================================================
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
KEY="$DIR/.backup_key"
BPCS="$DIR/BaiduPCS-Go"
CFG="$DIR/pcs_config.json"
REMOTE="/apps/bypy/vault-backup"
WORK=/tmp/hermes-rescue

echo "=== ① 检查救援包三件套 ==="
for f in "$KEY" "$BPCS" "$CFG"; do
  [ -f "$f" ] || { echo "缺少 $(basename "$f")，救援包不完整"; exit 1; }
done
chmod +x "$BPCS"
echo "救援包完整"

echo "=== ② 装基础软件 ==="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq openssl curl unzip >/dev/null
command -v docker >/dev/null || { echo "请手动安装 docker（本脚本不代装，避免版本冲突）"; }
echo "基础软件就绪"

echo "=== ③ 配置百度云登录态 ==="
mkdir -p "$HOME/.config/BaiduPCS-Go"
cp "$CFG" "$HOME/.config/BaiduPCS-Go/pcs_config.json"
if ! "$BPCS" who 2>/dev/null | grep -q '用户名'; then
  echo "百度登录态失效：请在当前机器重新登录 BaiduPCS-Go，并把 ~/.config/BaiduPCS-Go/pcs_config.json 更新进救援包"
  exit 1
fi
echo "百度云登录态有效"

echo "=== ④ 定位并下载最新全服务器备份 ==="
mkdir -p "$WORK"
cd "$WORK"
"$BPCS" config set -savedir "$WORK" >/dev/null
LATEST=$("$BPCS" ls "$REMOTE" 2>/dev/null | grep -oE 'server-[0-9]{8}\.tar\.gz\.enc' | sort | tail -1)
[ -n "$LATEST" ] || { echo "云端没找到 server 备份包"; exit 1; }
echo "最新备份：$LATEST"
[ -f "$LATEST" ] || "$BPCS" download "$REMOTE/$LATEST"
[ -f "$LATEST" ] || { echo "下载失败"; exit 1; }
echo "下载完成 $(du -h "$LATEST" | cut -f1)"

echo "=== ⑤ 解密 + 解包 ==="
openssl enc -d -aes-256-cbc -pbkdf2 -in "$LATEST" -out server.tar.gz -pass file:"$KEY"
tar xzf server.tar.gz -C /
echo "数据已铺回原位"

echo "=== ⑥ 起服务 ==="
# 注意：备份包以宿主机根为基准，路径为 etc/... opt/... srv/... home/...
cp -a etc/nginx/. /etc/nginx/ 2>/dev/null || true
cp -a etc/systemd/system/. /etc/systemd/system/ 2>/dev/null || true
systemctl daemon-reload
for u in wb.service cutflow-upload.service cutflow-watcher.service hermes-live.service \
         rclone-webdav.service ci.service worldmonitor-intel.service worldmonitor-tunnel.service mihomo-host.service; do
  systemctl enable --now "$u" 2>/dev/null || echo "  $u 未起来（可能缺依赖，见灾后重建手册）"
done
nginx -t && systemctl reload nginx 2>/dev/null || echo "  nginx 未起来（先确认已安装）"
[ -f /opt/hermes-agent/docker-compose.yml ] && (cd /opt/hermes-agent && docker compose up -d) || echo "  docker compose 未起来"
echo "服务启动尝试完毕"

echo "=== ⑦ 验收 ==="
echo "逐个打开：/keys/  /wb/  /chat/  /hermes/  /live/  :8082  :8083"
echo "工作台源码在 GitHub 私有仓库 hermes-workspace，需单独 clone（本脚本不含 GitHub 凭据）"
echo "完整步骤见工作台 06_Operations/灾后重建手册.md"
echo "一键复活流程结束"
