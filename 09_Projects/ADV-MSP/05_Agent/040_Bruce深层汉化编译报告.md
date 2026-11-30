---
permalink: vault/09-projects/adv-msp/05-agent/040-bruce-深层汉化编译报告
title: 040_Bruce深层汉化编译报告
type: note
---

# 040 Bruce 深层汉化编译报告（U219 / Cardputer ADV）

> 任务：从零做 Bruce 固件深层汉化；按 036 全局双语规范建词条表、改源码、串行编译、静态验证。
> 阶段：做到「需要真机验证」前停止。不刷机、不连接、不操作硬件。

## 一、机制调研结论（阶段1）

**核心结论：本 Bruce 版本没有任何 UI 多语言/i18n 机制，与技能中记载的「JSON 字典 + bruceTranslate()」及 Flipper 的 zh_dict canvas hook 都不同。**

逐项取证：

| 检查项 | 结果 |
|---|---|
| `bruceTranslate()` / `translate()` 定义与调用 | 全源码 0 处 |
| language/ 语言包、*.lang、字典 JSON | 0 处（仅 `Keyboard Language` = 键盘布局，非 UI 语言）|
| config.ini 语言项 | 无；配置走 `bruceConfig`（NVS/preferences），无语言字段 |
| UI 字符串形态 | 全部硬编码在源码字面量中（`{"label", callback}`、`loopOptions(title)`、`displayRedStripe()` 等）|
| 字体 | TFT_eSPI 内置点阵字体；`SMOOTH_FONT` 只是 `#define 1`，并非真正平滑字体；无 CJK 字库 |
| Bruce-ZH 资源包内容 | `sdcard.zip` 是 Flipper 格式 SD 包（apps/dolphin/badusb…），`language/`、`dictionaries/`、`fonts/` 空；manifest 实为 Dolphin 线（zh_dict.c/u8g2 wqy12），**不可复用于 Bruce** |

**决策：改源码显示字符串层**（唯一可行层）。语言文件层不存在。

**字体是硬约束**：TFT_eSPI `drawString()` 在 `font==1` 时会改用 `setFreeFont()` 载入的 GFXfont（`TFT_eSPI.cpp:5566`），理论上单点接入即可让中文显示；但 Bruce 的 `loopOptions()` 用固定行高（`FG*LH`、`FM*LH`）排版，中文需 ≥12–16px 而拉丁内置字体为 8px 基准，直接换大字体必然行重叠/截断。**字体接入 = 排版系统改造 + 真机迭代，非本回合可安全完成。**

## 二、词条表（阶段2）

路径：`/opt/data/workspace/09_Projects/ADV-MSP/05_Agent/039_Bruce中英双语词条表.json`

- 条目数：**227**，字段：英文原文 / 中文译名 / 显示形式 / 词条类型 / 来源 / 适用页面。
- 译名口径：严格遵循 036「English（中文）」英文在前 + 全角括号；现成译名优先（034：二维码、垃圾信息、存储、电子宠物等）；专名/协议/芯片保留英文加中文（BLE（低功耗蓝牙）、RFID（射频识别）、NRF24（2.4G无线模块）、SDR（软件定义无线电）等）；不自造译名。
- 数据来源：Bruce 17 个菜单文件的**真实可见字符串清单**（共 215 个菜单标签）+ 主菜单 getName() 顶层名 + 启动界面字符串。

## 三、汉化实施（阶段3）

### 3.1 已落地
- **二级/内部菜单标签**：17 个 `src/core/menu_items/*.cpp` 共 **283 处**字符串替换为双语显示形式（Config 89、WiFi 49、RFID 19、RF 19、Others 17…）。
- **启动界面**：`PREDATORY FIRMWARE（掠食性固件）`、`Booting（启动中）`。
- **顶层主菜单**：`main_menu.cpp` 新增 `zhDispName()`，**仅对显示标签**做 17 项双语映射。
  - **逻辑标识保护**：`getName()`（MenuItemInterface 构造名）是 `disabledMenus`（隐藏应用）与串口命令 `appname.equalsIgnoreCase()` 的键，**一律不改**；`hideAppsMenu()` 中 `label` 作为 addDisabledMenu/removeDisabledMenu 的键也保持不变。静态校验已确认 4 个代表 getName() 原样保留。

### 3.2 CJK 字体资产（已生成，未接入）
- `include/ZhBilingual16.h`：Adafruit/TFT_eSPI GFXfont（1bpp），NotoSansSC-Regular @16px，覆盖词条表全部 292 个非 ASCII 字符 + ASCII。
- 规模：glyph 65258、bitmap 9681 B、源码 1.26 MB。
- **状态 = STAGING ASSET**：未 include、未 link、未 `setFreeFont()`。接入前不会改变固件显示。

## 四、编译（阶段4）

- 板型：`m5stack-cardputer`（U219 / Cardputer ADV），**单环境串行**（避免 4 板并行 LTO 打爆内存）。
- 环境：PlatformIO 6.2.0；`PATH=/opt/data/home/.platformio/penv/bin:/usr/bin:/bin`；unset PYTHONHOME/PYTHONPATH/VIRTUAL_ENV；代理 127.0.0.1:7890。
- 结果：**BUILD_RC=0**，`[SUCCESS] Took 194.60 seconds`，`1 succeeded`；merge 输出 4,571,984 B。
- 判据说明：本次单环境 `pio run -e` 未打印 skill 提到的 `Project build complete` 字样（该串出现在多环境 run）；以 `[SUCCESS]` + RC=0 + 有效合并产物为成功判据。
- 已有固件/备份**未覆盖**：编译前备份根目录 `Bruce-m5stack-cardputer*.bin`，编译后已还原（SHA 回到 `115fd8fd…`）。

产物：`/opt/data/workspace/03_Research/设备/Bruce-U219-CardputerADV-ZH-v1.0.0.bin`

## 五、静态验证（阶段5）

| 项 | 结果 |
|---|---|
| 文件存在 / 大小 | 是 / 4,571,984 B |
| SHA256 | `ad2e190d00750dfb618913bb6f71c2fd317caa876c396d20bc7d9e99ca206fca` |
| ESP32 镜像 magic (0x0) | `e9` ✅ |
| 分区表 magic (0x8000) | `aa50` ✅ |
| app 头 (0x10000) | `e9` ✅ |
| 双语串进固件（8 个代表样本） | 8/8 ✅（含顶层 BLE 名，第二次编译后） |
| 逻辑标识未改 | 4 个代表 getName() 原样 ✅ |
| CJK 字体资产 | 存在，未接入（如上述）|

复现：脚本 `/opt/data/cache/scratch/bruce_zh_apply.py`（词条替换）、`bruce_zh_fontgen.py`（字库）、`bruce_zh_build.sh`（编译）、`bruce_zh_verify.py`（静态验证）；改动前源码备份在 `/opt/data/cache/scratch/bruce_zh_backup/`。

## 六、覆盖率与未完成项

**已覆盖**：主菜单（顶层显示名）、全部 17 个二级菜单及其子菜单标签、配置/电源/引脚、状态开关（ON/OFF/Yes/No）、启动界面、常见硬件模块与协议术语。

**未完成项（明确列出，不虚报）**：
1. **CJK 字体未接入固件** —— 当前固件内中文串在真机上会显示为方框/乱码；这是最大阻塞项。接入需改造固定行高排版 + 真机迭代。
2. 应用内部深层字符串未汉化：约 256 个 .cpp 中大量警告框、对话框、进度条、文件内容（如 `src/modules/**`）仍为英文。本回合只覆盖菜单层。
3. 网格视图图标标题（`MenuItemInterface.h` 的 `getName().substring()`）仍为英文短名（避免切断中文多字节）。
4. 图标/主题资源内的文字、SD 卡 HTML 门户模板未处理。
5. 长文本 Marquee 滚动、双语串长导致的换行/截断未做真机验证。
6. 「Dev Mode」「About」等少数派生页面的深层文案未逐一翻译。

## 七、真机验证重点（下一步，本任务不做）

- 刷入后确认中文字形是否正常（当前版本预期**不能**正常显示，须先完成字体接入）。
- 双语串在 240×135 屏上的截断/覆盖/滚动，尤其 WiFi/RF/Files 等长标签。
- 隐藏应用、串口命令按英文名命中（验证逻辑标识未被双语破坏）。
- 字体接入后重新验证行高、选中高亮下划线宽度（`strlen()*size*LW` 对中文会偏窄）。

## 八、五级字段（如实标注）

| 级别 | 值 | 说明 |
|---|---|---|
| build | **true** | BUILD_RC=0，合并产物有效 |
| static | **true** | magic/分区/双语串/逻辑标识校验通过 |
| layout | **false（待真机）** | 字库未接入、固定行高未针对中文调整，无设备验证 |
| flash | **false** | 纪律：不刷机 |
| functional | **false** | 编译≠可用，未做功能验证 |
