---
permalink: vault/09-projects/adv-msp/05-agent/factbase-硬件篇
title: FACTBASE 硬件篇 — U219/ADV 无线电硬件事实底稿
type: note
---

# FACTBASE 硬件篇（P0 事实核验底稿）

- 生成日期：2026-11-30（CST）
- 性质：**只读交叉核验底稿**。未改硬件、未刷机、未连接设备、未改固件、未提交 Git。唯一写入是本文件（落在 `05_Agent/` 文档区）。
- 核验对象：M5Stack Cardputer ADV + U219（Cap CC1101 & NFC）+ 外接 Unit IR（U002）。
- 核验方法：**不照抄既有结论**——每条引脚/型号都回到项目原始证据（原理图 PDF、板级头 `#define`、当前工作树 diff、固件 manifest、验收报告）交叉比对；找不到即标"未定位/尚未确认"。

## 证据级别定义（全文通用）

| 标签 | 含义 |
|---|---|
| 【官方资料】 | M5Stack 官方文档/原理图（本项目内有转录文档或 PDF 本地副本） |
| 【源码】 | 本次实读的具体源码文件与行号（板级头、驱动、审计引用） |
| 【实测】 | 项目内真实执行过的命令/烧录/识别日志（本次核验未新增实测） |
| 【日志】 | 历史报告/注释中记录的事实，非本次复跑 |
| 【推断】 | 基于源码/文档的推理，未直证 |
| 【尚未验证】 | 需真机/仪表确认，不得写成已通过 |

五级验收字段沿用项目口径：`build_verified / static_verified / flash_layout_verified / flash_verified / functional_verified`。当前所有候选固件 **`functional_verified = false`**。

---

## 一、U219 PinMap 核验表

### 1.1 官方 PinMap 是否找到

**找到。** 两类项目内证据：

1. 转录文档 `/opt/data/workspace/09_Projects/ADV-MSP/01_调研/D_U219引脚仲裁.md`（第 9-31、53-59、67-72 行），来源写明 M5Stack 官方文档 `docs.m5stack.com/en/cap/Cap_CC1101`（SKU U219）与原理图 PDF `SCH_Cap_CC1101_SCH_V0.3_20260528.pdf`。
2. 本地原理图 PDF 副本 `/opt/data/cache/scratch/advmsp/u219.pdf`（3 页，元数据 Creator=Altium Designer、CreationDate=2026-06-02）。第 1 页文本层可提取，含 `Cardputer-Adv PIN MAP` 连接器与 `G3/G4/G6/G40/G39/G14/G5 G15/G13`、`NFC_IRQ/CC1101_CS/NFC_CS/CC1101_G0/CC1101_RF_SW0/SPI_SCLK/SPI_MOSI/SPI_MISO` 网络标号，与转录表一致。**第 2-3 页无文本层（需 OCR），未逐项核对**——见未确认清单 U-01。

> 结论：无需联网核实；但 PDF 第 2-3 页内容属"未定位"。

### 1.2 官方映射逐项核验

| 信号 | 官方 GPIO（D_U219 转录 + u219.pdf 页1） | 交叉证据 | 判定 |
|---|---|---|---|
| CC1101_CS | **G5** | 板级头 `board_m5stack_cardputer_adv.h:133 BOARD_PIN_CC1101_CSN 5`；Bruce `m5stack-cardputer.ini:94 -DCAP_CC1101_SS_PIN=5` | 一致 |
| CC1101_G0（GDO0） | **G15** | 板级头 `:134 BOARD_PIN_CC1101_GDO0 15`；Bruce `interface.cpp:9 #define CAP_CC1101_GDO0_PIN 15` | 一致 |
| CC1101_RF_SW0 | **G13** | 板级头 `:137 BOARD_PIN_CC1101_SW0 13`；Bruce `m5stack-cardputer.ini:95 -DCAP_CC1101_SW0_PIN=13` | 一致 |
| SPI_SCLK | **G40** | 板级头 `:130 BOARD_PIN_CC1101_SCK 40` | 一致 |
| SPI_MOSI | **G14** | 板级头 `:132 BOARD_PIN_CC1101_MOSI 14` | 一致 |
| SPI_MISO | **G39** | 板级头 `:131 BOARD_PIN_CC1101_MISO 39` | 一致 |
| NFC_CS | **G6** | Bruce `m5stack-cardputer.ini:96 -DCAP_NFC_SS_PIN=6`；`furi_hal_resources.c:64` 默认 `.pin = 6`（板级头未定义 `BOARD_PIN_NFC_CS`，走 `#else`） | 一致 |
| NFC_IRQ | **G4** | 板级头 `:201 BOARD_PIN_NFC_IRQ 4`（本次工作树 diff 由 `UINT16_MAX` 改来）；`furi_hal_resources.c:69-71`；Bruce `m5stack-cardputer.ini:97 -DCAP_NFC_IRQ_PIN=4` | 一致 |
| RF_SW1 | **= G15**（板内经 R4=330Ω 与 CC1101_G0 共网络，不占对外脚） | `D_U219引脚仲裁.md:53-59`，引原理图第 1 页 U3/U4/U5 与 R4；板级头 `:136 BOARD_PIN_CC1101_SW1 15` | 一致（真机频段切换未验证，见 U-02） |

### 1.3 两处文档陈旧（非引脚冲突，必须声明）

- `/opt/data/cache/scratch/dolphin_real/Cardputer-ADV_Pinout.txt`（生成时间早于修复）第 26-33 行仍写 CC1101 `CSN GPIO13 / GDO0 GPIO5 / SW n/a`——这是 **修复前**的旧 Flipper 移植错误值，与当前板级头不符。**以板级头 diff 为准**，不要引用该文件判断现行引脚。
- 板级头 `:140` 的注释仍残留 "CC1101 CS=13, SD CS=12"，同属修复前旧注释；实际 `CSN=5`（`:133`）。注释不影响编译。
- `D_U219引脚仲裁.md:39` 记载：原 Flipper 移植三仓把 CS(5) 当 GDO0、SW0(13) 当 CS，三脚整体错位；本次核验的工作树已修正（`git diff` 实读）。

---

## 二、CC1101 引脚与 SPI 配置

### 2.1 待核验基线 vs 原始证据

| 基线项 | 基线值 | 原始证据（文件:行） | 结论 |
|---|---|---|---|
| CS | GPIO5 | `board_m5stack_cardputer_adv.h:133`；Bruce `m5stack-cardputer.ini:94`；`D_U219引脚仲裁.md:19,37-38` | **一致** |
| GDO0 | GPIO15 | 板级头 `:134`；Bruce `interface.cpp:9`；`D_U219引脚仲裁.md:21,38` | **一致** |
| RF_SW0 | GPIO13 | 板级头 `:137`；Bruce `m5stack-cardputer.ini:95`；`D_U219引脚仲裁.md:20,38` | **一致** |
| SPI SCK | GPIO40 | 板级头 `:130`；`D_U219引脚仲裁.md:22` | **一致** |
| SPI MOSI | GPIO14 | 板级头 `:132`；`D_U219引脚仲裁.md:23` | **一致** |
| SPI MISO | GPIO39 | 板级头 `:131`；`D_U219引脚仲裁.md:24` | **一致** |

### 2.2 补充事实

- **SPI 主机**：板级头 `:143-144` `BOARD_CC1101_SPI_SHARED 0` / `BOARD_SUBGHZ_SPI_HOST SPI3_HOST`——CC1101 走 **SPI3**，与 SD 卡共用总线、靠片选区分（`:138-141` 注释）；SD CS=GPIO12（`Cardputer-ADV_Pinout.txt:15`）。
- **GDO2**：板级头 `:135 BOARD_PIN_CC1101_GDO2 UINT16_MAX`（未使用）。
- **SW1=G15**：见 1.2 表。`D_U219引脚仲裁.md:45-57` 给出官方频段真值表：RF_SW0=0/RF_SW1=1→315MHz；1/0→433MHz；1/1→868/915MHz。文档明确标该切换为 **L3 真机项，未经真机频谱验证**。
- **工作树 diff 铁证**（`git diff -- components/furi_hal/boards/board_m5stack_cardputer_adv.h` 实读）：`CSN 13→5`、`GDO0 5→15`、`SW1 UINT16_MAX→15`、`SW0 UINT16_MAX→13`，并在注释注明"按官方原理图 SCH_Cap_CC1101_V0.3 定案修正（原 Flipper 移植三脚错位）"。这条 diff 是"基线一致"的决定性证据，不是照抄 manifest 的声明。
- **仍属未验证**：`030_真机烧录验收报告.md:80` 明确 `CC1101 / SubGHz 433：未真机收发`；manifest `verification.capabilities.subghz-433.level = "L0"`。

---

## 三、NFC 芯片型号核验

### 3.1 结论

**确认：ST25R3916**（文档 + 源码 + 固件命名三方一致）。**限定**：无实物 IC 身份寄存器读回；源码注释提示身份寄存器可区分 ST25R3916 / ST25R3916B（同系列），项目未记录实读值——见未确认项 U-03。

### 3.2 证据清单

| 类别 | 证据 | 级别 |
|---|---|---|
| 官方/转录 | `D_U219引脚仲裁.md:26` 明确"NFC（ST25R3916）同一组 SPI" | 【官方资料】 |
| 权威设备清单 | `03_Research/设备/我的设备清单.md:41` "ST25R3916：NFC 读写 + 卡模拟"；`:42` Bruce 内引脚 cs=5/io0=15 | 【日志】 |
| manifest | `dolphin-u219-zh.manifest.json:3,5,88` 名称/vendor/pins_note 均写 ST25R3916；`:88` "ST25R3916 NFC CS=G6/IRQ=G4" | 【源码】 |
| 固件命名 | `03_固件/Dolphin-U219-cardputer_adv-ST25R3916-ZH.bin` 等实体文件存在 | 【实测】 |
| Dolphin 源码 | `components/furi_hal/furi_hal_nfc_*.c` 全篇调用 `st25r3916_write_reg()` / `ST25R3916_REG_*`；`furi_hal_nfc_irq.c:3 #include <lib/drivers/st25r3916.h>`；`furi_hal_resources.h:75-76` 注释 `gpio_nfc_cs /* ST25R3916 NFC CS */`、`gpio_nfc_irq_rfid_pull /* ST25R3916 NFC IRQ */` | 【源码】 |
| 移植归档 | `03_固件/dolphin_nfc_port_source/st25r3916/` 含 `st25r3916.c/.h`、`st25r3916_reg.c/.h` | 【源码】 |
| Bruce 源码 | `src/modules/rfid/ST25R3916.cpp`、`tag_o_matic.cpp:71-72` `ST25R3916_SPI_MODULE / ST25R3916_I2C_MODULE`；`ST25R3916.cpp:253` 注释"身份寄存器报告 ST25R3916 或 ST25R3916B" | 【源码】 |
| 改造方案 | `018_小海豚NFC改造方案.md:11-16` 说明原 PN532-over-I2C 权宜版点不亮 U219，已切到官方 Flipper ST25R3916-over-SPI 实现；`:53` 底层适配 CS=GPIO6/5MHz、IRQ=GPIO4 | 【日志】+【源码】 |

### 3.3 三个概念必须区分（防串写）

| 概念 | 本项目对应 | 证据 |
|---|---|---|
| **芯片型号** | ST25R3916（NFC 前端 IC） | 3.2 全表 |
| **NFC 协议标准** | ISO 14443A / ISO 14443B / ISO 15693 / FeliCa | 源码文件名 `furi_hal_nfc_iso14443a.c`、`_iso14443b.c`、`_iso15693.c`、`_felica.c` |
| **卡片/标签类型** | NTAG215、MIFARE Classic 1K、CUID 卡 | `我的设备清单.md:44,60`；`018…md:71` 提及 MIFARE Classic / MFKey32 走 ST25R3916 直接路径 |

> 不要把 "ISO 14443" 或 "MIFARE" 写成芯片型号；也不要把 ST25R3916 写成"协议"。

---

## 四、红外引脚

| 对象 | TX | RX | 证据 | 状态 |
|---|---|---|---|---|
| **外接 U002（Unit IR，Grove）** | **G2**（QWIIC_SDA） | **G1**（QWIIC_SCL） | `ADV_U002红外模块与键盘冲突审计.md:40-45,149-150`（`furi_hal_infrared.c:39-40 IR_GROVE_TX_GPIO=BOARD_PIN_QWIIC_SDA`, `:40 IR_GROVE_RX_GPIO=BOARD_PIN_QWIIC_SCL`）；板级头 `:207-208`；Bruce `m5stack-cardputer.ini:82-83` "M5 IR Mod" TX=2/RX=1；`ADV_最终烧录前安全检查报告.md:146,151` 接线铁律 | 源码确认未实机验证 |
| **板载/internal 红外 LED** | **G44** | **G1**（与 Grove SCL 共用） | 板级头 `:182-183`；`ADV_U002审计.md:42-43`（`furi_hal_infrared.c:28` 注释 "internal LED is on G44"）；`我的设备清单.md:14` "红外发射 G44" | 源码确认；共用 G1 为设计取舍 |

### 4.1 基线核对

- 基线 `TX=GPIO2 / RX=GPIO1` 与**外接 U002 模块**配置逐位一致；必须注明 **板载发射 LED 是 G44**，二者是不同的物理发射端，不可混用。
- U002 接线（官方 HY2.0-4P）：黄=IR_TX→G2、白=IR_RX→G1、红=5V、黑=GND（`我的设备清单.md:49-51`；`ADV_U002审计.md:139-146`）。
- **与键盘无冲突**：键盘 TCA8418 占 `SDA=G8 / SCL=G9 / INT=G11 / I2C 地址 0x34 / I2C_NUM_0`（板级头 `:66-72`；`ADV_U002审计.md:36-39,75-79`）；红外 HAL 只操作 RMT + GPIO，对 `furi_hal_infrared.c` 全文检索 `i2c` **零命中**（`ADV_U002审计.md:73`）。git 全历史未发现把红外配到 G8/G9 的代码（`:70`）。
- G1 同时是 Grove/Qwiic SCL 与内部红外 RX，板级头 `:87-94` 与 `Cardputer-ADV_Pinout.txt:87-94` 标为"FLAGGED CONFLICT"，但 `ADV_U002审计.md:154` 定性为设计取舍、非键盘冲突。
- 真机状态：`030_真机烧录验收报告.md:81` "红外发射：未接设备实测"；manifest `ir-tx.level = "L0"`。

---

## 五、主控与外设（只写有证据的部分）

| 项目 | 事实 | 证据 / 级别 | 状态 |
|---|---|---|---|
| 主控 | ESP32-S3，QFN56 rev0.2 | `030…md:27`；manifest `:12` | 【实测】识别证据 |
| Flash | 8MB，XMC，Manufacturer 20 / Device 4017，eFuse quad；烧录用 dio | `030…md:28-31` | 【实测】 |
| MAC | `b8:1f:3f:70:c4:68` | `030…md:29` | 【实测】 |
| PSRAM | 无 | `我的设备清单.md:14`；manifest `:14 psram:false`；`Cardputer-ADV_Pinout.txt:3`（ESP32-S3FN8, NO PSRAM） | 【日志】+【源码】 |
| 屏幕 | ST7789V2，240×135，SPI2；MOSI G35 / SCLK G36 / CS G37 / DC G34 / RST G33 / BL G38 / MISO 不接 | `Cardputer-ADV_Pinout.txt:5-12`（源 `board_m5stack_cardputer_adv.h`） | 【源码】生成文档；未在原理图中逐项复核 |
| SD 卡 | SPI3：CS G12 / MOSI G14 / MISO G39 / SCLK G40 | `Cardputer-ADV_Pinout.txt:14-18`；`018…md:36` | 【源码】 |
| 键盘 | TCA8418，I2C_NUM_0，SDA G8 / SCL G9 / INT G11，地址 0x34 | 板级头 `:66-72`；`ADV_U002审计.md:36-39,75-79` | 【源码】；真机仅方向键切换高亮通过（`030…md:17`） |
| 音频 | ES8311 codec（I2S+I2C_NUM_0，addr 0x18）：BCLK G41 / LRCK G43 / DOUT G42 / MCLK G0；MIC DATA G46 / CLK G43 | `Cardputer-ADV_Pinout.txt:42-51` | 【源码】生成文档；未实机 |
| IMU | BMI270，I2C_NUM_0，addr 0x68 | `Cardputer-ADV_Pinout.txt:53-54` | 【源码】生成文档；未实机 |
| Grove/Qwiic | I2C_NUM_1，SDA G2 / SCL G1 | 板级头 `:207-208`；`Cardputer-ADV_Pinout.txt:60-62` | 【源码】 |
| RGB LED | WS2812，DATA G21，1 颗 | `Cardputer-ADV_Pinout.txt:71-73` | 【源码】生成文档；未实机 |
| BOOT / 电池 | BOOT=G0（兼 I2S MCLK）；电池 ADC=G10 | `Cardputer-ADV_Pinout.txt:76-77` | 【源码】生成文档 |
| 电源管理 | 板上无 power-enable 脚、无 BQ27220/BQ25896 电量计 I2C（电池走 G10 ADC） | `Cardputer-ADV_Pinout.txt:79-85`；`ADV_U002审计.md:83` 记录 `furi_hal_power` 曾抢占 I2C_NUM_0 致键盘失效、已用 `BQ_I2C_SDA/SCL=UINT16_MAX` 禁用 | 【源码】+【日志】 |
| USB / 串口 | 真机端口 `/dev/cu.usbmodem14201`；Download 模式进入法：电源 OFF → 按住 G0 → 插 Type-C → 松 G0 | `030…md:35`；`ADV_最终烧录前安全检查报告.md:107` | 【实测】端口 +【日志】方法；USB 控制器/VID/PID 未定位（U-06） |

> 严禁把 StopWatch C152 的 USB 参数（VID 303A/PID 1001、原生 USB-Serial-JTAG）套到 Cardputer ADV——那是另一台设备，见 `我的设备清单.md:25`。

---

## 六、功能—硬件对应表与状态

| 功能 | 硬件模块 | 关键引脚/总线 | 状态 | 依据 |
|---|---|---|---|---|
| SubGHz 315/433/868/915 收发 | U219 CC1101 | CS5/GDO0 15(=SW1)/SW0 13；SPI3 40/14/39 | **源码确认未实机验证** | 板级头 diff + D_U219；`030…md:80`；manifest L0 |
| NFC 读写 / 卡模拟 | U219 ST25R3916 | CS6/IRQ4；SPI3 40/14/39；ISO14443A/B、15693、FeliCa | **源码确认未实机验证**（本候选固件） | 018 方案 + 源码；manifest `nfc-read L0`；`030…md:79` |
| NFC（历史旧固件） | U219 ST25R3916 + 旧 Bruce | — | **已验证（历史、不同固件）** | `我的设备清单.md:44`：11-27 TAG-O-MATIC 读 NTAG215 135/135 页成功；MIFARE Classic 1K 仅 UID/ATQA/SAK（无密钥），非硬件故障。**不得据此宣称本候选固件通过** |
| 红外发射/接收 | 外接 U002（Grove） | TX G2 / RX G1；板载 TX G44 | **源码确认未实机验证** | `ADV_U002审计.md`；`030…md:81` |
| 键盘输入 | TCA8418 | I2C0 G8/G9/G11，addr 0x34 | **部分已验证** | `030…md:17` 方向键切换高亮通过；逐键映射未验证（`:142`） |
| 中文显示 | ST7789V2 240×135 | SPI2 | **部分已验证** | `030…md:18,47-50`：菜单/按钮中文无乱码，正文与多数应用仍英文 |
| SD 卡读取 | SD via SPI3 | CS G12 | **尚未确认 / 已知问题** | `030…md:20,61-65`：卡在但无数据库，报 `No databases found on SD card` |
| Wi-Fi / BLE | ESP32-S3 内置 | — | **源码/能力声明，未专项验证** | manifest `capabilities.wifi/ble=true` |
| 音频 / IMU / RGB / 电池 ADC | ES8311 / BMI270 / WS2812 / G10 | 见第五节 | **源码确认未实机验证** | `Cardputer-ADV_Pinout.txt` |
| GPIO 读写 | ESP32-S3 多脚 | — | **尚未确认** | `030…md:82` |

---

## 七、已验证功能 vs 仍存在的问题

### 7.1 已验证（有真机证据）

- 设备识别：ESP32-S3 QFN56 rev0.2 / 8MB XMC / MAC b8:1f:3f:70:c4:68（`030…md:26-31`）。
- 真机烧录：写入 + 独立 verify 均通过，SHA256 与配置一致（`030…md:16,33-38`）。
- 真机启动：亮屏、进菜单、方向键切换高亮（`030…md:17`）。
- 中文部分显示：菜单/按钮层中文无乱码（`030…md:18,47-50`）。
- NFC 硬件本体（**历史旧固件**）：NTAG215 135/135 页读取成功（`我的设备清单.md:44`）。

### 7.2 仍存在的问题（不得写成已通过）

- `functional_verified = false`：SD/NFC/CC1101/红外/GPIO 未逐项真机验收（`030…md:19,75-84`；manifest `:96`）。
- 万能遥控器报 `No databases found on SD card`：源码定位 `infrared_scene_universal_common.c:194` 读 `/ext/infrared/assets/tv.ir` 失败；资源包 sdcard.zip 含 1200 个文件未拷入 SD 卡，**拷入即可消除、无需改固件**（`030…md:61-65`）。
- 部分英文残留：开机画面 `FW: 1.16 - Elicoft`、`Applications`、`Universal Remotes` 等（`030…md:52-59`）——覆盖率问题，非硬件故障。
- 红外 RX 与 Grove SCL 物理共用 G1（设计取舍，需真机确认不互相干扰）。
- CC1101 频段切换（SW0/SW1）为 L3 真机项，未做频谱验证（`D_U219引脚仲裁.md:57`）。
- 候选固件 manifest 版本停在 v1.1.0，与后续 v1.2.0–v2.0.0 候选脱节（`042…md:50,67-69`）。
- 7 个来源未定位的 Bruce v1.17-zh 固件（`042…md:40,71-73`）。
- 原始备份 `adv_full_8mb_20261128.bin` 未做恢复启动验证（`030…md:83`；`042…md:103`）。
- KARMA/Wi-Fi 攻击页随机重启：根因未定位，待 CP2102 抓复位码（`我的设备清单.md:72`）。
- Mac 反向隧道假死，真机验证通道受阻（`042…md:52-54,99`）。

---

## 八、未确认清单（共 18 项）

| 编号 | 未确认项 | 现状 / 证据 |
|---|---|---|
| U-01 | U219 原理图 PDF 第 2-3 页无文本层，未 OCR 逐项核对 | `u219.pdf` 3 页，仅页1有文本层；页1已与转录表一致 |
| U-02 | CC1101 多频段切换（SW0=13/SW1=15）真机频谱未验证 | `D_U219引脚仲裁.md:57` 自标 L3 |
| U-03 | NFC 芯片实物型号读回（ST25R3916 vs ST25R3916B） | 源码注释提示两者皆可能，项目无 IC 身份寄存器实读值；文档层面确认 ST25R3916 |
| U-04 | 本候选固件 NFC/CC1101/红外/GPIO 真机功能 | `030…md:19,75-84` `functional_verified=false` |
| U-05 | Cardputer ADV 的 USB 控制器 / VID / PID / 是否原生 USB-Serial-JTAG | 仅端口 `/dev/cu.usbmodem14201` 有证据；C152 参数不可套用 |
| U-06 | 屏幕 ST7789V2 240×135 仅来自生成 pinout 文件，未在官方原理图中逐项核对 | `Cardputer-ADV_Pinout.txt:5-12` |
| U-07 | 音频 ES8311、IMU BMI270、RGB WS2812、电池 ADC 的实机行为 | 仅源码定义，未实机 |
| U-08 | `Cardputer-ADV_Pinout.txt` 陈旧 CC1101 值（CSN=13/GDO0=5）与新板级头不一致 | 已判定为修复前旧文档；需更新文档避免误用 |
| U-09 | 板级头 `:140` 注释仍写 "CC1101 CS=13" | 陈旧注释，与实际 `CSN=5` 矛盾；仅注释不影响编译 |
| U-10 | 键盘逐键映射真机验证 | `030…md:142` 列为待验项 |
| U-11 | SD 卡数据库文件拷入与读取验证 | `030…md:61-65` |
| U-12 | 部分界面英文残留的覆盖率补完 | `030…md:52-59` |
| U-13 | 原始备份恢复启动验证 | `030…md:83` |
| U-14 | 7 个来源未定位的 Bruce v1.17-zh 固件 | `042…md:40,71-73` |
| U-15 | manifest 版本脱节（v1.1.0 vs 候选 v2.0.0） | `042…md:50,67-69` |
| U-16 | KARMA/Wi-Fi 攻击页随机重启根因 | 待 CP2102 抓复位码；`我的设备清单.md:72` |
| U-17 | 真机验证通道（Mac 反向隧道假死） | `042…md:52-54,99` |
| U-18 | ESP32-S3 具体封装后缀（pinout 文件写 ESP32-S3FN8）是否等于真机 QFN56 rev0.2 | 两处来源表述不同，未从真机读回型号后缀 |

---

## 九、一句话核验结论

- **U219 官方 PinMap**：项目内找到（转录文档 + 本地原理图 PDF 页1）；CC1101/NFC/红外全部引脚与当前板级头 diff、Bruce 源码、固件 manifest、审计报告交叉一致，**待核验基线的 11 项引脚全部"一致"，无冲突、无未定位引脚**。
- **ST25R 真实型号**：确认为 **ST25R3916**（文档/源码/命名三方一致；无实物读回，不排除 ST25R3916B 同系列）。
- **红外**：基线 TX=2/RX=1 对应外接 U002，内部 LED TX=44 需区分；与键盘 G8/G9/G11 无冲突。
- **功能**：除设备识别/烧录/启动/部分中文/历史旧固件 NTAG215 读取外，其余无线电功能均属"源码确认未实机验证"，`functional_verified=false`。
