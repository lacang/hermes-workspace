---
permalink: vault/09-projects/adv-msp/project
title: PROJECT
type: note
---

## 可视化大屏 + 智能体对抗（2026-11-30 起步）
- 用户新方向：可视化大屏 + 智能体对抗是真本事，要真学会（非自媒体素材）
- 大屏：08_可视化大屏/phantom-grid（Three.js 3D 攻防态势），5173 端口，start-phantom-grid.sh
- 对抗：09_智能体对抗/agent-redteam（12攻击×5防御矩阵），run_mock_battle.sh，mock 全 offline 免费
- 总装：12 条真实矩阵案例 → 大屏注入事件，注入钩子 window.phantomGrid.inject()
- 成品截图：08_可视化大屏/大屏成品_红蓝对抗态势.png（1920x1080，视觉 6/10，仍有地球过曝+面板遮挡待精修）
- 硬边界：只在授权靶场/自己机器练，不碰真实目标，不填真实 API key
- 诚实点：mock 对抗 block_rate=0%（无真实模型，全是静态矩阵数据），非真 AI 互搏