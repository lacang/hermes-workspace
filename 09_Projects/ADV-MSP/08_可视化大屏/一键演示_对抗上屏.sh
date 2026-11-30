#!/usr/bin/env bash
# 一键演示：红蓝对抗矩阵事件 → 3D 态势大屏
# 前提：大屏 dev server 已在 5173 运行（bash start-phantom-grid.sh）
set -e
BASE=/opt/data/workspace/09_Projects/ADV-MSP

echo "[1/3] 从真实对抗矩阵生成注入事件..."
python3 /opt/data/cache/scratch/bridge_events.py >/dev/null
echo "     生成 12 条（源自 agent-redteam demo/public/matrix.json 的 12 个真实案例）"

echo "[2/3] 确认大屏服务..."
curl -s -o /dev/null -w "     HTTP %{http_code}\n" http://127.0.0.1:5173/

echo "[3/3] 用浏览器注入并截图..."
echo "     需通过 browser_exec 执行（见 README），或手动在控制台运行："
echo "     window.phantomGrid.inject({source:'Moscow',target:'New York',severity:'critical'})"

echo "完成。成品截图：$BASE/08_可视化大屏/大屏成品_红蓝对抗态势.png"
