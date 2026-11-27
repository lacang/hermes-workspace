---
permalink: vault/09-projects/adv-msp/01-调研/b-多系统启动方案
title: B_多系统启动方案
type: note
---

# B_多系统启动方案真实边界（R0 只读调查）

日期 2026-11-28。证据标记：【官方文档】= 项目 Wiki/README/官方页写的；【源码】= 仓库代码里直接读到的；【计算】= 我按字节算的；【推测】= 无直接证据的推断。

## 结论（先行）

**8MB 的 Cardputer ADV 上，「十几个固件同时驻留」做不到，一次最多驻留 2 个左右。** 能成立的只有三种形态，都绕不开「Flash 只够装 1–2 个固件」这个物理天花板：

1. **双 OTA 槽驻留**（已有现成方案）：一次驻留 2 个，菜单切换秒级、不重烧。代价是只能 2 个，且两个固件得小到塞得下（Flipper 2.86MB + Bruce 3.91MB 已吃掉 6.77MB，只剩 1.2MB 给数据分区）。
2. **M5Launcher 动态多槽 + SD 卡当库**：十几个固件以 .bin 形式存 SD 卡，装几个驻留几个（8MB 减掉启动器约 1.4MB，剩 6.6MB，塞得下 1 大 + 1 小或 2–4 个小固件）。切换=重启进已装 app，换新=从 SD 重装（几十秒）。代价：依赖 SD 卡；ADV 无 PSRAM，大固件+SD 内存吃紧；动态重分区有擦写损耗。
3. **单槽 + SD 重烧**：设备只驻留 1 个，SD 存全部 bin，切换=重烧。代价：每次切都要重烧，体验最差，但最省 Flash、最稳。

三者不是互斥的，实际落地通常是「M5Launcher 当外壳 + 里面驻留 2 个高频固件 + 其余存 SD 随用随装」。

---

## 一、M5Launcher：动态多槽，不是单槽

仓库 `bmorcelli/Launcher`，MIT，2422 stars，2026-11-27 仍在提交【官方文档】。

**核心机制（纠正常见误解）：不是「SD 存 bin + OTA 到单一 app 槽」，而是「常驻启动器 + 动态创建多个 OTA 槽」。**

- 启动器自己装在受保护的 app 分区，开机先进启动器；不按键则直接拉起「上次选中的已装 app」【官方文档·Wiki "Explaining the project"】。
- 已装 app 存在**多个** OTA app 分区里，由 `app_registry.cpp` 跟踪，NVS 存名字与「哪个 app 该启动」；装了不止一个时，启动画面把它们画成卡片，点卡片/按数字键直接启动那个 app【官方文档】。
- 装固件时 `partition_install_layout.cpp` 按固件大小**动态生成分区表**：能用旧槽就用，否则「创建新 app 分区 / 调整空余空间 / 提示重分区」【源码】。`partitioner.cpp` 里是完整的分区管理器（PMan），`nextOtaAppLabel()` 会生成 app0/app1/… 的递增标签【源码】。
- 所以**槽的数量不固定，被 Flash 大小卡死**：8MB 上装多少取决于每个固件多大。

**设备支持**：几十种板。Cardputer ADV 明确支持——`boards/m5stack-cardputer/` 单一环境同时管原版和 ADV，`interface.cpp` 里用 TCA8418（I2C 0x34）跑 ADV 键盘，`lib_deps` 含 `Adafruit TCA8418`，另有专门文档 `boards/m5stack-cardputer/CardputerADV.md`【源码】。注意：该环境用 `support_files/custom_8Mb.csv` 作启动器自己的分区表，app 槽只有 1.3MB，其余空间留给后续动态建槽【源码】。

**固件打包**：接受三种格式——普通 app `.bin`（0xE9 魔数开头，写进 OTA 槽）、merged `.bin`（bootloader+分区表+app+data 合一）、multi-part 包（bootloader.bin / partitions.bin / firmware.bin / data.bin 分开下载再合成）【官方文档·Wiki "Firmware formats"】。

**切换要不要重烧**：已装 app 之间切换=重启进另一个槽，**不重烧**；但换一个没装的固件=从 SD/OTA/WebUI/M5Burner 目录下载 .bin 后写进 Flash，这一步是「装」，要擦写 Flash【官方文档】。

---

## 二、双启动现成方案 04HM4N/flipper-bruce-dualboot-cardputerADV

MIT（overlay 本体），5 stars，2026-09-10 最后提交【官方文档】。仓库是「覆盖层」，不含上游源码，构建脚本自动拉 ElicoftZ 的 Flipper port 和 Bruce【源码】。

**完整分区表（两份 CSV，8MB 与 16MB 都有）**【源码】：

| 分区 | 8MB 布局 | 16MB 布局 |
|---|---|---|
| ota_0（Flipper） | 0x20000，3.0MB | 0x20000，7MB |
| ota_1（Bruce） | 0x320000，3.94MB | 0x720000，7MB |
| spiffs（Bruce LittleFS） | 0x710000，768KB | 0xe20000，1.5MB |
| storage（FAT，Flipper 的 /ext） | 0x7d0000，192KB | 0xfa0000，384KB |

**切换机制：不是自定义 bootloader，是标准 ESP32-S3 二级 bootloader + otadata + 应用内菜单项。** Flipper→Bruce 调 `esp_ota_set_boot_partition()`；Bruce→Flipper **擦掉 otadata**（0xFF 时 bootloader 必然起 ota_0）。入口：Flipper 锁屏菜单「Switch to Bruce」/ Bruce 的 Config 菜单「Switch to Flipper Port」【源码·README + CSV 注释】。

**是否要求 16MB：不要求。** README 明确写官方 Cardputer 和 Cardputer ADV 都是 8MB（ESP32-S3FN8），16MB 表只给真 16MB 的板，两套都给了【官方文档】。

**8MB 真能跑：能。** prebuilt 目录提供 `cardputer_dualboot_8mb_merged.bin` = 7,383,032 字节（7.04MB）< 8MB，README 标注「在真机验证过」；`flipper_ota_0.bin` = 2,994,528（2.86MB）、`bruce_ota_1.bin` = 4,104,032（3.91MB）【源码·文件树尺寸】。

**硬约束**：必须 DIO 刷（QIO 会让二级 bootloader 挂死，~1.2s 反复 WDT 复位黑屏）【官方文档·README】。

**许可**：overlay 本体 MIT；prebuilt 里的固件含上游代码，README 自己写「受上游许可约束，再分发前先查上游」。Bruce 是 AGPL-3.0；ElicoftZ 的 Flipper port **无许可声明**【官方文档】。

---

## 三、8MB 双 OTA 槽的理论上限（算出来的）

前提假设：bootloader 占 0x0–0x8000（32KB，prebuilt bootloader 实为 20,704 字节，放得下）；分区表 0x8000–0x9000（4KB）；nvs 16KB、otadata 8KB、phy_init 4KB；app 分区按 0x10000（64KB）对齐到 0x20000 起点（两个现成方案都这么对齐）【计算，对齐来自【源码】】。

- 系统区合计 0x20000 = 128KB。
- 可用 app 空间 = 8MB − 128KB = 0x7E0000 = 7.875MB。
- 平分两个 64KB 对齐的槽：每槽 0x3F0000 = **3.9375MB**，两槽 7.875MB，正好占满，零余量。
- 若把 ota_0 起点提前到 0x10000（省掉 64KB 对齐余量），可用 7.9375MB，但每槽对齐后仍是 0x3F0000，多出 64KB 只能闲置。

**结论：8MB 上两个 app 槽的绝对上限各 3.94MB（0x3F0000），合计 7.875MB，且这是「完全不要数据分区」的天花板。** 一旦给 Bruce 加 LittleFS、给 Flipper 加 FAT，就必须把 app 槽砍小——这正是 dualboot 方案实测的 3.0MB + 3.94MB + 0.96MB 数据【计算 + 源码交叉验证】。

镜像尺寸对照：Bruce 4,104,032 字节塞进 0x3F0000（4,128,768）只剩 24,736 字节、0.6% 余量——Bruce 再长大一点就放不下了【计算】。

---

## 四、Sor3nt 归档意味着什么

`Sor3nt/Flipper-Zero-ESP32-Port`（618 stars）已于 2026-11-23 归档只读【官方文档】。

- **许可问题最要命：仓库根目录没有 LICENSE 文件，README 里也没有任何许可声明**（我全文搜过 license/GPL/MIT，零命中；只有各子应用自带 LICENSE）【源码】。GitHub 默认「无许可 = 保留所有权利」，技术上**不允许再分发/修改**。
- 它自称是 Flipper Zero 固件的 port，但本身没把上游的 GPL 声明带进来，许可状态是灰色地带，不是干净的 GPL。
- **接续者（都不是 GitHub fork，是平行仓库）**：`ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer`（78 stars，活跃到 2026-11-21，出 ADV merged bin，就是 dualboot 里 ota_0 用的那个）和 `pinchepasta/mostly-a-Flipper`（32 stars，支持 QFlipper + BLESP v3）。**两者根目录同样没有 LICENSE 文件**【源码】。另有 `0xhalloween/Flipper-Zero-ESP32-ADV`（28 stars，ADV 专用）【源码】。
- 维护含义：主线已死，功能演进分散到多个无许可的平行仓库；你基于它做衍生再分发，法律上有风险。Bruce 那条线是干净的 AGPL-3.0，可放心再分发（衍生需开源）。

---

## 五、三种可行形态与真实代价

**形态 A：双 OTA 槽驻留（复制 dualboot 方案）**
- 一次驻留 2 个（Flipper + Bruce），菜单秒级切换、不重烧、断网断 SD 也能切。
- 代价：只能 2 个；两个都得塞进 3.94MB/槽，Bruce 只剩 0.6% 余量，升级即爆；换别的固件要重分区重烧；需要给 Bruce 打补丁（加切换菜单 + LittleFS 自愈）、锁 DIO 刷法。

**形态 B：M5Launcher 动态多槽 + SD 当 .bin 仓库**
- 十几个固件都存 SD 卡，装几个驻留几个；已装之间重启秒切，换没装的从 SD 重装几十秒。
- 代价：依赖 SD 卡（ADV 的 CC1101 与 SD 共用 SPI3，且无 PSRAM 下大固件+SD 内存吃紧，Bruce WebUI 起不来）；动态重分区每次装新固件都擦写 Flash、有变砖窗口；「十几个」只是登记管理，不是同时驻留。

**形态 C：单槽 + SD 重烧**
- 设备只驻留 1 个固件，SD 存全部 bin，用 M5Launcher 或 esptool 换。
- 代价：每次切换都要重烧（数十秒到分钟级，需 USB 或 SD），体验最差；好处是最省 Flash、最稳、任何固件都能上（不要求它能跟别的共存）。

**推荐落点**：B 当外壳（M5Launcher 已原生支持 ADV），A 的两个高频固件驻留槽内，其余十几个按 C 存 SD 随用随装——这已经是 M5Launcher 设计出来的用法，不需要自研。
