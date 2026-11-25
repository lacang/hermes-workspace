---
permalink: vault/03-research/设备/cardputer-adv-汉化-flipper-zero-固件调研
title: Cardputer-ADV-汉化FlipperZero固件调研
type: note
---

# Cardputer ADV 汉化 Flipper Zero 固件调研

调研时间：2026-11-25。触发：短视频截图（作者「硅基崛起sirise」）称在 ADV 上刷「汉化 Flipper Zero 固件」，评论问哪刷的，作者答「问豆包/问 AI 就行，调试修改 bug 后期比较耗时」，观众求共享固件。

硬边界：只读调研，未刷机、未改设备、未改任何现有台账、未下载任何固件到生产、未装付费服务、未发外部消息。所有 `03_Research/设备/` 下原有文件只读未动。

## 结论先行

**没有公开可下载的「Cardputer ADV 汉化 Flipper Zero 固件」成品包。** 视频里的说法要拆成两层看：

1. 「Cardputer 刷 Flipper Zero 固件」是真实存在的技术方向，指的是把 Flipper Zero 固件**移植**到 ESP32-S3（Cardputer ADV），社区有确凿可下载的**英文**成品 bin（下文列了确切链接、大小、sha256）。这不是官方 STM32 固件，两者架构不同，不能互刷。
2. 「**汉化**」这一层——即中文界面的 ADV Flipper 成品——**全网没找到公开可下载的 bundle**。`Flipper Zero 官方/中文固件`确实有（PhantomCN、mntm_cn 等），但那些是刷真 Flipper（STM32）的，跟 ADV 无关；M5Launcher 上能下载的中文固件是 `Bruce CN`（Bruce 的汉化），不是 Flipper 移植。

按作者那句「问 AI 就行，但调试修改 bug 后期比较耗时」判断，这次属于**情况 (b) 偏 (c)**：拿现成的开源英文移植项目，用 AI 辅助做汉化和改 bug，**没有公开成品，且明确不是开箱即用**。评论区求共享固件，作者没给出任何链接。所谓「豆包会告诉你」不是指有个现成包，而是指「你自己问 AI 怎么改」。

**值不值得搬**：不值得现在搬。缺口（中文 UI）它理论上能补，但没有成品可搬、要自己汉化+长期调 bug，风险高于收益。详见对比节。

## 一、真实性结论与三情况判定

| 情况 | 判定 | 依据 |
|---|---|---|
| (a) 真有社区做好的**汉化** Flipper Zero 固件可下载 | **否** | GitHub API 搜索 `flipper cardputer 中文`/`flipper zero esp32 汉化` 均 `total_count: 0`；M5Launcher 每日固件表、esp-atlas、各仓库 README 均无「汉化 ADV Flipper」成品；无任何网盘/简介链接流出 |
| (b) 把 Flipper 移植/开源项目汉化后 AI 辅助改，无公开成品 | **最符合** | 底层有现成开源移植（Sor3nt/ElicoftZ，英文）；作者「问 AI 就行」「调试改 bug 耗时」=自己改、未发布、求共享者拿不到 |
| (c) 纯 AI 现场生成 | **可能性低** | AI 无法从零生成可刷机固件；必然基于现成开源移植改。但作者大量借 AI 改码属实，故 (b) 中带 (c) 成分 |

「调试修改 bug 后期比较耗时」这句话本身就是答案：**不是开箱即用**，是仍在调试的个人改版。若已开箱即用，作者不会这么说，观众求共享时他也会直接甩链接。

## 二、实际刷的是什么（别被「Flipper Zero 固件」带偏）

Flipper Zero 官方固件跑在 **STM32**（STM32WB55），Cardputer ADV 是 **ESP32-S3FN8（8MB 无 PSRAM）**，架构不同，官方固件无法直接刷进 ADV。视频里「刷 Flipper Zero 固件」实际是下面这类 **ESP32 移植项目**（Flipper 的 UI/服务/应用框架搬上 ESP32）：

- **Sor3nt/Flipper-Zero-ESP32-Port**（上游，615 星，创建 2026-04-03，最后推送 2026-11-14）——真正的 ESP32 Flipper 移植主线。Cardputer ADV 是「early bring-up」，无独立合并 bin，需 `winbuild.py build --board cardputer_adv` 自己编。
- **ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer**（70 星，`fork: false` 独立仓库但 README 致谢 Sor3nt 为原始移植）——**有现成 ADV 合并 bin**（见下），是本次最可能的「刷成品」来源。
- 同类的 pinchepasta/mostly-a-Flipper（32 星）、JulesHerve/CardputerZero（从零写的 Flipper 风格固件，需 Actions 下载）、04HM4N 的 Flipper⇄Bruce 双启动等。

视频若显示的是「海豚桌面 + Flipper 风格菜单」，基本可锁定 Sor3nt/ElicoftZ 系移植；唯一中文干扰项是 M5Launcher 上的 `Bruce CN 1.17-zh`（Bruce 汉化版），但那是 Bruce 不是 Flipper。**具体哪一版无法从截图定性，标推断。**

## 三、确凿可下载渠道（均为英文成品，非汉化）

用 GitHub REST API 直接核实（HTTP 200，字段 `size`/`digest`/`published_at` 来自 API，非转述）：

**1. ElicoftZ — Flipper-cardputer_adv-merged.bin（最稳 ADV 成品）**
- 版本 tag `1.16P1`，发布 2026-07-09，标题「STABLE VERSION - V1.16 PART 1」
- 文件：`Flipper-cardputer_adv-merged.bin`
- 大小：3,099,536 字节
- sha256：`8c094ce6c87c914765548709b6e7e548780b8e13f33d4797a77e01116e29ad3d`（GitHub API `digest` 字段；未下载复算，md5 未算）
- 下载量：650
- 直链：`https://github.com/ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer/releases/download/1.16P1/Flipper-cardputer_adv-merged.bin`
- 发布页：`https://github.com/ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer/releases/tag/1.16P1`
- 许可：GitHub `license: null`，**无明确开源许可**；README 提到需额外 `sdcard.zip` 资源包解压到 FAT32 SD 卡根目录，否则很多菜单报错
- 状态：release 说明自带「Rolling Code detection (Untested)」「Authenticator (crashed)」「Recorder (broken)」等，即官方包本身也带未验证/坏掉的功能

**2. Sor3nt 上游 v2.0.0（需自编 ADV 目标）**
- 发布 2026-09-06；`furi_esp32.bin` 3,394,032 字节、`sdcard.zip` 11,136,038 字节、`bootloader.bin` 20,848 字节、`partition-table.bin` 3,072 字节
- 仓库：`https://github.com/Sor3nt/Flipper-Zero-ESP32-Port`；许可 `license: null`
- ADV 无现成合并包，需本地编译

**风险警告（有出处）**：esp-atlas 页面明确记录，一个名为 `L15Dev` / `Bitwire` 的分发版被报告**含病毒和后门**，要求只从官方仓库/web flasher 下载。第三方「共享固件」尤其要警惕这类打包。

**注意**：以上全是**英文**界面。没有一个是「汉化」成品。

## 四、与现有方案对比

- **Marauder / Bruce（英文，之前判定不交付）**：本次的 Flipper 移植同样是英文、同属 ESP32 多工具固件，且成熟度/维护不如 Bruce。**没有解决「英文」这个缺口。**
- **xiaozhi v0.2（唯一中文，但依赖小智云账号、未真机）**：唯一中文方案。汉化 Flipper 若能落地，理论上补的是「本地中文 UI、不依赖云账号」这一缺口——但**没有成品可搬**，要自己汉化+长期调 bug，等于从 xiaozhi 的「未真机」换成「未发布+要自己造」。
- **ADV 正式包 1.1.2v**：现有可交付基线，稳定。汉化 Flipper 没有任何验证证据显示能超越它，反而引入 SD 资源依赖、多项功能 untested/broken。

**净结论**：若属实也只补「中文」一点，但无成品、要自研、风险（后门包、无许可、bug 多）明确。**不建议现在投入。**

## 五、证据档位与出处

档位定义：实测＝本次真机跑/本地算；网页＝GitHub API/网页正文直接读到；视频＝仅来自短视频截图/评论转述；推断＝基于网页+常识；未验证＝搜过但无证据。

| 事项 | 档位 | 出处 |
|---|---|---|
| API 读到 ElicoftZ/Sor3nt 成品 size、sha256、时间、下载量 | 网页 | GitHub REST API（`api.github.com/repos/.../releases`）HTTP 200 |
| ElicoftZ release 页面/flash 步骤/README | 网页 | github.com/ElicoftZ/... ；esp-atlas.com/firmware/flipper-zero-meets-m5stack-cardputer |
| Sor3nt 上游 615 星、ADV early bring-up | 网页 | api.github.com + esp-atlas.com/firmware/flipper-zero-esp32-adv |
| 中文 Flipper 固件仅存于真 Flipper（STM32） | 网页 | github.com/Attack-Phantom/FlipperZero-PhantomCN-Firmware（mntm-012，GPL-3.0）、ZhaiRenGaiZaoJia/FlipperZero-CN-Firmware |
| M5Launcher 有 Bruce CN 1.17-zh、无汉化 Flipper | 网页 | palmopensource.com/soft/cardputer-latest-firmwares.php（更新 2026-11-24） |
| L15Dev/Bitwire 含病毒后门警告 | 网页 | esp-atlas.com/firmware/flipper-zero-esp32-adv |
| 「汉化 ADV Flipper」无公开成品 | 未验证（已尽力搜索） | GitHub API 两次搜索 `total_count: 0`，多引擎+上述站点均无 |
| 视频刷的具体是哪一版、是否真汉化 | 推断 | 仅凭截图与评论，未见原视频/无下载链接 |
| 作者自改+AI 辅助、未发布、非开箱即用 | 视频（转述）+推断 | 截图评论「问豆包/问 AI」「调试改 bug 耗时」 |

本次**零项实测**（未下载、未刷机、未真机验证）；sha256 为 API 提供的发布方摘要，非本地复算。

## 下一步建议

不刷机、不下载成品到生产。若日后要跟进，按成本从低到高：

1. 想要「中文 Flipper 体验」：先看 M5Launcher 的 `Bruce CN 1.17-zh` 和 xiaozhi v0.2 的实机效果，它们有现成可得路径；本次调研的汉化 Flipper 没有现成包，不构成可搬选项。
2. 若作者后续放出固件：先按硬边界只做只读核验——确认来源仓库、许可、sha256、是否命中 L15Dev/Bitwire 类后门警告，再谈是否值得上真机；不要在「求共享」阶段拿不明网盘包。
3. 真要自研汉化，只在独立测试机上做，不碰 ADV 正式包 1.1.2v 和现有台账；且需评估长期调 bug 成本（作者已明确这块耗时）。
4. 本文件仅记录，不改 `Cardputer-ADV-刷机台账.md` 等任何现有台账。