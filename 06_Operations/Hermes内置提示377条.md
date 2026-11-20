---
permalink: vault/06-operations/hermes-内置提示-377-条
title: Hermes内置提示377条
type: note
---

# Hermes 内置启动提示全文（377 条）

来源 `locales/zh.yaml` 的 `tips.t001`–`t377`；会话启动或 `/clear` 时由 `hermes_cli/tips.py` 随机抽 1 条显示（377 选 1）。

编号即原文 key，便于对照源码或语言包。

## 斜杠命令（60 条）

- **t001** /bg <prompt> 会在独立会话中运行任务，当前会话保持空闲；/btw <question> 可就本次对话提一个旁支问题，而不打断当前进程。
- **t002** /branch 会从当前会话分叉出一个新会话，让你探索另一条思路而不丢失已有进展。
- **t003** /compress 可在对话变长时手动压缩上下文。
- **t004** /rollback 会列出文件系统检查点——可把代理修改过的文件恢复到任意先前状态。
- **t005** /rollback diff 2 可预览自检查点 2 以来的改动，而不会恢复任何内容。
- **t006** /rollback 2 src/file.py 可从指定检查点恢复单个文件。
- **t007** /title "my project" 为会话命名——之后可用 /resume 或 hermes -c 恢复。
- **t008** /resume 可从之前已命名的会话中接着上次的进度继续。
- **t009** /queue <prompt> 把消息排入下一回合，不打断当前回合。
- **t010** /undo 会从对话中移除最后一轮用户/助手交流。
- **t011** /retry 会重新发送你的上一条消息——当代理的回复不太理想时很有用。
- **t012** /verbose 循环切换工具进度的显示方式：off → new → all → verbose。
- **t013** /reasoning high 可加深模型的思考深度。/reasoning show 会显示推理过程。
- **t014** /fast 切换优先处理，以获得更快的 API 响应（取决于提供方）。
- **t015** /yolo 会在本会话剩余时间内跳过所有危险命令的批准提示。
- **t016** /model 可在会话中途切换模型——试试 /model sonnet 或 /model gpt-5。
- **t017** /model --global 会永久更改你的默认模型。
- **t018** /personality pirate 可设置一个有趣的人格——从 kawaii 到 shakespeare 共有 14 种内置选项。
- **t020** /statusbar 切换常驻状态栏，显示模型、tokens、上下文占用百分比、费用和耗时。
- **t021** /tools disable browser 会在当前会话中临时移除浏览器工具。
- **t022** /browser connect 通过 CDP 把浏览器工具连接到你正在运行的 Chromium 系浏览器。
- **t024** /cron 管理定时任务——设置周期性提示词，并投递到任意平台。
- **t025** /reload-mcp 无需重启即可热重载 MCP 服务器配置。
- **t026** /usage 显示 token 用量、费用明细和会话时长。
- **t027** /insights 显示最近 30 天的用量分析。
- **t028** /paste 会检查剪贴板中是否有图片，并将其附加到你的下一条消息。
- **t029** /profile 显示当前激活的配置档及其主目录。
- **t030** /config 一览你当前的配置。
- **t031** /stop 会终止代理启动的所有正在运行的后台进程。
- **t084** /reasoning low 或 /reasoning minimal 把思考深度降到默认值（medium）以下——响应更快、更省钱。
- **t123** /moa 把一个高难度提示词路由到你配置的 Mixture of Agents 模型组合。
- **t146** /plan 把 markdown 格式的实施计划写入 .hermes/plans/，不执行任何操作。
- **t154** /voice on 在 CLI 中启用语音模式。Ctrl+B 切换按键说话录音。
- **t165** /sethome 把某个聊天标记为主频道，用于接收定时任务的投递。
- **t193** /rollback 同时也会撤销对话回合，因此代理不会记住被回滚的更改。
- **t284** /steer <prompt> 会在下一次工具调用后注入一条备注——在任务中途调整方向而不打断执行。
- **t285** /goal <text> 设定一个持续的 Ralph 循环目标——Hermes 会一回合接一回合自动继续，直到评审判定完成。
- **t286** /snapshot create [label] 保存 Hermes 配置的完整状态快照；之后可用 /snapshot restore <id> 回退。
- **t287** /copy [N] 把最后一条助手回复复制到剪贴板，加数字则复制倒数第 N 条。
- **t288** /redraw 强制完整重绘界面，修复 tmux 调整大小或鼠标选择后残留的终端错位。
- **t289** /agents（别名 /tasks）显示当前会话中活跃的代理和运行中的后台任务。
- **t290** /footer 切换最终回复上的网关页脚，页脚显示模型、上下文百分比和 cwd。
- **t291** /busy queue|steer|interrupt 控制 Hermes 工作时按 Enter 的行为。
- **t293** /approve session|always 以你选择的信任范围运行待批准的危险命令；/deny 则拒绝它。
- **t294** /restart 会先等待活跃运行结束，再平滑重启网关，恢复后通知请求者。
- **t295** /kanban boards switch <slug> 可在聊天中直接切换当前的多项目看板。
- **t296** /reload 把 ~/.hermes/.env 重新加载到运行中的会话——无需重启即可使用新的 API 密钥。
- **t334** /new 原地开启新会话（别名 /reset）——新的会话 ID、干净的历史记录，CLI 保持打开。
- **t335** /clear 清空终端屏幕并同时开启新会话——一个快捷方式完成视觉重置。
- **t336** /history 在 CLI 内直接打印当前对话——方便快速回顾。
- **t337** /save 把当前对话写入磁盘，而不结束会话。
- **t338** /status 一览会话信息：ID、标题、模型、token 用量和已用时间。
- **t339** /image <path> 为下一条提示词附加本地图片文件，无需粘贴或拖放。
- **t340** /platforms 在聊天中直接显示网关和消息平台的连接状态。
- **t341** /commands 分页列出全部斜杠命令和已安装技能——在没有 Tab 补全的平台上很有用。
- **t342** /toolsets 列出所有可用工具集，让你知道 -t/--toolsets 接受哪些值。
- **t343** /voice tts 切换仅 TTS 模式——代理的回复会朗读出来，但你仍然用打字输入提示词。
- **t344** /reload-skills 重新扫描 ~/.hermes/skills/，让直接放入的技能无需重启会话即可出现。
- **t345** /indicator kaomoji|emoji|unicode|ascii 选择代理运行期间 TUI 忙碌指示器的样式。
- **t346** /debug 上传支持包（系统信息 + 日志）并返回可分享的链接——在聊天中也能用。

## hermes 命令行参数（64 条）

- **t048** hermes -c 恢复你最近的 CLI 会话。hermes -c "project name" 按标题恢复。
- **t049** hermes -w 创建一个隔离的 git worktree——非常适合并行代理工作流。
- **t050** hermes -w -q "Fix issue #42" 把 worktree 隔离与一次性查询结合起来。
- **t051** hermes chat -t web,terminal 只启用指定的工具集，让会话更专注。
- **t052** hermes chat -s github-pr-workflow 在启动时预加载一个技能。
- **t053** hermes chat -q "query" 运行一次非交互式查询后退出。
- **t054** hermes chat --max-turns 1000 覆盖默认的每回合 500 次迭代上限。
- **t055** hermes chat --checkpoints 在每次破坏性文件更改之前启用文件系统快照。
- **t056** hermes --yolo 在整个会话中绕过所有危险命令的批准提示。
- **t057** hermes chat --source telegram 为会话打上标签，便于在 hermes sessions list 中筛选。
- **t058** hermes -p work chat 在指定配置档下运行，而不更改你的默认配置档。
- **t059** hermes doctor --fix 诊断并自动修复配置和依赖问题。
- **t060** hermes dump 输出精简的安装环境摘要——非常适合用于 bug 报告。
- **t061** hermes config set KEY VALUE 会自动把密钥写入 .env，其余内容写入 config.yaml。
- **t062** hermes config edit 用你的默认编辑器打开 config.yaml。
- **t063** hermes config check 扫描缺失或过期的配置项。
- **t064** hermes sessions browse 打开一个带搜索功能的交互式会话选择器。
- **t065** hermes sessions stats 按平台显示会话数量以及数据库大小。
- **t066** hermes sessions prune --older-than 30 清理旧会话。
- **t067** hermes skills search react --source skills-sh 在 skills.sh 公共目录中搜索。
- **t068** hermes skills check 扫描已安装的 hub 技能是否有上游更新。
- **t069** hermes skills tap add myorg/skills-repo 添加自定义的 GitHub 技能源。
- **t070** hermes skills snapshot export setup.json 导出你的技能配置，用于备份或分享。
- **t071** hermes mcp add github --command npx 可从命令行添加 MCP 服务器。
- **t072** hermes mcp-serve 把 Hermes 本身作为 MCP 服务器运行，供其他代理使用。
- **t073** hermes auth add 允许你添加多个 API 密钥，用于凭据池轮换。
- **t074** hermes completion bash >> ~/.bashrc 为所有命令和配置档启用 Tab 补全。
- **t075** hermes logs -f 实时跟踪 agent.log。--level WARNING --since 1h 可筛选输出。
- **t076** hermes backup 把整个 Hermes 主目录打包成 zip 备份。
- **t077** hermes profile create coder 创建一个隔离的配置档，它会成为一条独立命令。
- **t078** hermes profile create work --clone 把你当前的配置和密钥复制到新配置档。
- **t079** hermes update 会自动把新的内置技能同步到所有配置档。
- **t080** hermes gateway install 把 Hermes 设置为系统服务（systemd/launchd）。
- **t081** hermes memory setup 让你配置外部记忆提供方（Honcho、Mem0 等）。
- **t082** hermes webhook subscribe 创建带 HMAC 校验的事件驱动 webhook 路由。
- **t085** hermes models 把视觉、压缩和辅助任务路由到更便宜的模型——后台 token 成本可降低 85% 以上，且不影响你的主聊天模型。
- **t129** hermes profile export coder -o backup.tar.gz 创建一个可移植的配置档归档。
- **t134** hermes sessions export backup.jsonl 导出所有会话，用于备份或分析。
- **t135** hermes -r SESSION_ID 按 ID 恢复任意指定的历史会话。
- **t142** hermes skills install official/security/1password 从仓库安装可选技能。
- **t158** hermes gateway install 把它设置为开机自启的系统服务。
- **t184** hermes mcp 打开一个交互式选择器，列出 Nous 认证的 MCP，一键即可安装。
- **t185** hermes mcp catalog 列出随仓库分发的 Nous 认证 MCP 服务器。
- **t186** hermes mcp install <name> 安装目录中的条目，提示输入凭据，并让你选择要启用哪些工具。
- **t196** hermes chat -Q 启用静默模式，适合程序化调用——不显示横幅和加载动画。
- **t208** hermes acp 以 ACP 服务器方式运行 Hermes，用于集成 VS Code、Zed 和 JetBrains。
- **t212** hermes auth add nous 或 hermes auth add openai-codex 可配置基于 OAuth 的提供方。
- **t215** hermes status --deep 会对所有组件运行更深入的诊断检查。
- **t275** hermes import-agent openclaw --dry-run 预览 OpenClaw 迁移结果，不会写入任何内容。
- **t303** hermes curator run --dry-run 预览策展器将归档或合并的内容，不会实际改动任何东西。
- **t304** hermes curator pin <skill> 硬性保护某个技能，使其既不被自动归档，也不被代理的 skill_manage 工具修改。
- **t305** hermes curator rollback 从运行前快照恢复技能——备份位于 skills/.curator_backups/。
- **t306** hermes auth reset <provider> [target] 清除整个凭据池的冷却和耗尽标记，也可按索引、id 或标签只清除某一条凭据。
- **t347** hermes -z "<prompt>" 是最纯粹的一次性调用：只在 stdout 输出最终答案，别无其他——非常适合在脚本中做管道处理。
- **t348** hermes chat --pass-session-id 把会话 ID 注入系统提示词，让代理可以引用自己的会话。
- **t349** hermes chat --image path/to/pic.png 为单次 -q 查询附加本地图片，无需单独上传步骤。
- **t350** hermes chat --ignore-user-config 跳过当前用户配置——适合可复现的 bug 报告和 CI 运行。
- **t351** hermes chat --source tool 为程序化聊天打标签，让它们不会挤占 hermes sessions list。
- **t352** hermes dump --show-keys 包含脱敏后的 API 密钥指纹，便于更深入的支持排查。
- **t353** hermes sessions rename <ID> "new title" 可重命名任意历史会话；hermes sessions delete <ID> 删除一个会话。
- **t355** hermes fallback 交互式管理 fallback_model 链——无需手动编辑 config.yaml。
- **t356** hermes pairing 轮换私聊配对令牌——轮换后第一个发消息的人获得机器人的访问权。
- **t357** hermes setup 通过一个交互式流程引导首次用户完成提供方、密钥和平台的接入。
- **t358** hermes status --deep 对每个组件运行完整健康检查；不带参数的 hermes status 是快速概览。

## @ 引用注入（8 条）

- **t032** @file:path/to/file.py 可将文件内容直接注入到你的消息中。
- **t033** @file:main.py:10-50 只注入文件的第 10-50 行。
- **t034** @folder:src/ 注入目录树列表。
- **t035** @diff 把你未暂存的 git 改动注入到消息中。
- **t036** @staged 注入你已暂存的 git 改动（git diff --staged）。
- **t037** @git:5 注入最近 5 次提交及完整补丁。
- **t038** @url:https://example.com 抓取网页内容并注入到消息中。
- **t040** 可组合多个引用："Review @file:main.py and @file:test.py for consistency."

## 输入与快捷键（15 条）

- **t041** Alt+Enter 插入换行以进行多行输入。（Windows Terminal 会拦截 Alt+Enter——请改用 Ctrl+Enter。）
- **t042** Ctrl+C 中断代理。2 秒内连按两次则强制退出。
- **t043** Ctrl+Z 把 Hermes 挂起到后台——在 shell 中运行 fg 即可恢复。
- **t044** Tab 键接受自动建议的灰色提示文字，或补全斜杠命令。
- **t046** Alt+V 把剪贴板中的图片粘贴到对话中。
- **t047** 粘贴 5 行以上的内容会自动保存为文件，并在原位插入一个简短引用。
- **t114** read_file 自动去重——重新读取未更改的文件只会返回一个轻量占位。
- **t248** Ctrl+C 有 5 个优先级层级：取消录音 → 取消提示 → 取消选择器 → 中断代理 → 退出。
- **t263** 压缩器会先做一次廉价预处理：在 LLM 运行之前，超过 200 字符的工具输出会被替换为占位符。
- **t269** 语音录制键可通过 config.yaml 中的 voice.record_key 配置——不限于 Ctrl+B。
- **t276** 粘贴的带引号或转义空格的文件路径会被自动处理——无需手动清理。
- **t277** 斜杠命令永远不会触发大段粘贴折叠——带大参数的 /command 也能正常工作。
- **t281** 配置中的 MCP ${ENV_VAR} 占位符会在服务器启动时解析——包括来自 ~/.hermes/.env 的变量。
- **t313** 在 TUI 中按 Ctrl+G 或 Ctrl+X Ctrl+E，可在 $EDITOR 中编辑输入缓冲区，适合长的多行提示词。
- **t328** tts.providers.<name>.type: command 可接入任何命令行 TTS 引擎，使用 {input_path} 和 {output_path} 占位符。

## 安全·审批·隐私（13 条）

- **t095** 设置 approvals.mode: smart，让 LLM 自动批准安全命令并自动拒绝危险命令。
- **t106** provider_routing 控制 OpenRouter 提供方的排序、白名单和黑名单。
- **t127** 每个配置档都有自己独立的配置、API 密钥、记忆、会话、技能和定时任务。
- **t152** 若已安装 faster-whisper，语音模式无需任何 API 密钥即可使用（免费的本地语音转文字）。
- **t167** 危险命令批准有 4 个层级：once、session、always（永久允许列表）、deny。
- **t168** 智能批准模式使用 LLM 自动批准安全命令，并标记危险命令。
- **t169** SSRF 防护会阻止访问私有网络、回环地址、链路本地地址和云元数据地址。
- **t173** config.yaml 中的 command_allowlist 可永久批准特定的 shell 命令模式。
- **t188** 按服务器过滤工具：tools.include 设置白名单，tools.exclude 设置黑名单。
- **t229** execute_code 的 7 个沙箱工具（web_search、terminal、read/write/search/patch）通过 RPC 调用——永不进入上下文。
- **t265** 较长的危险命令（超过 70 字符）在审批提示中会提供“查看”选项，让你先看完整内容。
- **t307** credential_pool_strategies.<provider>: round_robin 会均匀轮换密钥，而不是默认的 fill_first。
- **t308** 按工具设置 use_gateway: true，可让 web、image、tts 或 browser 走你的 Nous 订阅——无需额外密钥。

## 记忆与技能（22 条）

- **t083** 省钱技巧：hermes tools 可禁用不用的工具，hermes skills config 可精简技能。
- **t105** 可在 config.yaml 的 agent.personalities 下定义自定义人格。
- **t122** 代理会自动把偏好、纠正和环境信息保存到记忆中。
- **t136** 记忆是冻结快照——更改只会在下次会话启动时才出现在系统提示词中。
- **t137** 记忆条目会自动扫描提示词注入和数据外泄模式。
- **t138** 代理有两个记忆存储：个人笔记（约 2200 字符）和用户画像（约 1375 字符）。
- **t139** 你对代理的纠正（"不对，这样做"）通常会被自动保存到记忆中。
- **t140** 内置 80 多个技能，涵盖 github、creative、mlops、productivity、research 等领域。
- **t141** 每个已安装的技能都会自动成为一条斜杠命令——输入 / 即可查看全部。
- **t143** 技能可限定特定操作系统——有些只在 macOS 或 Linux 上加载。
- **t144** config.yaml 中的 skills.external_dirs 允许你从自定义目录加载技能。
- **t145** 代理可以用 skill_manage 创建自己的技能，作为程序性记忆。
- **t147** 定时任务可附加技能：hermes cron add --skill blogwatcher "Check for new posts"。
- **t172** 上下文文件（.hermes.md、AGENTS.md）在加载前会进行提示词注入安全扫描。
- **t174** 上下文达到阈值时会自动压缩——记忆会被写入，历史会被总结。
- **t177** Hermes 从 .hermes.md、AGENTS.md、CLAUDE.md 或 .cursorrules 加载项目上下文（取首个匹配）。
- **t178** 子目录中的 AGENTS.md 文件会随着代理进入相应文件夹而逐步被发现。
- **t223** 网关会话重置之前，Hermes 会在后台自动把重要事实写入记忆。
- **t242** 任何网站都可以通过 /.well-known/skills/index.json 公开技能——技能中心会自动发现它们。
- **t243** 技能审计日志位于 ~/.hermes/skills/.hub/audit.log，记录每一次安装和移除操作。
- **t282** 来自可信仓库（NousResearch）的技能获得 'trusted' 安全级别；社区技能会经过额外扫描。
- **t283** 技能隔离区位于 ~/.hermes/skills/.hub/quarantine/，存放等待安全审查的技能。

## 网关·消息平台·定时任务（25 条）

- **t101** 设置 cron.wrap_response: false，投递代理的原始输出，不带定时任务的页眉/页脚。
- **t118** text_to_speech 把文字转换为音频——在 Telegram 上以语音气泡形式播放。
- **t119** send_message 可在会话内向任意已连接的消息平台发送消息。
- **t130** 如果两个配置档不慎共用同一个机器人 token，第二个网关会被阻止并给出明确的错误提示。
- **t148** 定时任务的投递目标包括 telegram、discord、slack、email、sms 以及 12 个以上其他平台。
- **t149** 如果定时任务的回复以 [SILENT] 开头，则不会投递——适合仅做监控的任务。
- **t150** 定时任务支持相对延迟（30m）、固定间隔（every 2h）、cron 表达式和 ISO 时间戳。
- **t151** 定时任务在全新的代理会话中运行——提示词必须自成一体。
- **t156** Telegram、Discord、WhatsApp 和 Slack 上的语音消息会被自动转写。
- **t157** Hermes 可运行在 21 个消息平台上：Telegram、Discord、Slack、WhatsApp、Signal、Matrix、IRC、Microsoft Teams、邮件等。
- **t159** 钉钉使用 Stream 模式——无需 webhook 或公网 URL。
- **t160** BlueBubbles 通过本地 macOS 服务器把 iMessage 接入 Hermes。
- **t163** Discord 语音频道模式：机器人加入语音频道，转写语音并用语音回复。
- **t166** 网关支持基于不活动时间的超时——活跃的代理可以无限期运行。
- **t216** 定时任务可以附带一个 Python 脚本（--script），其 stdout 会作为上下文注入提示词。
- **t217** 定时任务脚本存放在 ~/.hermes/scripts/，在代理运行之前执行——非常适合数据采集流水线。
- **t236** 委派带有心跳线程——子代理的活动会传递给父代理，避免网关超时。
- **t241** 网关按会话缓存 AIAgent 实例——销毁这个缓存会破坏 Anthropic 的提示词缓存。
- **t292** 在 Telegram 私聊中，/topic 启用用户自管理的多会话话题模式——/topic <id> 可原地恢复过去的会话。
- **t297** 设置 no_agent=True 的 cronjob 会按计划运行脚本并直接发送其 stdout——零 tokens，不经过 LLM。
- **t298** 定时任务脚本 stdout 为空表示静默运行——不发送任何内容，非常适合阈值监控。
- **t300** 网关钩子位于 ~/.hermes/hooks/<name>/，包含 HOOK.yaml 和 handler.py——处理函数必须命名为 `handle`。
- **t301** 钩子事件包括 gateway:startup、session:start、agent:step，以及 command:* 通配订阅。
- **t302** 放一份 ~/.hermes/BOOT.md 清单，再加一个 gateway:startup 钩子，每次启动都会以一次性代理执行它。
- **t320** display.tool_progress_command: true 会在消息平台上开放 /verbose；默认它仅限 CLI。

## 模型·成本·故障转移（22 条）

- **t087** 设置 display.streaming: true，即可在模型生成时实时看到 tokens 逐个出现。
- **t088** 设置 display.show_reasoning: true，可观看模型的思维链推理。
- **t096** 在 config.yaml 中设置 fallback_model，可自动故障转移到备用提供方。
- **t104** config.yaml 中的快捷命令可即时运行 shell 命令，零 token 消耗。
- **t197** 轨迹保存（--save-trajectories）会记录完整的工具调用轨迹，可用于模型训练。
- **t202** 提示词缓存（Anthropic）通过复用已缓存的系统提示词前缀来降低成本。
- **t204** 智能模型路由可以把简单问题自动分流到更便宜的模型。
- **t209** 自定义提供方：在 config.yaml 的 custom_providers 下保存命名端点。
- **t211** credential_pool_strategies 支持 fill_first、round_robin、least_used 和 random 轮换策略。
- **t237** 当提供方返回 HTTP 402（需要付费）时，辅助客户端会自动回退到下一个提供方。
- **t238** agent.tool_use_enforcement 会引导那些只描述操作而不调用工具的模型——对 GPT/Codex 自动启用。
- **t254** 按任务设置委派模型：配置中的 delegation.model 和 delegation.provider 可把子代理路由到更便宜的模型。
- **t255** delegation.reasoning_effort 独立控制子代理的思考深度。
- **t259** GPT 和 Codex 模型会获得专门的系统提示词指引，强调工具纪律和强制使用工具。
- **t260** Gemini 模型会获得针对性指令：使用绝对路径、并行调用工具、使用非交互式命令。
- **t273** 按任务覆盖辅助设置：在 config.yaml 中设置 auxiliary.vision.provider、auxiliary.compression.model 等。
- **t274** 辅助客户端把 'main' 视为提供方别名——解析为你实际使用的主提供方和模型。
- **t309** provider_routing.data_collection: deny 会在 OpenRouter 上排除存储数据的提供方。
- **t310** provider_routing.require_parameters: true 只路由到支持你请求中每个参数的提供方。
- **t325** auxiliary.goal_judge.model 把 /goal 评审路由到便宜快速的模型，让循环成本接近于零。
- **t327** tts.provider: piper 在 CPU 上运行支持 44 种语言的本地 TTS——语音包会自动下载到 ~/.hermes/cache/piper-voices/。
- **t372** config.yaml 中的 image_gen.model 选择 FAL 模型：flux-2/klein、gpt-image-2、nano-banana-pro 等。

## 上下文压缩（10 条）

- **t092** 设置 compression.threshold: 0.50 来控制自动压缩的触发时机（默认：上下文的 50%）。
- **t107** execute_code 运行以编程方式调用 Hermes 工具的 Python 脚本——结果不会进入上下文。
- **t108** delegate_task 默认最多可同时派生 10 个子代理（delegation.max_concurrent_children），各自拥有隔离的上下文以并行工作。
- **t175** 随着上下文占用增加，状态栏会依次变为黄色、橙色、红色。
- **t179** 上下文文件上限为 20,000 字符，超出部分会智能保留首尾截断。
- **t206** 把文件路径拖进终端，图片会自动附加，其他文件会作为上下文发送。
- **t222** 第二次及之后的压缩，压缩器会在上一次摘要的基础上更新，而不是从头开始。
- **t264** 压缩失败后，后续尝试会暂停 10 分钟，以避免反复冲击 API。
- **t270** .cursorrules 和 .cursor/rules/*.mdc 文件会被自动检测并作为项目上下文加载。
- **t271** 上下文文件会检查 10 多种提示词注入模式——不可见 Unicode、“忽略指令”、数据外泄尝试等。

## 会话管理（18 条）

- **t045** 代理工作时直接输入新消息，即可中断并重新引导它。
- **t091** 设置 display.resume_display: minimal，恢复会话时跳过完整的对话回顾。
- **t115** 把 browser.user_data_dir 设为某个文件夹即可保留一个持久的 Chromium 配置文件，网站登录状态会在会话之间保留。
- **t116** browser.chromium_args 为本地浏览器会话添加额外的 Chromium 参数，例如 --lang=de。
- **t120** todo 工具帮助代理在会话中追踪复杂的多步任务。
- **t121** session_search 可对所有历史对话进行全文搜索。
- **t131** 会话会在第一轮交流后自动生成描述性标题——无需手动命名。
- **t132** 会话标题支持谱系："my project" → "my project #2" → "my project #3"。
- **t133** 退出时，Hermes 会打印一条带会话 ID 和统计信息的恢复命令。
- **t164** group_sessions_per_user: true 让群聊中的每个人都拥有自己的独立会话。
- **t170** 会话 ID 以时间戳为前缀（20250305_091523_abcd），在 ls 和 jq 中排序自然有序。
- **t203** 代理会在后台线程中自动生成会话标题——对延迟零影响。
- **t239** agent.restart_after_turn_timeout 让进行中的回合在 /restart 进入 stop() 之前先完成；restart_drain_timeout 只是 stop() 开始后的强制中断时限。
- **t244** 过期的 git 工作树会自动清理：干净且已合并的会被移除；闲置且有未提交或未推送改动的会先归档，可用 hermes worktree restore 恢复。
- **t249** 代理运行期间的每次中断都会带时间戳记录到 ~/.hermes/interrupt_debug.log。
- **t278** 在中断模式下，代理执行期间输入的斜杠命令会绕过中断逻辑并立即执行。
- **t333** batch_runner.py --resume 按文本内容匹配已完成的提示词，因此数据集重新排序也不会重跑已完成的工作。
- **t377** --source tool 的聊天默认不出现在 hermes sessions list 中——显式指定 --source 才能看到。

## 项目·配置档·git（6 条）

- **t099** 在 config.yaml 中设置 worktree: true，可始终创建 git worktree（等同于 hermes -w）。
- **t128** 配置档名称会成为 shell 命令——'hermes profile create coder' 会创建 'coder' 命令。
- **t194** 检查点使用 ~/.hermes/checkpoints/ 中的影子仓库——绝不会触碰你项目的 .git。
- **t207** 仓库根目录下的 .worktreeinclude 列出需要复制到工作树里的被 gitignore 忽略的文件。
- **t267** 配置档名称不能与 PATH 中已有的可执行文件冲突——'hermes profile create ls' 会被拒绝。
- **t326** 检查点会跳过超过 50,000 个文件的目录，以避免在超大单体仓库上执行缓慢的 git 操作。

## 子代理与并行（5 条）

- **t112** patch 支持 V4A 格式，可在一次调用中批量编辑多个文件。
- **t124** 终端命令支持后台模式，配合 notify_on_complete 处理长时间运行的任务。
- **t125** 终端后台进程支持 watch_patterns，可在出现特定输出行时发出提醒。
- **t195** batch_runner.py 可并行处理数百个提示词，用于生成训练数据。
- **t235** delegate_task 配合 acp_command: 'claude' 可在任何平台上把 Claude Code 作为子代理启动。

## 工具与集成（26 条）

- **t093** 设置 agent.max_turns: 1000，让代理每回合可执行更多工具调用步骤。
- **t098** 设置 browser.headed: true，可在代理浏览时看到本地 Chromium 窗口。
- **t100** 设置 security.website_blocklist.enabled: true，阻止网页工具访问特定域名。
- **t109** web_extract 支持 PDF 链接——传入任意 PDF 链接即可转换为 markdown。
- **t110** search_files 基于 ripgrep，比 grep 更快——请用它代替终端中的 grep。
- **t111** patch 采用 9 种模糊匹配策略，细微的空白差异不会导致编辑失败。
- **t117** image_generate 使用 FLUX 2 Pro 生成图片，并自动进行 2 倍放大。
- **t126** terminal 工具支持 6 种后端：本地、Docker、SSH、Modal、Daytona 和 Singularity。
- **t153** 提供五种 TTS 提供方：Edge TTS（免费）、ElevenLabs、OpenAI、NeuTTS（免费本地）、MiniMax。
- **t155** 流式 TTS 边生成边逐句播放——无需等待完整回复。
- **t171** MCP 子进程收到的是经过过滤的环境——只有安全的系统变量会被传入。
- **t182** browser_exec 在一次 Python 调用中执行多个浏览器步骤——导航、提取和点击一次完成。
- **t183** browser.dialog_policy 决定如何处理页面的原生对话框：must_respond（代理用 browser_dialog 回应）、auto_dismiss 或 auto_accept。
- **t187** MCP 服务器在 config.yaml 中配置——同时支持 stdio 和 HTTP 传输。
- **t189** MCP 服务器会在运行时自动生成工具集——hermes tools 可按平台开关它们。
- **t190** MCP OAuth 支持：auth: oauth 启用基于浏览器的 PKCE 授权。
- **t225** terminal 工具会标注常见退出码：grep 返回 1 = “未找到匹配（并非错误）”。
- **t226** 失败的前台终端命令会自动重试最多 3 次，采用指数退避（2 秒、4 秒、8 秒）。
- **t227** 裸 sudo 命令会被自动改写为从 .env 管道传入 SUDO_PASSWORD——无需交互式输入。
- **t231** write_file 和 patch 会检测文件自上次读取后是否被外部修改，并对过期内容发出警告。
- **t233** MCP 服务器可以通过 sampling 反向请求 LLM 补全——代理变成了服务器的工具。
- **t234** MCP 服务器发送 notifications/tools/list_changed 即可触发工具自动重新注册，无需重启。
- **t252** 终端宽度不足 80 列时，CLI 会自动切换到紧凑模式。
- **t262** 使用云端浏览器时，localhost 和局域网 URL 会改在本地 Chromium 中打开（browser.auto_local_for_private_urls，默认开启）。
- **t266** 语音录制期间，音量可视化会根据麦克风 RMS 电平显示 ▁▂▃▄▅▆▇ 条形图。
- **t280** 每个 MCP 服务器都有自己的工具集（mcp-servername），可通过 hermes tools 单独开关。

## config.yaml 配置项（12 条）

- **t086** 在 config.yaml 中设置 display.bell_on_complete: true，长任务完成时会响铃提醒。
- **t089** 设置 display.compact: true，减少输出中的空白，让信息更紧凑。
- **t090** 设置 display.busy_input_mode: queue 可把消息排队而不打断代理；设为 steer 则通过 /steer 在运行中途注入消息。
- **t094** 设置 file_read_max_chars: 200000，提高每次 read_file 调用的最大内容量。
- **t103** config.yaml 支持环境变量替换：使用 ${VAR_NAME} 语法。
- **t214** 在配置中设置 tool_preview_length: 0，加载动画的活动信息流会显示完整文件路径。
- **t218** config.yaml 中的 prefill_messages_file 会把 few-shot 示例注入每次 API 调用，且永不保存到历史记录。
- **t224** 在 config.yaml 中设置 network.force_ipv4: true 可修复 IPv6 损坏的服务器上的卡死问题——通过给 socket 打补丁实现。
- **t240** agent.api_max_retries（默认 3）控制代理在报错之前重试失败 API 调用的次数——调低它可以更快回退。
- **t256** config.yaml 中的 display.platforms 允许按平台覆盖显示设置：{telegram: {tool_progress: all}}。
- **t257** 配置中的 human_delay.mode 模拟人类打字速度——可通过 min_ms/max_ms 设置范围。
- **t258** 配置版本迁移会在加载时自动运行——新配置键会自动出现，无需手动干预。

## 环境变量（HERMES_*）（33 条）

- **t102** HERMES_TIMEZONE 可用任意 IANA 时区字符串覆盖服务器时区。
- **t210** HERMES_EPHEMERAL_SYSTEM_PROMPT 注入一段永不写入历史记录的系统提示词。
- **t245** 配置档通过 HERMES_HOME 隔离 Hermes 状态；除非 terminal.home_mode 设为 profile，主机工具子进程仍使用你真实的 HOME。
- **t246** HERMES_HOME_MODE 环境变量（八进制，如 0701）为 Web 服务器遍历设置自定义目录权限。
- **t247** 容器模式：在 HERMES_HOME 中放置 .container-mode，主机 CLI 就会自动切换到容器内执行。
- **t250** BROWSER_CDP_URL 可把浏览器工具连接到任何运行中的 Chromium 系浏览器——支持 WebSocket、HTTP 或 host:port。
- **t251** BROWSERBASE_ADVANCED_STEALTH=true 启用基于自定义 Chromium 的高级反检测（Scale 套餐）。
- **t279** HERMES_DEV=1 会跳过容器模式检测，方便本地开发。
- **t299** HERMES_CRON_MAX_PARALLEL（默认 4）限制每次触发并行运行的定时任务数量，避免突发流量耗尽你的密钥。
- **t311** HERMES_TUI_RESUME=1 启动时自动重新连接最近的 TUI 会话——SSH 掉线后很方便。
- **t312** HERMES_TUI_THEME=light|dark|<hex> 在不设置 COLORFGBG 的终端上强制指定 TUI 主题。
- **t321** HERMES_BACKGROUND_NOTIFICATIONS=result 只在后台任务完成时通知（其他选项：concise/all/error/off）。
- **t322** HERMES_WRITE_SAFE_ROOT 把 write_file/patch 限制在指定目录前缀内；多个路径用 os.pathsep（: 或 ;）分隔。
- **t323** HERMES_IGNORE_RULES 跳过 AGENTS.md、SOUL.md、.cursorrules、记忆和预加载技能的自动注入。
- **t324** HERMES_ACCEPT_HOOKS 自动批准 config.yaml 中声明的未见过的 shell 钩子，无需 TTY 确认。
- **t329** API_SERVER_ENABLED=true 会在网关旁运行一个 OpenAI 兼容端点，可供 Open WebUI 和 LibreChat 使用。
- **t330** GATEWAY_PROXY_URL 实现分离部署：平台 I/O 在本地处理，代理工作委派给远程 API 服务器。
- **t331** MATRIX_DEVICE_ID 为 E2EE 固定一个稳定的设备 ID——不设置的话每次启动密钥都会轮换，历史消息将无法解密。
- **t359** HERMES_AGENT_TIMEOUT=0 禁用网关对运行中代理的闲置终止——适合长时间研究任务。
- **t360** HERMES_ENABLE_PROJECT_PLUGINS=1 自动加载 ./.hermes/plugins/ 下的仓库本地插件——设计上有信任门控。
- **t361** HERMES_DISABLE_FILE_STATE_GUARD=1 关闭 patch 和 write_file 上的“文件自读取后已变更”保护。
- **t362** HERMES_ALLOW_PRIVATE_URLS=true 允许 Web 工具访问 localhost 和私有网络——网关模式下默认关闭。
- **t363** HERMES_OPTIONAL_SKILLS=name1,name2 会在每个配置档首次运行时自动安装额外的可选目录技能。
- **t364** HERMES_BUNDLED_SKILLS 指向自定义的内置技能目录树——Homebrew 和 Nix 打包会用到。
- **t365** HERMES_DUMP_REQUEST_STDOUT=1 把每个 API 请求负载输出到 stdout，而不是日志文件。
- **t366** HERMES_OAUTH_TRACE=1 记录脱敏后的 OAuth 令牌交换和刷新尝试，用于排查提供方认证问题。
- **t367** HERMES_STREAM_RETRIES（默认 3）控制遇到瞬时网络错误时流式传输中途的重连次数。
- **t368** HERMES_GATEWAY_BUSY_ACK_ENABLED=false 关闭用户向忙碌代理发消息时的 ⚡/⏳/⏩ 确认提示。
- **t369** HERMES_AGENT_NOTIFY_INTERVAL（默认 180s）设置长回合中网关推送进度的频率。
- **t370** HERMES_RESTART_DRAIN_TIMEOUT（默认 900s）限制 /restart 在强制执行前等待进行中运行的最长时间。
- **t371** HERMES_CHECKPOINT_TIMEOUT（默认 30s）限制文件系统检查点的创建时间——超大单体仓库可适当调高。
- **t374** AUXILIARY_VISION_BASE_URL + AUXILIARY_VISION_API_KEY 可把视觉分析指向任意 OpenAI 兼容端点。
- **t375** API_SERVER_MODEL_NAME 自定义 /v1/models 返回的模型名——多配置档的 Open WebUI 部署必不可少。

## 插件·控制台·外观（23 条）

- **t019** /skin 可更换 CLI 主题——试试 ares、mono、slate、poseidon 或 charizard。
- **t023** /plugins 列出已安装的插件及其状态。
- **t176** SOUL.md 是代理的核心身份文件——可自定义它来塑造代理行为。
- **t180** 浏览器后端：本地 Chromium、Lightpanda、Browserbase、Browser Use 和 Firecrawl，另有 Camofox 插件。
- **t181** Camofox（反检测 Firefox）现已改为插件：hermes plugins install camofox。
- **t198** 插件有三种类型：通用插件（工具/钩子）、记忆提供方和上下文引擎。
- **t199** hermes plugins install owner/repo 可直接从 GitHub 安装插件。
- **t200** 外部记忆提供方：Honcho、Hindsight、Mem0、OpenViking 等可通过 hermes plugins install 安装。
- **t201** 插件钩子包括 pre/post_tool_call、pre/post_llm_call，以及用于规范化输出的 transform_terminal_output。
- **t219** SOUL.md 会完全替换代理的默认身份——改写它，让 Hermes 真正属于你。
- **t220** 首次运行时 SOUL.md 会自动填入默认人格。编辑它即可自定义。
- **t221** /compress <focus topic> 会把 60-70% 的摘要预算分配给你指定的主题，并大幅精简其余内容。
- **t261** config.yaml 中的 context.engine 可设为某个插件名，以采用其他上下文管理策略。
- **t268** hermes profile create backup --clone-all 会复制全部内容（配置、密钥、SOUL.md、记忆、技能、会话）。
- **t314** TUI 会内联渲染 LaTeX——$E=mc^2$ 会显示为 Unicode 数学符号，而不是原始 TeX。
- **t315** hermes dashboard 在 127.0.0.1:9119 启动本地 Web 界面——数据完全不离开本机。
- **t316** hermes dashboard 通过 xterm.js 和 WebSocket PTY 在浏览器中嵌入完整的 Hermes TUI。
- **t317** 在 ~/.hermes/dashboard-themes/ 放一个只含两种配色的 YAML，即可为整个控制台换肤。
- **t318** 控制台插件即放即用：把 manifest.json 和 JS 包放进 ~/.hermes/dashboard-plugins/——无需 npm 构建。
- **t319** 控制台主题中的 layoutVariant: cockpit 会添加一条 260px 的左侧边栏，插件可通过 sidebar 插槽填充内容。
- **t354** hermes import 恢复完整的 Hermes 备份 zip；会话 JSON/JSONL 导出文件可在控制台的“会话”页面导入。
- **t373** image_gen.provider 把图像生成路由到插件（OpenAI Images、Codex、FAL），而不使用默认方式。
- **t376** 控制台插件从 /dashboard-plugins/<name>/ 提供服务——把文件放进 ~/.hermes/dashboard-plugins/ 即可。

## 其他（15 条）

- **t039** 输入 @ 会触发文件系统路径补全——可交互式地定位到任意文件。
- **t097** 设置 privacy.redact_pii: true，在发送给 LLM 之前对用户 ID 和电话号码做哈希处理。
- **t113** read_file 在找不到文件时会推荐相似的文件名。
- **t161** Webhook 路由支持 HMAC 校验、速率限制和事件过滤。
- **t162** API 服务器提供 OpenAI 兼容端点，可与 Open WebUI 和 LibreChat 配合使用。
- **t191** 未修改任何文件时检查点零开销——默认启用。
- **t192** 回滚前会自动保存快照，因此你可以撤销这次撤销。
- **t205** 斜杠命令支持前缀匹配：/h 会解析为 /help，/mod 解析为 /model。
- **t213** API 服务器同时支持 Chat Completions 和带服务端状态的 Responses API。
- **t228** execute_code 辅助函数需要显式导入：from hermes_tools import json_parse, shell_quote, retry。
- **t230** 同一文件区域读取 3 次以上会触发警告；达到 4 次以上则被硬性拦截，以防止循环。
- **t232** V4A 补丁格式支持 Add File、Delete File 和 Move File 指令——不只是 Update。
- **t253** 快捷命令支持两种类型：exec（直接运行 shell 命令）和 alias（重定向到另一个命令）。
- **t272** GPT-5 和 Codex 在消息格式中使用 'developer' 角色，而不是 'system'。
- **t332** 只要设置了 TELEGRAM_WEBHOOK_URL 就必须设置 TELEGRAM_WEBHOOK_SECRET——可用 openssl rand -hex 32 生成。

## 附：输入框空态占位示例（11 条）

- 随便问点什么，或输入 / 查看命令…
- 总结这个文件夹里的内容
- 为收件箱里最新一封邮件起草回复
- 规划一个功能，然后一步步实现
- 找到并修复一个失败的测试
- 研究这个主题并给我写一份简报
- 这个仓库最近有什么变化？
- 把这些笔记整理成待办清单
- 解释这个错误以及如何修复
- 设置提醒或安排一个定时任务
- 输入 / 浏览命令，或按 Ctrl+P 打开命令面板