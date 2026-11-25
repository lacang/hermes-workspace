---
permalink: vault/03-research/设备/adv-lg400-便携测试应用调研
title: ADV-LG400便携测试应用调研
type: note
---

# Cardputer ADV「LG400 AQUA PORTABLE TEST」调研

调研时间：2026-11-25。触发：同一作者「硅基崛起sirise」又一张 ADV 演示截图，屏幕显示蓝色界面，逐字为「LG400 AQUA PORTABLE TEST / 输入指令: AQUA PORTABLE TEST / 倒计时:（绿色运行标记）运行 / 01:22 / OK/停止 返回」，是一个测试程序倒计时运行中的画面，像水质/水族测试。

协同：同线索另有两任务在做——①汉化 Flipper 固件（已产出 `Cardputer-ADV-汉化FlipperZero固件调研.md`，已读，本文件不重复固件来源部分）②抖音红外/机顶盒解析（目录里尚未生成文档，已跳过未等）。本文件只聚焦 LG400 AQUA 这个具体应用。

硬边界：只读调研。未刷机、未动设备、未改任何现有台账、未装付费服务、未发外部消息、未碰生产配置。`03_Research/设备/` 下原有文件只读未动。

## 结论先行

**「LG400」不是一个能对上号的产品、品牌或开源项目；这张截图大概率是作者自己写的演示/测试界面，不是一个可下载、可搬运的成品水质测试应用。** 四条硬事实：

1. 全网检索「LG400」+ 水质/便携测试/AQUA，GitHub 仓库搜索 `LG400 AQUA`、`AQUA PORTABLE TEST` 均 `total_count: 0`（网页/GitHub API 实读）；网页侧「LG400」命中的是三样无关东西——LG 水处理的 **LG BW 400 反渗透膜元件**、美国 EPA 的 **LG400 浮游植物采样 SOP 编号**、**LG400 型螺杆压缩机**。没有任何一款叫「LG400」的便携水质检测仪或开源硬件。
2. 「AQUA PORTABLE TEST」同样搜不到对应产品。唯一接近的是 In-Situ 的 **Aqua TROLL 400** 多参数水质探头（测电导率/盐度/TDS/溶解氧/ORP/pH/温度/水位，商用约 3696 美元），但名字、形态、界面都对不上截图。
3. 截图是**中文自写 UI**（「输入指令/倒计时/运行/停止/返回」），而 Cardputer ADV 现成开源固件（Bruce、Marauder、Lewis-Peter 40-app、zeromem0/cardputer_adv 的 aprecio 等）里没有一个长这样。最接近交互逻辑的是 zeromem0 固件的 `aprecio`（定时向串口发一行指令、倒计时、运行/停止），但其界面是**纯英文**（`aprecio / SENDING / ... every 1s sent N / UART2 / TX=`），和截图不是同一个 app。
4. 界面上没有任何传感器读数（无 pH/余氯/TDS/溶氧数值），只有「倒计时 01:22」——这是**定时/流程演示**的特征，不是真实测量。ADV 本体也没有板载水质传感器。

**值不值得搬：不值得，连搬的对象都不存在。** 没有成品包、没有确切产品、没有传感器硬件证据。详见对比节。

## 一、「LG400」是什么——检索结果

按 github-repo-research 打法多形态检索（裸词/带空格/中英/电商/论坛），结论一致：无对应物。

| 检索命中 | 实际是什么 | 与截图关系 | 档位 |
|---|---|---|---|
| LG BW 400 R / AFR | LG Water Solutions 的反渗透膜元件（工业净水膜，400 ft²） | 无关，只是「LG+400」字面重合 | 网页 |
| LG400 v10（epa.gov PDF） | 美国 EPA 五大湖 GLNPO 浮游植物采样标准操作规程编号 | 无关，是文件编号不是设备 | 网页 |
| LG400-8GA/10GA | 某品牌螺杆压缩机型号表 | 无关 | 网页 |
| Aqua TROLL 400（In-Situ） | 真实多参数水质探头，12 参数，商用 ~$3696 | 唯一沾「Aqua+400+水质」边，但名字/价位/形态不符 | 网页 |
| GitHub `LG400 AQUA`、`AQUA PORTABLE TEST` | `total_count: 0` | 无此开源项目 | 网页（API 实读） |

判断：**「LG400」极可能是作者随手起的测试代号，或对某真设备型号的记忆/听写偏差，不构成一个可追溯的产品或项目。**（推断档，未拿到原视频音频/字幕确认）

## 二、「AQUA PORTABLE TEST」测什么

- 截图本身：只有「输入指令: AQUA PORTABLE TEST」+ 倒计时 + 运行，**没有任何测量数值或单位**。所以「测的是水质」只是「看起来像」，没有界面证据支撑。（视频转述+推断）
- 若「AQUA」指水质：ADV 要真测 pH/余氯/TDS/溶氧，必须外接传感器——ADV 只有 Grove PORT.A（UART2/I2C）和 EXT 14P，无板载 ADC 水质探头。需另买模拟 pH/电导/溶氧模块 + ADC 或 I2C 水质模块，做标定。截图看不到任何外接模块或读数。（推断）
- 更合理的解释：这是一个**通用「输入指令→倒计时→运行/停止」测试框架**，作者把「AQUA PORTABLE TEST」当成一条指令/测试名填进去演示，类似 aprecio 的「定时发一条串口指令」思路。01:22 是设定的倒计时，不是测量耗时。（推断）
- 「输入指令/倒计时/运行/停止」这套交互：与 zeromem0/cardputer_adv 的 `aprecio` app（MIT，UART2 Grove 口定时发送一行 payload，可选固定文本/时间/日期，间隔 1s/2s/5s/60s，运行态 SENDING/STOPPED）**交互概念高度相似，但不是同一个界面**（aprecio 全英文、无「输入指令」中文字段、无大号倒计时数字）。来源关系无法坐实。（网页源码实读 + 推断）

## 三、跑在哪个固件/APP

- 作者从没给出固件名或下载链接（延续上一条「问 AI 就行、求共享不给链接」的风格）。截图定性只能靠比对。（视频转述）
- 比对现有 Cardputer ADV 固件 app 清单：Bruce、Marauder、zeromem0/cardputer_adv（20 app，含 aprecio/irriga/Remote/REPL）、Lewis-Peter 40-app（含 Countdown/Stopwatch/Timer）、AMasetti Apps、bluedskim 固件（含 Timer 倒计时列表）——**没有一个的界面是「LG400 AQUA PORTABLE TEST / 输入指令 / 倒计时 / 大号数字 / OK 停止 返回」这套中文布局。**（网页，多仓库 README 实读）
- 一个关键吻合点：zeromem0/cardputer_adv 带 **HTTP 远程看屏 `/shot`** 和 `/app?open=NAME`，作者正是靠这个从面板抓图（其 README 明说截图经 HTTP 抓取）。但它的 app 是英文，不能直接套中文标题。
- 判定：**作者自写/AI 辅助改的测试界面的可能性最大**（情况 b/c，与汉化 Flipper 那条同一套路：拿开源底子自己改、不发布）。也可能跑在 Bruce 之类带自定义 app 能力的固件上，但无证据指向具体某一版。**无法从截图定性具体固件，标推断。** 与 Marauder/Bruce/汉化 Flipper 是「同一台设备、可能同一类开源底子」的关系，无证据表明是这些固件的官方功能。

## 四、作者是不是在把「便携测试仪器」逐个搬进 ADV

- 同一作者已确认演示过：①汉化 Flipper Zero 固件（见协同任务①文档）②红外/机顶盒相关内容（协同任务②在做）③本次 AQUA 测试界面。三张截图／线索确实显示他在持续展示 ADV 上的各种 app。
- 但要定性为「把便携测试仪器逐个搬进 ADV」**证据不足**：三条线索彼此独立，没有一条明确写出「仪器搬运/复刻」意图，也没有放出可下载的成品。「AQUA」本身连是不是真测水质都存疑（见二节）。这是**推断档，不能当结论**。
- 缺口：需要原视频字幕/口播、作者主页作品列表、是否有配套硬件照片，才能坐实「系列化搬运」。本次只读到截图片段，没拿到这些。

## 五、与现有资产对比／值不值得搬

- **ADV 正式包 1.1.2v**：现有稳定交付基线。LG400 AQUA 没有任何可验证增益，不构成替换理由。
- **T3/NAT 卡点线、xiaozhi v0.2（唯一中文但依赖云账号、未真机）**：LG400 AQUA 即使属实也只是「一个中文倒计时演示界面」，不补任何缺口，还多一层传感器依赖。
- **汉化 Flipper 调研线**：同一作者的同类「演示截图→无成品→问 AI 自己改」模式，已有结论是不搬。LG400 AQUA 完全同构。

**净结论：不值得搬，且当下无可搬之物。**

所需硬件（若真要做水质测试，全部为推断，供参考）：ADV + 外接 pH/电导率/TDS/溶氧传感器模块（模拟需 ADC、或买 I2C 数字款走 Grove）+ 标定液 + 防水探头；软件需自写驱动与标定。**这些在截图里一概没出现，作者是否真接了传感器未知。**

主要风险（有出处/推断）：①无可下载成品，源码界面可能是自写演示，搬了等于从零造；②第三方固件历史上有后门/病毒打包先例（见汉化 Flipper 文档的 L15Dev/Bitwire 警告）；③传感器标定与长期维护成本高，作者自己都说「调试改 bug 后期比较耗时」；④把演示倒计时当真测量会误导，水质读数无校准不可信。

## 六、证据档位与出处

档位定义：实测＝本次真机跑/本地算；网页＝GitHub API/网页正文实读；视频＝仅来自短视频截图/评论转述；推断＝基于网页+常识；未验证＝搜过但无证据。

| 事项 | 档位 | 出处 |
|---|---|---|
| GitHub 无 LG400 AQUA / AQUA PORTABLE TEST 仓库 | 网页 | `api.github.com/search/repositories?q=LG400+AQUA` 与 `...q=%22AQUA+PORTABLE+TEST%22` 均 `total_count:0`（2026-11-25 实读） |
| LG BW 400 是反渗透膜 | 网页 | `lgwatersolutions.com/tag/lg-bw-400-afr`、`aqua-chem.com` LG BW 400 R 规格页 |
| LG400 是 EPA 采样 SOP 编号 | 网页 | `epa.gov/system/files/documents/.../lg400.v10-phytoplankton-sampling.pdf` |
| LG400 是螺杆压缩机型号 | 网页 | scribd 螺杆压缩机说明书型号表 |
| Aqua TROLL 400 是真实多参数水质探头、~$3696 | 网页 | `in-situ.com/zh/aqua-troll-400-multiparameter-probe`、`envirotechonline.com/products/in-situ-aqua-troll-400` |
| 现有 ADV 固件均无此中文界面 | 网页 | 各仓库 README：`zeromem0/cardputer_adv`、`Lewis-Peter/cardputer-adv-firmware`、`AMasetti/Cardputer-ADV-Apps`、`bluedskim/cardputer_adv_firmware`、`m5stack-lab/cardputer-adv` |
| aprecio 是 UART2 定时发指令、界面英文 | 网页（源码实读） | `raw.githubusercontent.com/zeromem0/cardputer_adv/main/main/apps/app_aprecio/app_aprecio.cpp`（`render_main()` 全英文，L540-579） |
| 作者靠 HTTP `/shot` 抓面板图 | 网页 | `zeromem0/cardputer_adv` README「Captured off the panel over HTTP」、`/shot` 接口说明 |
| ADV 硬件无板载水质传感器、有 Grove UART2/I2C + EXT 14P | 网页 | `docs.m5stack.com/zh_CN/core/Cardputer-Adv` 规格、`developing-today/hardware-doc` cardputer-adv README |
| 截图界面逐字内容、倒计时 01:22 | 视频（截图转述） | 任务给出的截图描述，本次未见原图/原视频 |
| 「LG400」是随手代号/听写偏差 | 推断 | 全网无对应产品，基于检索结果 |
| 作者自写/AI 改、不发布 | 推断 | 界面与现成固件都不符 + 同作者历史模式 |
| 是否真接了水质传感器、是否属于「仪器搬运系列」 | 未验证 | 搜过无证据，需原视频字幕/主页作品/硬件照片 |

本次零项实测（未下载固件、未刷机、未真机验证、未接任何传感器）。

## 七、下一步

不刷机、不下载成品到生产、不改任何台账。若要继续跟进，按成本从低到高：①拿到该视频原片/字幕与作者主页作品列表，确认是否成系列、是否放出固件或硬件照；②若作者放出可下载内容，先只读核验来源/许可/是否命中后门警告，再谈上真机；③真要验证水质，独立测试机 + 自购传感器，从零写驱动，不碰 ADV 正式包 1.1.2v。本文件仅记录，不改 `Cardputer-ADV-刷机台账.md` 等任何现有台账。
