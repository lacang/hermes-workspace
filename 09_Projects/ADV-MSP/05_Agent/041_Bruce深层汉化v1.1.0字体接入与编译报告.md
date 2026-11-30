---
permalink: vault/09-projects/adv-msp/05-agent/041-bruce-深层汉化-v1.1.0-字体接入与编译报告
title: 041_Bruce深层汉化v1.1.0字体接入与编译报告
type: note
---

# Bruce 深层汉化 v1.1.0 —— 字体接入、排版改造、静态验证与编译报告

日期：2026-11-30
范围：仅软件侧。未刷机、未连接硬件、未改 Mac 配置、未动 v1.0.0 及任何备份。
仓库：`/opt/data/cache/scratch/advmsp/repos/bruce/firmware-main`（无 `.git`，未提交改动按“不覆盖已编辑文件”保留）

---

## 1. 结论摘要

上一轮的 v1.0.0 虽然编译成功，但 `include/ZhBilingual16.h` 只是躺在仓库里、没有任何源码引用，中文在真机上会显示成方框。本轮把字体真正接入构建并链接进最终二进制，改造了核心绘制路径的 UTF-8/行高/下划线逻辑，补了应用内深层字符串，串行编译出 v1.1.0。

- 固件：`/opt/data/workspace/03_Research/设备/Bruce-U219-CardputerADV-ZH-v1.1.0.bin`
- 大小：5,367,808 字节（v1.0.0 为 4,571,984，增长 795,824 字节，主要来自 GFXfont 字形表）
- SHA256：`0e4726c269cc4323ee50ca3a194a796aa4301d39614344c67d0ade64ae4370a6`
- 编译：单环境 `m5stack-cardputer`，`BUILD_RC=0`，`[SUCCESS] Took 195.51 seconds`
- 深层字符串：新增 59 处（57 处批量 + 2 处 `Hidden Networks:`），覆盖 26 个词条
- 字体进固件：已用字节序列比对证实（见第 4 节）

五级状态：

| 级别 | 状态 | 依据 |
|---|---|---|
| build | true | `BUILD_RC=0`，`[SUCCESS]`，merged bin 生成 |
| static | true | 二进制内检出完整 `Zh16Bitmaps` 9681 字节数组及唯一 32 字节签名 |
| layout | true | 字体已实际链接（layout 改动有真实字形数据支撑），但仅软件侧静态正确 |
| flash | false | 未刷机、未连接硬件 |
| functional | false | 未真机验证，字形/行高/下划线需用户调参 |

---

## 2. 字体接入方式（阶段 1）

根本障碍不是字体文件缺失，而是 TFT_eSPI 未启用 FreeFont 路径：板级配置 `boards/m5stack-cardputer/m5stack-cardputer.ini` 带 `-DUSER_SETUP_LOADED=1`，因此 `TFT_eSPI.h` 第 62 行的 `#ifndef USER_SETUP_LOADED` 会跳过 `User_Setup_Select.h`，改 `User_Setup.h` 完全无效。已验证并把开关放到真正生效的位置：

1. `boards/m5stack-cardputer/m5stack-cardputer.ini` 的 `build_flags` 增加
   `-DLOAD_GFXFF=1 ; [ZH] enable GFXfont support (setFreeFont + CJK Zh16Font)`。
   （`User_Setup.h` 里误加的临时 `#define LOAD_GFXFF` 已还原为原样，避免假象。）
2. 新建 `include/ZhFont.h`：集中声明与布局常量，刻意**不**在头文件暴露 `Zh16Font` 类型，避免 ODR/LTO 重复定义。
3. 新建 `src/core/zh_font.cpp`：全工程**唯一**包含 `ZhBilingual16.h` 的翻译单元，通过 `setFreeFont(&Zh16Font)` 建立真实引用，保证链接器不会丢弃字体数组。实现：
   - `zhNextCP()`：UTF-8 码点解码；
   - scoped font switch：保存/恢复 `textfont`/`textsize`，只在需要中文时切到 `Zh16Font`，Latin-only 调用继续走原 GLCD 路径；
   - `zhMeasureWidth()`：按 ASCII=1、CJK=2 半角格测量；
   - `zhDrawStringSmart()` / `zhDrawCentreSmart()` / `zhPrintSmart()`：smart 绘制入口。

TFT_eSPI 侧确认：`drawString()` 在 `gfxFont` 已由 `setFreeFont()` 设置、请求字体号为 1 时使用 GFXfont（`TFT_eSPI.cpp:5566` 附近）；`drawChar()` 走 UTF-8 解码；`_utf8` 默认 true，无需额外打开。

---

## 3. 排版改动点（阶段 2）

全部集中在 `include/ZhFont.h` 的常量与 `src/core/display.cpp` / `src/core/zh_font.cpp`，便于真机后单点微调重新编译：

- `src/core/display.cpp` 引入 `#include "ZhFont.h"`。
- `wrapText()` 后新增 UTF-8 codepoint-safe wrapper：中文无空格且为 3 字节 UTF-8，旧逻辑会切断序列；新逻辑按码点推进、按半角格宽度累计，避免乱码与错误换行。
- `drawSubmenu` 标题：`tft.drawString(title, …)` → `zhDrawStringSmart(...)`。
- `drawSubmenu` 两个选项绘制：`tft.drawCentreString(..., SMOOTH_FONT)` → `zhDrawCentreSmart(...)`。
- 选中项高亮下划线宽度：原 `strlen(label) * selectedTextSize * LW` 会把 1 个汉字算成 3 个半角字符，改为 CJK-aware 实测宽度。
- `printTitle()`（状态栏/边框标题路径）改为 CJK-safe 的逐字打印，避免 CJK 字体下 `tft.print` 光标推进错位。
- 集中常量：`LW=6`、`LH=8`、`FP=1`、`FM=2`、`FG=3` 仍作为基准；CJK 相关度量集中在 `ZhFont.h`，真机只需改一处。

未改动的路径：大量模块的直接 `tft.print` / `drawString` 调用未逐一接入 smart 入口（见剩余项 4）。

---

## 4. 字体进固件的静态验证（阶段 3）

方法：从 `include/ZhBilingual16.h` 的 `Zh16Bitmaps` 数组解析出全部 9,681 字节（`wc`/解析一致），取偏移 2048 处 32 字节作为唯一签名：

```
080ff808080ff808087fff7ffe0c38180e60030000fffa00290084001fe04003
```

在合并后的固件二进制中做字节串查找：

| 二进制 | 大小 | 完整 9,681 字节数组 | 32 字节唯一签名 |
|---|---|---|---|
| v1.0.0（旧） | 4,571,984 | 未检出 | **未检出** |
| v1.1.0（新） | 5,367,808 | 偏移 263,184 (`0x40410`) | 偏移 265,232 (`0x40c10`) |

结论：字体数据确实被链接进 v1.1.0，v1.0.0 没有——彻底排除“头文件放着没用”的假完成。
辅证：ELF 镜像头 magic `0xe9`、分区表 magic `aa50` 均正确；新固件中可检出新增串 `隐藏网络` 的 UTF-8 字节；编译日志中无与 `zh_font` / `ZhFont` / `display.cpp` 相关的 error/warning。

限制：静态存在性证明 ≠ 真机显示正常；字形点阵是否清晰、行高是否重叠仍须真机确认。

---

## 5. 深层字符串汉化覆盖（阶段 4）

以 `039_Bruce中英双语词条表.json`（227 条）为口径，按「English（中文）」格式，只替换**明确是显示用**的字面量：菜单 label（`push_back({...})` / `emplace_back(...)`）、标题（`drawMainBorderWithTitle` / `printTitle` / `loopOptions` title）、对话框消息（`displaySuccess/Error/Warning/RedStripe/Message`）。

- 本轮新增 57 处替换，分布于 29 个 `src/modules/**/*.cpp`，覆盖 25 个不同词条；
- 收尾再补 `src/core/menu_items/WifiMenu.cpp` 的 `Hidden Networks:` → `隐藏网络: ` 共 2 处；
- 合计 59 处、26 个词条。

覆盖的高频词：`Back`、`Main Menu`、`Read tag`、`Scan tags`、`Write NDEF`、`Emulate NDEF`、`Load file`、`BLE Sniffer`、`BLE Suite`、`PN532 BLE`、`GPS Tracker`、`Wardriving`、`Sniffer`、`Spectrum`、`iBeacon`、`MouseJack`、`JTAG Scanner`、`Logic Analyzer`、`Multimeter`、`I2C Bus`、`SPI Bus`、`Baudrate`、`MAC Flooding`、`DHCP Starvation`、`UART Terminal`、`Hidden Networks:` 等。

保留英文/不替换：专名与协议/芯片名（LittleFS、SD Card、SSH、BLE、WiFi、IR、FM、GPS、RFID、SDR、NRF24、LoRa、iButton、WiFite、ProtoPirate 等），以及状态值（ON/OFF、Yes/No）——这些是逻辑标识或数据值，改了会破坏协议。
且未改任何逻辑标识、文件名、API 字段或枚举。
词条表现状：227 条现均已在源码中以中文/双语形式落地（本轮前 219 条为精确「English（中文）」形式、7 条为上一轮既有的中文形式，本轮补齐 `Hidden Networks:` 1 条）。

---

## 6. 编译（阶段 5）

- 脚本：`/opt/data/cache/scratch/bruce_zh_build.sh`
- 环境：仅 `m5stack-cardputer`，串行单环境（避免 4 板并行 LTO 吃爆内存）
- 结果：`m5stack-cardputer SUCCESS 00:03:15.506`，`1 succeeded`，`BUILD_RC=0`
- 产物：仓库根 `Bruce-m5stack-cardputer.bin`（5,367,808 字节）→ 复制到目标路径 v1.1.0
- 日志：`/opt/data/cache/scratch/bruce_zh_build.log`
- v1.0.0 未被覆盖，SHA 仍为 `ad2e190d00750dfb618913bb6f71c2fd317caa876c396d20bc7d9e99ca206fca`

---

## 7. 剩余未完成项（共 5 项，需真机或后续决策）

1. **真机字形观感调参**：Zh16Font 为 16px 点阵，U219/Cardputer 屏上清晰度、笔画粘连需目视确认。
2. **真机行高/下划线调参**：`drawSubmenu` 路径已改，其余核心绘制路径（状态栏、长标题、滚动文本）需逐页核对是否仍有重叠/截断；微调只改 `ZhFont.h` 常量重编。
3. **长中文串滚动与换行**：中文无空格，滚动/换行策略需真机验证。
4. **非核心绘制路径深层字符串**：`src/modules/**` 约 256 个 cpp 中仍有大量直接 `tft.print` / `drawString` 的字面量未逐一 CJK 化（本轮只覆盖明确显示语境的 59 处）。
5. **烧录与功能验证**：本任务边界内未刷机、未连接硬件，`flash` / `functional` 均为 false，须由用户完成。

---

## 8. 真机验证重点（交给用户）

- 子菜单页：标题是否居中、选项行是否重叠/截断、选中高亮下划线宽度是否对齐；
- 状态栏/边框标题：中文是否正常显示而非方框、是否与边框重叠；
- 主菜单 17 个顶层显示名（上一轮 `zhDispName()` 覆盖）的字形与布局；
- 含中文的对话框/进度条/按钮文字（本轮新增 59 处）；
- 长串滚动（如 WiFi 列表、文件列表）是否会切断 UTF-8 或跑出屏幕；
- 若需调参：只改 `include/ZhFont.h` 常量后重编，不改逻辑。