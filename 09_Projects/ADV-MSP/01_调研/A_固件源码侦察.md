---
permalink: vault/09-projects/adv-msp/01-调研/a-固件源码侦察
title: A_固件源码侦察
type: note
---

# A_固件源码侦察（Bruce + Flipper 移植版，R0 只读）

侦察日期 2026-11-28。所有结论来自 clone 到 `/opt/data/cache/scratch/advmsp/repos/` 的源码快照（codeload zip）与 GitHub API 实测，未改任何源码、未碰设备。每条事实后括号内为证据位置。

## 一、Bruce（BruceDevices/firmware）

**许可证**：AGPL-3.0。`LICENSE` 文件首行即 "GNU AFFERO GENERAL PUBLIC LICENSE, Version 3, 19 November 2007"；GitHub API 返回 `license.spdx_id = AGPL-3.0`。

**最新 release**：tag `1.17`，名称 "Bruce Release 1.17"，发布于 2026-11-12T22:26:17Z，非 draft 非 prerelease（API `/releases/latest`）。main 分支 HEAD 为 `2b6ba4d490bf`，commit 信息 "1.17"，时间 2026-11-12T22:25:40Z，与 release 对齐（API `/commits/main`）。

**Cardputer 发布物字节数**：`Bruce-m5stack-cardputer.bin` = **4,564,256 字节**（≈4.35 MiB）。release 共 83 个 asset，**没有**独立的 `cardputer-adv` bin（API `/releases/latest` 的 assets 列表，含 cardputer 的只有这一条）。

**board 目录名**：只有 `boards/m5stack-cardputer`，**不存在** `m5stack-cardputer-adv` 目录（`find boards/ -iname '*adv*'` 仅返回 `elecrow_advance_s3`；`find boards/ -iname '*cardputer*'` 仅返回 `m5stack-cardputer`）。也就是说 ADV 与经典 Cardputer **共用同一个 board 目录和同一个 bin**。

**ADV 如何被支持——运行时探测，不是编译期区分**（`boards/m5stack-cardputer/interface.cpp`）：
- 第 24 行 `bool UseTCA8418 = false; // Set to true to use TCA8418 (Cardputer ADV)`。
- 第 184 行 `UseTCA8418 = tca.begin(TCA8418_I2C_ADDR, &Wire1)`，地址 0x34（第 10 行），SDA=8/SCL=9（第 11-12 行）。探测成功＝ADV；失败则回退经典 `Keyboard` 库（第 186-192 行）。
- 一个 bin 两板通用，靠 I2C 上有没有 TCA8418 自动判定。

**编译方式**：PlatformIO + Arduino 框架（`platformio.ini` 第 119 行 `[env]`，`framework = arduino`；platform = pioarduino `platform-espressif32` 55.03.39，注释写明 Arduino 3.3.9/3.3.10 带 exFAT）。板级 env 在 `boards/*/*.ini`，由 `extra_configs = boards/*.ini / boards/*/*.ini`（第 115-117 行）引入。Cardputer 的 env 名为 **`[env:m5stack-cardputer]`**，`board = esp32s3`、`board_build.arduino.memory_type = qio_qspi`（无 PSRAM）、`board_upload.flash_size = 8MB`、分区 `custom_8Mb.csv`（`boards/m5stack-cardputer/m5stack-cardputer.ini`）。

**8MB 分区表**（`custom_8Mb.csv`）：`nvs 0x6000` + `factory 0x4E0000`（4.875MB，@0x10000）+ `spiffs 0x300000`（3MB，@0x4F0000）+ `coredump 0x10000`。**无 otadata / ota_0 / ota_1**。全 `src/` 搜 `esp_ota`、`Update.begin`、`ota_0`、`ota_1` 零命中——Bruce 无 OTA 自刷写、无分区切换。

**CC1101 引脚（M5 Cap 预设，即 U219 帽）**：sck=40 / miso=39 / mosi=14 / **cs=5** / gdo0=15 / sw0=13。证据：`interface.cpp` 第 9 行 `CAP_CC1101_GDO0_PIN 15`、第 135-145 行 `CC1101_presets = {"M5 Cap", {40,39,14, CAP_CC1101_SS_PIN, 15, NC}}`；`m5stack-cardputer.ini` 的 `-DCAP_CC1101_SS_PIN=5`、`-DCAP_CC1101_SW0_PIN=13`、`-DCAP_NFC_SS_PIN=6`。SD 卡同总线 cs=12（`interface.cpp` 第 128-130 行）。

**SPI 主机划分（Bruce 模型）**：屏独占 HSPI，SD 卡 + CC1101 + NRF24 + LoRa + PN532 全部共用另一条 SPI（Arduino `SPI`/VSPI，FSPI），靠 CS 区分（`src/main.cpp` 第 36-55 行：`SPIClass sdcardSPI(VSPI)`、`AUX_SPI(VSPI)`，屏走 HSPI）。总线分配由 `src/core/bus_HAL.h` 的 `acquireSPIBus()` 按引脚决定（第 165-169 行）。

**汉化面**：**无语言包系统**。界面字符串是英文硬编码在 C++ 源文件里的字符串字面量；全仓搜 `gettext/Locale/Languages` 无翻译框架，唯一 "language" 是 `ConfigMenu.cpp` 第 177 行的 `Keyboard Language`（键盘布局，非界面语言）。上游**没有中文语言包**，中文来自独立 fork（如 `sunshinexk/Bruce-Cardputer-zh`）。规模量级：`src/` 下 481 个源文件含字符串字面量，去重后约 9787 条引号字面量（含日志/格式串，非纯 UI）。

## 二、ElicoftZ Flipper 移植版

**许可证**：**无 LICENSE 文件**。仓库顶层及子目录均无 `LICENSE`/`COPYING`（`ls -la LICENSE* COPYING*` 为空，`find -iname '*license*'` 为空）；GitHub API `license = null`。上游 Flipper 固件为 GPLv3，此 fork 未自带许可声明。

**最新 release**：tag `1.16P1`，名称 "STABLE VERSION - V1.16 PART 1"，发布于 2026-07-09T18:34:34Z。发布物仅一条：**`Flipper-cardputer_adv-merged.bin` = 3,099,536 字节**（≈2.96 MiB）。全部 4 个 release 的该 bin 字节数：1.16P1=3099536、V1.15=2942800、V1.14=2648400、V1.1.4=2649152（API `/releases`）。

**编译方式**：ESP-IDF（CMake 工程，`CMakeLists.txt`、`sdkconfig.defaults.*`、`build.sh` 调 idf.py）。`build.sh` 第 15-25 行 `TARGETS` 定义 `cardputer` 与 `cardputer_adv` 两个 board 目标（均 esp32s3），ADV 的 sdkconfig 是 `sdkconfig.defaults.m5stack_cardputer_adv`。

**分区表 CSV**（两个文件都是仓库根目录）：
- `partitions_multiboot.csv`（给 **16MB 的 LilyGo T-Embed CC1101**，文件头注释写明）：`nvs 0x6000`、`otadata 0x2000`、`phy_init 0x1000`、`ota_0 0x500000`（5MB，@0x20000，放 Flipper）、`ota_1 0x500000`（5MB，@0x520000，放 Bruce）、`spiffs 0x5c0000`（5.75MB，@0xa20000，Bruce 的 LittleFS）、`coredump 0x20000`。切换靠 `esp_ota_set_boot_partition()`。
- `partitions_singleapp_large.csv`（给 **8MB 的 Cardputer ADV**）：`nvs 0x6000`（24KB）、`phy_init 0x1000`、`factory 0x600000`（**6MB**，无 ota）。ADV 的 `sdkconfig.defaults.m5stack_cardputer_adv` 第 9-13 行写明：8MB flash、无 dual-boot、用 singleapp 表，`CONFIG_SPIRAM=n`。

**ADV 板级定义**（`components/furi_hal/boards/board_m5stack_cardputer_adv.h`）：LCD 走 **SPI2_HOST**（第 32 行），SD 卡走 **SPI3_HOST**（第 60 行，CS=12/MOSI=14/MISO=39/SCLK=40），CC1101 走 **SPI3_HOST**（第 141 行，SCK=40/MISO=39/MOSI=14/**CSN=13**/GDO0=5，第 127-134 行）。第 135-140 行注释写明：CC1101 与 SD 共 SPI3、靠 CS-mux 区分（CC1101 CS=13、SD CS=12），`BOARD_CC1101_SPI_SHARED=0`（该宏特指"与 LCD 共 SPI2"，不可置 1）。

**CC1101 与 SD 共用 SPI3 的处理**（`components/furi_hal/furi_hal_spi.c` 第 250-261 行）：`furi_hal_spi_acquire()` 里当 `BOARD_SUBGHZ_SPI_HOST == BOARD_SD_SPI_HOST` 时，对 subghz 总线额外加一把全局 SPI 互斥锁 `furi_hal_spi_bus_lock()`；`furi_hal_sd.c` 每笔 SD 事务也拿同一把锁。原因注释写得很清楚：ESP-IDF 只对单笔 SPI 事务做串行化，CC1101 的"strobe+读状态"多事务序列可能被另一任务的 SD 多块传输切碎，必须锁住整段序列；LCD 在 SPI2，无需参与。这是 ADV 上 CC1101/SD 共线的正确解法。

**汉化面**：**无 UI 翻译系统**。`components/locale/` 与 `applications/services/locale/` 只做度量单位（公制/英制）、时间格式（12/24h）、日期格式（DMY/MDY/YMD），不含任何界面字符串翻译。全仓无 `.fti`、无 gettext 数据、无 `LocaleMessages/_locales/FuriStrings` 机制；界面文字是英文硬编码 C 字面量。**无中文语言包**——源文件里出现的汉字仅在注释（如 `subbrute_protocols.c` 第 772 行 "PT2262常见抬杆码"），PNG 命中是二进制误报。规模量级：`applications/` + `applications_user/` 共 2075 个源文件含字符串字面量。

**额外发现**：`Cardputer-ADV_Pinout.txt` 标注一处疑似冲突——`BOARD_PIN_IR_RX`(GPIO1) 与 `BOARD_PIN_QWIIC_SCL`(GPIO1) 定义到同一引脚（该 txt 末段 FLAGGED CONFLICT）。

## 三、pinchepasta mostly-a-Flipper

**许可证**：**无 LICENSE 文件**（同 ElicoftZ，`ls LICENSE* COPYING*` 为空，API `license = null`）。README 明言 "This is a fork of Sor3nt's Flipper-Zero-ESP32-Port"。

**最新 release**：tag `v1.1.4`，名称 "mostly-a-Flipper v.1.1.4"，发布于 2026-10-24T21:19:59Z（**比 ElicoftZ 的 1.16P1 更新近三个月**）。发布物：**`mostly-a-Flipper.bin` = 3,027,792 字节**（≈2.89 MiB）——注意它**不用** `Flipper-cardputer_adv-merged.bin` 这个文件名，那是 ElicoftZ 的命名。全部 5 个 release：v1.1.4=3027792、v1.1.3=3021376、v1.1.2=3021296、v1.1=3348320、v1.0=3021024（API `/releases`）。

**编译方式**：ESP-IDF，同 ElicoftZ 结构（`build.sh`、`targets/`、`sdkconfig.defaults.m5stack_cardputer_adv` 都在）。

**分区表 CSV**：
- `partitions_multiboot.csv`：与 ElicoftZ **逐字节相同**（`diff` 无差异）。
- `partitions_singleapp_large.csv`：与 ElicoftZ 仅 **NVS 容量不同**——pinchepasta 把 `nvs` 从 `0x6000`（24KB）改成 `0x20000`（**128KB**），注释说明是 BT/WiFi 配对项写满后大 blob 静默写失败，故扩容；factory 仍是 `0x600000`（6MB）。

**CC1101 引脚与 SPI3 处理**：与 ElicoftZ **完全一致**——CC1101 SCK=40/MISO=39/MOSI=14/CSN=13/GDO0=5，`BOARD_SUBGHZ_SPI_HOST=SPI3_HOST`，`BOARD_CC1101_SPI_SHARED=0`（`components/furi_hal/boards/board_m5stack_cardputer_adv.h` 第 127-141 行）；`furi_hal_spi.c` 第 251 行同样的 SPI3 全局锁注释与实现。

**差异**：README 强调它是 "highly customized" 版本，声称 QFlipper 与 BLESP v3 兼容，并新增 Rolljam（两台 ADV 经 espnow 协作）。多出 `flipperpatch2.sh`、`rcfix.py`、`sigfix.py`、`.mfp-rolling-bypass-backup`、`.mfp-rolljam-backup` 等文件。

**汉化面**：同 ElicoftZ——无翻译系统、无中文语言包，英文硬编码。

## 四、关键差异对照（CC1101 引脚在两系固件里不同）

这是本项目最需要留神的一点：**同一块 U219（Cap CC1101）帽，Bruce 与 Flipper 移植版用的 CS/GDO0 引脚不一致**。

| | CS | GDO0 | SW0 | 共用总线 |
|---|---|---|---|---|
| Bruce `m5stack-cardputer`（M5 Cap 预设） | **5** | **15** | 13 | Arduino SPI（40/39/14），与 SD(cs=12) 共线靠 CS 区分 |
| ElicoftZ / pinchepasta Flipper 移植 | **13** | **5** | 无（UINT16_MAX） | ESP-IDF SPI3_HOST（40/39/14），与 SD(cs=12) 靠 CS-mux + 全局锁 |

证据：Bruce `interface.cpp` 第 9、135-145 行 + ini `CAP_CC1101_SS_PIN=5`；Flipper `board_m5stack_cardputer_adv.h` 第 127-141 行。两者矛盾，**在真机接 U219 前必须先对照 M5Stack 官方 Cap CC1101 原理图确认到底哪组对**——这直接影响后续任何固件的射频功能，不得想当然。

## 五、未核实项（UNVERIFIED）

- Bruce release 的 `Bruce-m5stack-cardputer.bin` 是否真能跑在 ADV 上（运行时 TCA8418 探测是源码推断，未真机验证）。
- M5Stack U219 帽在 Cardputer ADV 上 CC1101 的真实 CS 引脚（5 还是 13）——两系固件矛盾，需官方原理图或实测仲裁。
- Flipper 移植版仓库无 LICENSE 的合规后果（上游 GPLv3 传染性是否要求本 fork 也必须 GPL）——这是法律判断，本任务只记录"无 LICENSE 文件"这一事实，不下结论。
- pinchepasta 相对 ElicoftZ 的代码级差异清单（本任务只核了分区表、板级头文件、SPI 锁三处，未做全量 diff）。
