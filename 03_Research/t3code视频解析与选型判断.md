---
title: t3code视频解析与选型判断
date: 2026-11-25
type: research
tags:
- 抖音解析
- AI编程
- 选型
- T3Code
audience: 人+机器
permalink: vault/03-research/t3code视频解析与选型判断
证据档位说明: 实测=本机抓取/运行；网页=官方文档或第三方资料；视频=抽帧画面或ASR原文；推断=基于前两者的判断；未验证=拿不到证据
---

# t3code 视频解析与选型判断

## 结论先行

这条视频推荐的不是某个 AI 模型，也不是 Claude Code 的封装，而是 **T3 Code**：一个 MIT 开源、免费的「AI 编程 agent 控制平面」。它本身不写一行代码，作用是把你电脑上**已经装好并登录**的 Claude Code / Codex / Cursor 等 agent 收进一个统一界面，让你从手机、网页或另一台电脑远程看进度、批命令、换模型。

视频作者真正的爽点也不是"AI 编程多强"，而是**手机远程连电脑**：他说自己不敢用 Claude 原生手机 APP 连电脑，因为手机网络不稳、断线吓人；用 T3 Code 把各种 agent 收进一个 APP，有自己服务器就 1 秒响应，没服务器用官方免费中继 6–8 秒。

**跟我们 Evolution 的关系：方向不同，不值得装。** 我们不缺"人用手机远程审批 GUI agent"这条链路（已有自己的 chat 页 + relay），目标是脚本化 cron、无人值守、降 token；T3 Code 不降 token、不写脚本、早期版本且默认全权限 + 默认遥测。可借鉴的只有设计思想（worktree 隔离、权限分级、server/client 分离），不必引入这套东西。本轮只读，未安装。

## 一、视频档案

| 项 | 值 | 档位/出处 |
|---|---|---|
| 分享链接 | https://v.douyin.com/kapF6pRrWTA/ | 输入 |
| 跳转后 | https://www.douyin.com/video/7710295282005663296 | 实测·短链 301 |
| 标题/desc | `t3code 立马都装上！好用！ #ai #chatgpt` | 实测·tikhub 详情 |
| 作者 | 硅谷编外人员（sec_uid `MS4wLjABAAAAy-QrPugpmV5PNyDGGxCXPqmwtz3Q7HIJNVJ7BiyjGUQ`；接口里 follower_count=0，疑为字段未填，未核实） | 实测·tikhub 详情 |
| 时长/发布 | 104.234 秒；create_time 1795193015（约 2026-11-20） | 实测·tikhub 详情 |
| 互动 | 赞 11,846 / 评 481 / 分享 1,980 / 收藏 10,070（转发率 0.167，收藏率 0.85——典型的"存着以后用"工具类内容） | 实测·tikhub 详情 |
| 解析路径 | tikhub `app/v3/fetch_one_video_by_share_url`（计费 1 次，75,305 字节）；视频 14,029,441 字节，h264+aac；ASR 用 faster-whisper-small（56 段，52.3 秒） | 实测 |

原始留痕（24 小时后可能被 scratch 清理）：`/opt/data/cache/scratch/t3code_video.json`、`t3code_detail.json`、`t3code.mp4`、`t3code_asr.json`、`t3sheet_1.jpg`、`t3sheet_2.jpg`。

## 二、视频到底讲了什么

### 口播说了什么（视频·ASR 原文，节选）

转写为机器转写，专有名词有错字：`拆的GPT`＝ChatGPT，`Growl`＝Grok，`Deepsec`＝DeepSeek，`中针`疑为"终端"，`充干净式`一句存疑。下面只引能确认的部分：

- 0–9.6 秒：「玩儿克劳德 Codex Gemini 的任何大模型的，只要有手机访问电脑需求的立马装上。T3 code 的这个软件免费的，纯免费。」
- 9.6–14.6 秒：「登录你的谷歌账号，用手机连接电脑，全部都是可以连接的。」（登录谷歌账号具体指 T3 账号还是别处，未验证）
- 17.8–34.6 秒：讲为什么不敢用 Claude 原生 APP 手机连电脑——「电脑的网络极度稳定，但是手机的网络它不稳的，一会儿断线了怎么办……我吓死了。」
- 34.6–45.4 秒：「我通过 T3 code 直接访问我电脑里的终端……这是 T3 code 的页面，你可以把你任何的智能体接进来，不论是 Grok 和 DeepSeek，克劳德还是任何 ChatGPT 随便。」
- 47.1–57.4 秒：拿 ChatGPT 手机端连电脑端做对比，说那个"绿色小电脑"「至少 10 秒钟」。
- 57.4–70.4 秒：「如果你自己有点服务器，直接把 T3 code 接到你的服务器上，说句话打开这个 APP 一秒钟……0.5 秒全搞定，巨丝滑。」
- 70.4–80.3 秒：「我现在根本在手机里不可能打开 ChatGPT，也不可能打开 GPT，也不可能打开克劳德，我只用一个 T3 code 全部收进来，真太香。」
- 83.4–103.8 秒：没服务器就用官方免费服务器，「大概也是 6–8 秒」，他自己要 1 秒所以搭了服务器，「8–10 秒……应该不超过 8 秒钟」。

一句话：**这是一个"手机远程控制本机 AI agent"的体验视频，卖点是免费、快、统一入口；不是编程能力测评。**

### 画面里有什么（视频·抽帧 1 帧/3 秒 + 逐格视觉）

实拍 Mac 显示器（不是纯录屏，能看到 Dock、LG 标、手指指点），完整 35 格联系表已落盘。可辨认界面文字：

- Dock 悬浮提示 **「T3 Code (Beta)」**——确认全名与视频标题里的 `t3code` 是同一个东西。
- 顶部「选择资料夹」「新建工作空间」；工作区示例目录 `jewelry-cost`、`jewelry-inventory`、`ai-memory-config`；示例任务「根据需求，用三步无代码的方式搭建一个电商网站」。
- 侧栏「新建 / 搜索 / 历史 / 外部模式 / 更多」；底部「描述任务或提出问题」「发送」「深度思考」。
- 模型选择弹窗列出：**Claude Opus 4.5 / Claude Sonnet 4.5 / Claude Fable 5.2 / Grok 4.7 / DeepSeek-V4.1-Flash**，强度 Low / Medium / High / Extra High / Unlimited。（画面文字照录，官方命名未核验）
- 后段反复切到 **ChatGPT 桌面端**（「询问 ChatGPT」「创建图像 / 帮我写」）做对比或模型切换演示。
- 没有出现 GitHub 地址、浏览器地址栏、终端命令行或视频字幕——所有文字都是软件 UI。

## 三、t3code 到底是什么（网页·官方与第三方）

- **全名**：T3 Code。官网 https://t3.codes/ ；主仓库 https://github.com/pingdotgg/t3code （MIT，页面显示 77,999 stars，建于 2026-02-08；主要贡献者 juliusmarminge、t3dotgg）。t3dotgg 即 Theo Browne（T3 stack 作者），与视频界面的 T3 品牌一致（推断）。
- **定位**：开源 AI 编码 agent 的**控制平面**（control plane），不是大模型、不是 IDE fork、不是云沙箱。跑在你机器上，驱动本机已装且已登录的 Claude Code、Codex、Cursor、OpenCode、Grok Build、Antigravity、Kiro、Pi、fx 以及任意 ACP agent；你原有订阅直接用，**不转售 token、不加价**（BYOS）。
- **能力**：多 agent 统一线程、线程中途换模型/把任务从 Claude 交接给 Codex；每条线程独立 Git worktree，inline diff，一键 commit / push / PR；host server + 桌面/Web/iOS/Android 客户端共享同一批线程；远程可走局域网、Tailscale 或 T3 Connect。
- **装法**（网页·官方安装文档）：桌面 App（brew/winget/scoop/yay/nix/deb/AppImage）或 CLI `curl -fsSL https://t3.codes/install.sh | sh`（装 `t3` 到 `~/.local/bin`）；`t3` 开 Web 界面，`t3 serve` 只起服务，`t3 up` 远程，`t3 service install` 常驻，`npx t3@latest` 可免安装试。服务端要 Node.js 22.13+（另一版文档写 `^22.16 || ^23.11 || >=24.10`），且**至少一个 provider CLI 已安装并登录**（如 `claude auth login` / `codex login`）。
- **版本**：稳定版 v0.1.11（2026-11-19），另有 v0.1.12 nightly——早期版本。
- **跟 Claude Code / Codex / Cursor 的区别**：那几个是"干活的 agent / IDE"，T3 Code 是"管这些 agent 的上层调度台"，价值在并行隔离、跨设备审批和统一入口，不在代码能力本身。

## 四、跟咱们 Evolution / 编程效率的关系（推断）

我们是 Docker 容器里的 Hermes Agent v0.23.1，无 GUI，Provider 是 DeepSeek，路线是外接工作流、脚本化 Cron、降 token 成本。逐条对照：

| 我们关心的事 | T3 Code 有没有帮助 |
|---|---|
| 脚本化 cron / 无人值守 | 无。它是"人在环里审批"的 GUI，核心场景是手机看进度、点批准 |
| 降 token 成本 | 无。BYOS 意味着继续花你已有订阅的钱，不省 token；它自己也不产出代码 |
| 让 agent 写脚本改代码 | 间接。它调 Claude Code / Codex 干活，但那是我们用 CLI 直接就能做的事，多一层 GUI 不增加能力 |
| 无 GUI 服务器场景 | 不匹配。它需要 Node 22+ 服务端 + 桌面/手机客户端；视频里"接自己服务器"那套，与我们已有的容器内 API relay + 手机 chat 页同构，没必要再叠一层 |
| 值得抄的设计 | ①每条线程独立 worktree 避免并行提交打架；②四档权限（Supervised / Auto-accept edits / Auto / Full access）提醒我们自己的 agent 权限要显式设定；③server/client 分离、瘦客户端 |

一句判断：**它是给人用的 IDE 遥控器，不是给无人值守服务器用的效率工具。** 对主人个人在 Mac 上跑 Claude Code 时想用手机远程批命令，可能有价值；对 Hermes Evolution 这条线没有直接贡献。

## 五、如果要装，代价与坑（网页）

- 钱：软件免费、MIT；但**必须自带已付费的 provider 订阅**（Claude / Codex / Cursor 等），T3 Code 本身不提供模型。
- 登录：host 上要给每个 provider 跑登录命令；视频里说"登录谷歌账号"，与官方 provider 登录流程是什么关系未验证。
- 环境：Node.js 22.13+；至少一个已认证 provider CLI；host 必须常开机、可达，远程访问才成立。Intel Mac 没有预编译 `t3` CLI，要源码构建。
- 权限坑：**默认权限模式是 Full access**（不改就自动改文件、执行命令无提示），生产仓库要手动切 Supervised。
- 隐私坑：默认开启匿名遥测（provider/模型、turn 成功与否、版本、OS）。
- 稳定性坑：v0.1.x 早期；更新会重启 server 打断在跑的 agent；有社区 issue 报告自更新后 SQLite 损坏（v0.1.9→v0.1.11，因果未确认）。官方强调 `t3.codes` 是唯一官方下载站，别从别的站下安装包。

## 六、未验证项

- 作者粉丝数、视频播放量（接口 `play_count=0`），只用了点赞/收藏/分享。
- 视频画面里的 `DeepSeek-V4.1-Flash`、`Grok 4.7`、`Claude Fable 5.2` 是否官方命名、DeepSeek 走什么 provider 接入，未查到官方说明。
- 视频里的 Beta 界面与官网稳定版 v0.1.11 是否同一版本，未核对。
- "登录谷歌账号"具体账户体系，未验证。
- 本轮未安装、未登录任何服务、未改任何生产配置，上述安装与成本信息均为网页资料，非本机实测。

## 证据索引

| 档位 | 内容 | 出处 |
|---|---|---|
| 实测 | 短链跳转 aweme_id、desc、作者、时长、互动、mp4 直链 | tikhub `GET /api/v1/douyin/app/v3/fetch_one_video_by_share_url` |
| 视频 | 口播内容 56 段 | faster-whisper-small 转写 `t3code_asr.json` |
| 视频 | 全名、界面、模型列表、演示任务 | 抽帧联系表 `t3sheet_1.jpg` / `t3sheet_2.jpg` 逐格读图 |
| 网页 | 定位、能力、安装、版本、BYOS、权限与遥测 | https://github.com/pingdotgg/t3code 、https://t3.codes/ |
| 网页 | v0.1.11、4 档权限、安装前提、更新/SQLite 坑、横向对比 | https://trtc.io/blog/details/t3-code （2026-11-24） |
| 推断 | 跟 Evolution 的关系、值不值得装 | 本报告第四、五节 |
