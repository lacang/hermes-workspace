---
permalink: vault/03-research/工具/hypit-可用性验证
title: Hypit-可用性验证
type: note
---

# Hypit 可用性验证（2026-11-22 实测）

## 能不能用

**能跑，而且已经真渲出成片**——纯代码/字幕类视频这台机器完全够用；但「丢一条爆款复刻」这件事只走通了一半：镜头编排、词级字幕、动效、渲染是本地免费跑的，**生成新的 A-roll（数字人/换脸/新画面）必须接付费模型，否则只能复用已有素材**。

实测结论一句话：渲染引擎可用，生成能力缺钱；没有 key 的情况下，Hypit 对主人是「高级剪辑/排版/动画编译机」，不是「一键复刻爆款机」。

## 依赖清单（实测装上的版本）

| 项 | 实际 | 是否必需 |
|---|---|---|
| Node | 26.12.1（要求 ≥22.15） | 必需 |
| npm | 12.0.2 | 必需 |
| ffmpeg/ffprobe | 9.0.1（系统自带） | 必需 |
| Chromium | Chrome for Testing 153 + chrome-headless-shell 152（约 390M/260M） | 必需，`hypit capture install-browser` 与 `hypit runtime up` 自动装 |
| Python | 3.14.9（本地 WhisperX 要求 <3.14，需 uv 另装 3.13） | 仅词级对齐需要 |
| 系统字体 | 9 个，够用；示例字体走 npm `@fontsource-variable/inter` | 文字排版必需 |
| 付费 key | 无也能装、能渲染；**生成 A-roll/图片/配音必须**（HypiHub 或第三方，官方示例成本 $1.07–1.15/条） | 视需求 |

许可证不是纯 Apache-2.0：自己用、给自己客户做都可以；**不能做成多租户/SaaS 卖给别人，不能去掉 CLI 和报告里的 logo**；产出物版权归使用者。

## 实测过程与关键日志

仓库真实存在：30,952 star、3,660 fork、2026-07-29 建、2026-11-20 还在推代码，TypeScript。任务里说的「2.8 万 star」偏低。

1. 全局装 CLI（官方推荐路径）：`npm install -g @hypit/hypit@0.3.3 --prefix /opt/data/apps/hypit-cli`，134 个包 44 秒。
2. 踩坑一：npm 12 默认拦截安装脚本。
   `npm warn install-scripts 2 packages had install scripts blocked ... koffi@3.2.1 ... esbuild@0.27.7`
   处理：项目 `package.json` 加 `allowScripts: {koffi:true, esbuild:true}` 后 `npm rebuild koffi`。
3. 踩坑二：机器没装 unzip，Chromium 解压失败。
   `DefaultProvider: Extraction failed: no zip archiver is available. Install unzip ... or add the optional yauzl dependency.`
   处理：往 CLI 全局目录装 `yauzl`（装到项目目录不生效，必须让 CLI 的 node_modules 能解析到）。
4. 踩坑三：`hypit capture install-browser` 仍留下空目录，报 `browser folder exists but the executable ... is missing`。
   处理：手动下载 `chrome-for-testing-public/153.0.8010.12/linux64/chrome-linux64.zip`（187M，67 秒），用 python zipfile 解到 puppeteer 期望路径，`chrome --version` 通过。
5. `hypit runtime up` 自动补装 html-rasterizer 用的 headless-shell 152.0.7928.2，`✓ Local Runtime ready`。
6. 最小示例用官方 `examples/semantic-composition`（8 秒纯代码聊天动画，不用任何模型）：复制工程、把 workspace 依赖改成 `^0.3.3/^0.1.0`、`tsc` 编译组件、`npm pkg set hypit.project=true`。
   `hypit check chat.svml` → `✓ Source is valid  Outputs 11`
   `hypit plan` 三个本地请求（rasterize 240 帧 / 音轨 / mux），全部 `local, no Provider charge`。
   `hypit build --follow` → `✓ Build complete`，构建号 `bld_20261121T200539911Z_9E35B38F89`。
7. 另测本地 WhisperX（词级对齐）：`uv 0.13.9` 装好，`hypit programs prepare --endpoint whisperx.local` 开始 `uv sync --frozen`，**15 分钟没装完，uv 缓存涨到 5.3G**，日志显示在拉 `nvidia-cuda-*`、`triton` 等 CUDA 包——这台是纯 CPU 机器，这些包一个都用不上。此项**未验证通过**。

关键点：渲染全程**没有任何付费调用**，plan 里明确写 `local, no Provider charge`，也没触发 OOM。

## 渲染出来的文件

- `/opt/data/workspace/03_Research/工具/assets/hypit-demo-chat.mp4`（540×960，8.0 秒）
- `/opt/data/workspace/03_Research/工具/assets/hypit-demo-chat-1080x1920.mp4`（1080×1920，8.0 秒）
- 抽帧证据：`/opt/data/workspace/03_Research/工具/assets/hypit-frame-5.5s.png`

ffprobe 原样输出（540×960 那条）：

```
codec_name=h264
width=540
height=960
r_frame_rate=30/1
nb_frames=240
codec_name=aac
duration=8.000000
size=69411
```

`ffmpeg -v error -i ... -f null -` 全片解码零报错，`decode_ok`。抽帧亮度 YAVG=61.5、SATAVG=12.0，两帧差异 YAVG=11.4——不是黑屏，确实是动画。

## 本机算力评估

| 测试 | 分辨率 | 时长/帧数 | 墙钟耗时 |
|---|---|---|---|
| 纯代码动画 | 540×960 | 8s / 240 帧 | 12 秒 |
| 纯代码动画 | 1080×1920 | 8s / 240 帧 | 18 秒 |

像素翻 4 倍只多 6 秒，说明瓶颈在固定开销和编码，不在光栅化。按线性外推：**1080×1920 纯图形/字幕类 1 分钟成片约 2–3 分钟**；叠加视频素材解码、多层合成、长字幕会到 4–6 分钟。官方示例那套 64 个 Chromium 并发是给大机器准备的，本机 Runtime 已降到 `workers: 2`，能跑但更慢。

内存：构建期系统已用从 3.3G 升到峰值 4.44G（其中 ffmpeg 575M、Node 285M、Chromium 若干），可用内存最低 3.2G，**未触发 OOM**。这台机器同时跑着 Hermes 常驻服务，余量约 3G，渲染 1080p 一分钟片子安全；4K 或超多层工程不建议在本机跑。

磁盘：repo 39M + CLI 150M + 工程 343M + 两个 Chromium 655M + uv 缓存 5.3G，剩余 43G。

## 手机端使用姿势

他不需要电脑，也不用打开 Studio。流程是：

1. 把参考视频（抖音链接或相册里的视频）直接从微信发给 Hermes，附一句要求：「照这个做一个卖燕麦的版本」。
2. Hermes 在服务器上自动做：下载视频 → 抽帧看结构 → 词级转写 → 写 SVML 工作流 → 编译 → 渲成 mp4 → 发回微信。
3. 他在手机上只做三件事：确认改谁/改什么产品、确认要不要花钱调模型、看成片说改哪里。
4. 改一版不用重来：素材和结构留在工程里，改字幕/换镜头只重渲，几分钟出新版。

必须人工确认的只有两件：**花钱的生成调用**、**成片验收**。其余（转写、排版、卡点、渲染、导出、发微信）Hermes 全自动。

## 不能用的地方与风险

- **没有生成模型 = 没有新面孔**。Hypit 渲染的是「已有素材 + 代码画的画面」。要换脸、生成数字人、生成新 B-roll，必须有 HypiHub 或第三方 key，按条计费（官方示例 $1.07–1.15/条，还不含失败重试）。
- **词级对齐这一步没跑通**。本地 WhisperX 要 Python <3.14（本机 3.14.9），装它要拉 5.3G 以上的 CUDA 依赖，15 分钟没装完，已停在中途。要拿词级时间轴，现实选项是：托管 WhisperX（花钱）或我另装一个轻量 faster-whisper 单独跑转写再喂给 Hypit。这条不解决，「字幕锚在词上」这个卖点就用不上。
- **版权**：逐帧复刻别人的爆款结构属于二创灰区；直接搬原片画面/音频一定侵权。抖音的原创判定看画面与音轨指纹，换字幕不改变指纹。
- **平台风控**：AI 生成/换脸内容在国内平台需显著标识（《深度合成管理规定》），抖音对未标识的 AI 人脸内容有限流和封号先例；批量同模板发布也容易被判营销号。
- **肖像与合规**：换脸到真人（主播、明星、素人）涉及肖像权，商用必须有授权；冒充他人身份是明确违法，不是灰区。
- **许可证**：自己用、给自己的客户做可以；做成对外 SaaS 或卖给第三方要单独商业授权，且不能抹掉 CLI/报告里的 Hypit 标识。
- **官方示例不等于开箱即用**：三个复刻示例都要 `npm ci` + 几百 M 素材包，且绑定具体 checkout 版本，当模板用会踩版本坑。

## 复现命令（留档）

```
npm install -g @hypit/hypit@0.3.3 --prefix /opt/data/apps/hypit-cli
npm install -g yauzl --prefix /opt/data/apps/hypit-cli
hypit capture install-browser            # 失败则手动解压 chrome-linux64.zip
hypit runtime up --project . --runtime hypit.runtime.json
hypit check chat.svml --project .
hypit build chat.svrun --project . --runtime hypit.runtime.json --follow
hypit get <build-id> --output final.video --project . --to out.mp4
```