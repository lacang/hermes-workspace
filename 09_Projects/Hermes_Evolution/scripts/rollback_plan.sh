#!/usr/bin/env bash
# 回滚计划生成器（默认只打印，不执行）
# 用法：bash scripts/rollback_plan.sh            → 打印计划
#       APPLY=1 bash scripts/rollback_plan.sh    → 仅在宿主机、且确有必要经人工批准后执行
set -euo pipefail

PREV_TAG="${PREV_TAG:-nousresearch/hermes-agent:<上一版 digest>}"
COMPOSE="${COMPOSE:-/opt/hermes/docker/docker-compose.yml}"

echo "=== Hermes Evolution 回滚计划 ==="
echo "原则：只切镜像 tag，不动 config.yaml / jobs.json / 数据卷。"
echo

step() { echo "  $1"; echo "    命令: $2"; }

step 1 "停止使用新镜像的容器" "docker compose -f ${COMPOSE} down"
step 2 "指定上一版镜像并启动" "docker compose -f ${COMPOSE} up -d"
step 3 "校验版本回退" "hermes --version"
step 4 "校验 jobs.json 未变化（106 / 23 启用）" "python3 scripts/inspect_jobs.py"
step 5 "校验 config.yaml 未变化" "sha256sum /opt/data/config.yaml"
step 6 "冒烟回归 A8 清单 1-10" "bash scripts/smoke_check.sh"

echo
if [[ "${APPLY:-0}" != "1" ]]; then
  echo "DRY-RUN：未执行任何命令。回滚只在升级异常时由人工执行。"
  exit 0
fi

echo "APPLY=1：本脚本不在 cron 内运行，请人工在宿主机执行。"
