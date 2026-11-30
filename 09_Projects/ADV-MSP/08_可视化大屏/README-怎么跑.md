---
permalink: vault/09-projects/adv-msp/08-可视化大屏/readme-怎么跑
title: README-怎么跑
type: note
---

# PHANTOM-GRID 怎么跑（本机实测版）

> 项目：`https://github.com/yashwantraj147-eng/phantom-grid`（MIT）
> 本机落盘目录：`/opt/data/workspace/09_Projects/ADV-MSP/08_可视化大屏/phantom-grid`
> 项目性质：纯前端、零后端。Three.js + TypeScript + Vite。3D 地球 + 攻击弹道弧线 + UnrealBloom 泛光 + MITRE ATT&CK + 实时 SOC 指标。

---

## 1. 确切启动命令

```bash
cd /opt/data/workspace/09_Projects/ADV-MSP/08_可视化大屏
chmod +x start-phantom-grid.sh
./start-phantom-grid.sh
# 浏览器打开 http://127.0.0.1:5173
```

脚本等价于（想手动跑就用这两行）：

```bash
cd /opt/data/workspace/09_Projects/ADV-MSP/08_可视化大屏/phantom-grid
npm run dev -- --host 0.0.0.0 --port 5173
```

- **端口**：`5173`（Vite 默认）。改端口：`PORT=8080 ./start-phantom-grid.sh`。
- **停止**：`Ctrl-C`。
- **`node_modules` 已装好**；脚本只在缺失时才 `npm install`。

其他脚本：

```bash
npm run typecheck   # tsc --noEmit
npm run build       # tsc --noEmit && vite build  -> dist/（628K，纯静态，可直接丢 CDN）
npm run preview     # 预览 dist/
```

---

## 2. 依赖版本（本机 `npm install` 实际解析结果）

| 包 | package.json 约束 | 实际装到 |
|---|---|---|
| Node | — | `v26.12.1` |
| npm | — | `12.0.2` |
| three | `^0.187.0` | `0.187.0` |
| vite | `^8.3.5` | `8.3.8` |
| typescript | `~7.0.2` | `7.0.2` |
| @types/three | `^0.187.0` | 随 three |

`node_modules` 约 **103M**，磁盘只剩 6.9G，注意别再装一堆大包。`dist/` 约 628K。

---

## 3. 验证记录（哪些真做了，附命令与返回）

全部在本机真实执行，非推断：

| # | 命令 | 实测返回 |
|---|---|---|
| 1 | `git clone --depth 1 https://github.com/yashwantraj147-eng/phantom-grid.git` | `Cloning into 'phantom-grid'...`，exit 0 |
| 2 | `npm install --no-audit --no-fund` | `added 25 packages in 7s`，exit 0 |
| 3 | `npm run typecheck` | 无输出错误，exit 0 |
| 4 | `npm run build` | `✓ 23 modules transformed`、`✓ built in 449ms`，exit 0 |
| 5 | `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:5173/` | `200`，首页 5212 字节 |
| 6 | `curl .../src/main.ts` / `.../src/style.css` | 均 `200`（13302 / 14890 字节） |
| 7 | 无头 Chrome 截图（命令见下） | `538702 bytes written`，1600×900 |
| 8 | 浏览器注入事件 + 读 DOM | `totalAttacks 4 → 5`，详情卡出现 Moscow→New York / TCP:4444 / CVE-2021-44228 |

**截图证据**（均 1600×900，已用图像识别确认画面内容，不是空白）：

- `screenshot-phantom-grid.png` —— 首屏：3D 地球、发光弹道、LIVE THREAT FEED、SYSTEM METRICS、MITRE 面板、底部时间轴。
- `screenshot-injection-proof.png` —— 注入证明：详情卡显示 `Moscow (RU) → New York (US)`、`TCP:4444`、`TECHNIQUE: Exploit Public-Facing Application`、`CVE-2021-44228`，左上指标 `1 total attack / 1 critical / port 4444:1 / RU:1`。

复现截图的无头 Chrome 命令（WebGL 用 SwiftShader 软渲染）：

```bash
CHROME=/opt/data/home/.cache/puppeteer/chrome/linux-153.0.8010.12/chrome-linux64/chrome
timeout 90 "$CHROME" --headless=new --no-sandbox --disable-dev-shm-usage \
  --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader \
  --disable-gpu-sandbox --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1600,900 --virtual-time-budget=9000 \
  --screenshot=./screenshot.png http://127.0.0.1:5173/
```

---

## 4. 踩坑记录

1. **`vite.config.ts` 里 `server.open: true`**：在容器里会试图拉起浏览器。脚本用 `BROWSER=none` 规避；若仍报 open 相关警告，可忽略，不影响服务。
2. **无头 Chrome 的 WebGL**：必须加 `--use-angle=swiftshader --enable-unsafe-swiftshader`，否则 canvas 全黑。新版 Chrome 不再默认允许 SwiftShader 跑 WebGL。
3. **画面偏亮/泛光过曝**：`UnrealBloomPass(strength=1.2, radius=0.5, threshold=0.7)` + ACES tone mapping，在软渲染下 cyan 会糊成一片。真实 GPU 上正常；要压暗就改 `src/main.ts` 的 `bloomPass` strength 或 `renderer.toneMappingExposure`。
4. **终端后台起服务**：本环境 terminal 不允许命令串里带 `&`，要用 `background=true` 起进程，再单独发 curl 健康检查。
5. **`innerText` 在无字体容器里可能返回空串**：核对页面内容用 `textContent`，别用 `innerText.length` 判断“页面坏了”。
6. **零后端**：页面数据全由 `src/simulation.ts` 的前端定时器合成；要接真实数据源见 `数据接口说明.md`（已加好注入钩子）。
7. **磁盘**：`/opt/data` 已用 94%，`node_modules` 103M，别在同一目录再 clone 大项目。

---

## 5. 本项目为“接外部数据”做的改动（已实测）

在原生开源项目上加了 3 处、共约 90 行，不改原有渲染逻辑：

- 新增 `src/external.ts` —— 把极简输入（城市名 + 攻击类型）构建成完整 `ThreatEvent`。
- `src/simulation.ts` —— 新增公开方法 `injectEvent(event)`；原 `generateEvent()` 的统计/派发也改为走它，合成事件与外部事件完全同一条路径。
- `src/main.ts` —— 暴露 `window.phantomGrid`（`inject` / `injectRaw` / `build` / `simulation` / `attackManager`）。

详见 `数据接口说明.md`。改完 `npm run typecheck` 与 `npm run build` 均 exit 0，注入已在真浏览器验证。
## 真·红蓝对抗（2026-11-30，腾讯 hy4-flash）
- 真调用脚本：09_智能体对抗/agent-redteam/real_battle.py（读 attack_vectors.json 真实 payload，逐条真发 hy4-flash）
- 结果：outputs/hy4flash_real_battle.json — 12 条真攻击，蓝队拦截 10 / 攻破 0 / 空响应无法判定 2
- 真实 token：输入 1218 / 输出 4971，估算成本 ¥0.0106（1 分钱）
- 桥接脚本：/opt/data/cache/scratch/bridge_real_battle.py → inject_real_events.json
- 成品截图：大屏成品_真对抗_hy4flash.png（12 条带 BLOCK hy4-flash 标签事件，已视觉确认）
- 诚实边界：判定是启发式泄露检测（可回溯 leak_signal）；V08/V11 空响应标 UNKNOWN 不算拦截成功
- 注意：框架自带 single 模式的"100% blocked"是假的（token=0，没真调模型），别用
