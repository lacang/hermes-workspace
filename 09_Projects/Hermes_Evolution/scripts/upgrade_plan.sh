#!/usr/bin/env bash
# 升级计划生成器（默认只打印，不执行）
# 用法：bash scripts/upgrade_plan.sh            → 打印计划
#       APPLY=1 bash scripts/upgrade_plan.sh    → 仅在宿主机、且已获用户批准时执行
set -euo pipefail

OLD_TAG="${OLD_TAG:-nousresearch/hermes-agent:stable}"
NEW_TAG="${NEW_TAG:-nousresearch/hermes-agent:stable}"
COMPOSE="${COMPOSE:-/opt/hermes/docker/docker-compose.yml}"

echo "=== Hermes Evolution 升级计划（v0.23.1 → v0.23.4）==="
echo "前置：用户批准 + 回归清单 A8 全绿 + 生产 quick 快照已生成并校验"
echo

step() { echo "  $1"; echo "    命令: $2"; }

step 1 "确认当前镜像 digest" "docker images --digests | grep hermes-agent"
step 2 "拉目标镜像" "docker pull ${NEW_TAG}"
step 3 "记录当前 jobs.json/config.yaml 校验和" "sha256sum /opt/data/cron/jobs.json /opt/data/config.yaml"
step 4 "触发 quick 快照（写隔离路径，仅在批准后）" "hermes backup --quick"
step 5 "替换容器镜像并重建" "docker compose -f ${COMPOSE} up -d --pull always"
step 6 "冒烟：版本、Cron 数、Provider、Skills、缓存日志" "hermes --version; python3 scripts/inspect_jobs.py"
step 7 "任一项失败立即执行 rollback_plan.sh" "bash scripts/rollback_plan.sh"

echo
if [[ "${APPLY:-0}" != "1" ]]; then
  echo "DRY-RUN：未执行任何命令。要执行请显式设置 APPLY=1，且仅在用户批准后。"
  exit 0
fi

echo "APPLY=1：本脚本不在 cron 内运行，请人工在宿主机执行上述步骤。"
