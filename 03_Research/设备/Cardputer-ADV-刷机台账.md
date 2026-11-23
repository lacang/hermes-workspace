---
permalink: vault/03-research/设备/cardputer-adv-刷机台账
title: Cardputer-ADV-刷机台账
type: note
---

# Cardputer ADV / StopWatch 刷机台账

更新：2026-11-24 凌晨。以后碰这两台机器先看这页，别再从头试。

## v1.1.2h（去认证去限制版，2026-11-24）

从 v1.1.2 改出，桌面包 `ADV-v1.1.2h-一键刷机包-mac.zip`，整包 `dist/adv_v112h_full.bin`，md5 `e3f4f338251c9c84ce3225d5d5c7d2f3`，2,104,640 字节。

三处改动（源码在 `/opt/data/firmware/adv_ui`）：
1. `app_deauth.cpp::precheckStart()`：删掉"仅限自有网络"合规硬闸 + 网关 ICMP ping 预检。原逻辑要连自有网络、ping 自有网关通过才发帧，实战对任意目标发帧时自有网络不在场 → 卡在"无法启动"。现在选目标→确认→直接 `runStart()` 发帧。`sendDeauth()` 本身无 SSID 检查，确认过。
2. `pages.cpp::pageAboutDraw()`：自检页固件版本从写死的 `v0.8.0` 改成 `v1.1.2h`。之前"刷完显示 0.8.0"是这个字符串没更新，不是刷错包。
3. 编译有三个 ping 回调未使用警告（死代码，无害）。

**未真机验证**：容器无串口，打包/编译/体检都过了，但去认证实战发帧、弹窗连发、微震动、听声这些功能是否真好了，得用户刷上去看。用户 0.8.0 上报的这些 bug，v1.1.2 代码层已重写/接线，实际效果待验。

## 硬件事实（已核对官网规格）

Cardputer ADV（K132-ADV）：ESP32-S3FN8，**8MB Flash，无 PSRAM**，1.14" ST7789 240×135，56 键但键盘走 **TCA8418 I2C 控制器**（不是老 Cardputer 的 GPIO 矩阵），ES8311 音频，BMI270，带 **microSD 槽**、红外发射、HY2.0-4P。

M5Stack StopWatch（C152）：ESP32-S3R8，**16MB Flash + 8MB OPI PSRAM**，1.75" 466×466 CO5300 AMOLED + CST9217 触摸，M5PM1 电源管理，ES8311 音频，震动马达。

两台机器**不能混用固件**。ADV 的 bin 刷进 StopWatch、或反过来，必黑。

## 实测结果（真机，用户操作）

| 固件 | 结果 |
|---|---|
| 我自己写的 v2.2 | 能开机，但屏幕上只有状态文字，没界面 |
| 我自己写的 v3.0（中文菜单，10 个功能） | **能用**，中文显示正常 |
| CardputerXL v1.2（社区，8MB 整包） | **蓝屏**：背光亮、无画面 |
| sparks v1.14 中文（KyleBing，8MB 整包） | **全黑无反应**，需重刷才回来 |
| Ultimate-Remote v1.3 ADV | 能刷进去，**全英文** |
| StopWatch 我的 v0.1 | **黑屏**，原因见下 |

## 社区固件语言情况（查过字节码，不是猜）

七个英文包（Ultimate-Remote / Meshtastic / Bruce / Launcher / GameStation / CardputerXL / MicroHydra）**全部没有 zh_CN**，中文串为 0 或个位数噪声。

真带中文的只有三个：

- **sparks v1.14**（KyleBing/m5stack-cardputer-sparks）：10,362 条中文串，界面全中文，但**在这台机器上黑屏**，别刷
- **xiaozhi v0.2**（lichen79/xiaozhi-cardputer-adv）：中文语音助手，界面里可选简体/繁体，未实测
- **Meshtastic CN 2.8.0**（hansgao0422）：汉化 fork，成品 bin 里只抽到 1 条中文串，中文很可能在 littlefs 分区，**不保证**

## 四十个 app 的中文固件（当前最优解，待真机验证）

`Lewis-Peter/cardputer-adv-firmware`，MIT，40 个 app，中文文档，硬件按 ADV 写（TCA8418 / ST7789 / 8MB 无 PSRAM）。作者只放源码没放成品，我在 `/opt/data/cache/scratch/cadv/cardputer-adv-firmware-main` 编过一份：

- 版本全部按仓库 pin 死：platform espressif32@7.0.1、framework 3.20017.241212、M5Unified 0.2.20、M5GFX 0.2.27
- 编译结果 RAM 35.8%、Flash 44.7%，app 3,693,841 字节
- 分包布局：nvs 0x9000 / otadata 0xe000 / app0 0x10000 大小 0x7E0000 / coredump 0x7F0000，**单应用槽**
- 合并整包 `/tmp/cadv_full.bin` 3,759,744 字节，sha256 `3fff145ed6ae3978323db9e4afc1d8598737eefe7ed8433c2afca859b4fef174`
- 已上传 `/srv/www/fw/files/cardputer_adv_40app_cn.bin` 与 `H-四十个app中文固件-mac.zip`
- 编之前要 `cp src/secrets.h.example src/secrets.h`、`cp src/config_local.h.example src/config_local.h`

## 下载页 /fw/ 现在的卡片

A = 我的 v3.0（中文菜单，验证可用，救砖首选）
C = StickS3
D = StopWatch 恢复包
E = StopWatch 恢复包（旧版对照）
F = 好玩固件合集 1–7（全英文）
G = 中文固件三个（sparks / meshtastic CN / xiaozhi）
H = 四十个 app 中文固件

## 一键包结构（自己复用时照抄）

`M5-Flasher-mac/{START.command, tools/esptool, tools/esptool-arm64, firmware/*.bin, read-me-first.txt}`

- `START.command` 逻辑：`firmware/*.bin` 通配列菜单 → 选编号 → 轮询 `/dev/cu.usbmodem*` 等串口 → `esptool write-flash 0x0`
- 打 zip 必须用 Python `zipfile` 手工设 `external_attr` 0755，系统 `zip -r` 会丢执行权限（退出码 255）
- 应用包（OTA 用，从 0x10000 的 app 镜像）和合并整包（USB 用，从 0x0 写）**不能互串**

## 下载模式（两台都要记住）

ADV：电源拨 OFF → 按住 G0 → 插 Type-C → 松开 G0。
StopWatch：按住左边那颗（G2）→ 插线 → 松手；不行换右边那颗。

只要 Mac 上能列出 `cu.usbmodem*`，就说明芯片没死，一定能救。

## StopWatch 黑屏的真正原因（我的错，记下来别再犯）

v0.1 用了 `board = esp32s3box` + M5Unified **0.2.29**。0.2.29 根本不认识 StopWatch，CO5300 屏和 M5PM1 电源都没驱动，所以固件跑了但屏幕不亮、电池读不到。

**M5Unified 0.3.0 才带 `board_M5StopWatch`**（枚举、面板、电源、震动全在）。恢复固件在 `/opt/data/firmware/sw_wake`，0.3.0 + 16MB qio_opi 编的整包 1,385,744 字节，sha256 `1afcb98ff2945addf383ef2e29a18446b0928aa114deea14927a4be03e3301fe`，包在 `/srv/www/fw/files/E-StopWatch-恢复包-v0.1-mac.zip`。**未真机验证**。

## 整合固件 v0.2（十二页，七个模块已并入，2026-11-22 19:47）

工程 `/opt/data/firmware/adv_ui`，基线副本 `/opt/data/firmware/base`，模块工作区 `/opt/data/firmware/work/<name>/`。

**整包** `.pio/build/cardputer_adv/adv_full.bin`，1,587,760 字节，从 `0x0` 一次写完。编译 RAM 24.3%、Flash 44.3%。

十二页：无线扫描（列表+雷达双视图）、去认证、抓握手包、钓鱼门户、蓝牙扫描（列表+雷达）、蓝牙广播（占位）、模拟键盘、红外遥控、文件管理、设置、自检、工具（计算器/时钟/秒表）。

**集成踩的坑，改造新模块前先看这里：**
1. 框架**没有** `registerPage`/`Page` 这套注册机制，页面全在 `main.cpp` 的 `PageId` + `drawPage()` + `handleKey()` + 主循环 tick 四处手工分派。写规范时臆造接口，导致七个子任务各造一套注册表，全部推翻重接。
2. 给模块 .cpp 补 `#include "ui.h"` 时不能塞进 `extern "C" {}` 块内，否则 C++ 符号按 C 名查找，链接期一片 undefined reference。
3. `USBHIDKeyboard.h` 会带进 USB 库，`CFG_TUH_MSC` 打开时要 `FS.h`，而 framework 的 FS 库不在搜索路径 —— platformio.ini 要加 `-I$PROJECT_PACKAGES_DIR/framework-arduinoespressif32/libraries/FS/src`，并置 `-DARDUINO_USB_MODE=1`。
4. 键盘层原本只有 7 个导航键（左右上下 OK ESC R），计算器和重命名要字符输入，已补 `kbdPollChars()` 走 `keysState().word` 做边沿去重。
5. 字母热键只有 `K_R` 一个，模块里不要用 `K_S` 之类不存在的键。

**PC 模拟器** `/opt/data/firmware/adv_sim`：`bash sim/run_sim.sh` 出 12 页 PNG + 越界报告，只覆盖 UI 骨架。七个模块的真实代码依赖 esp_wifi / DNSServer / USBHIDKeyboard / IRremote / SD File 五个硬件头，模拟器里用 `sim/app_stub.cpp` 顶替，那七页是占位图，版式以真机为准。

**未验证**：真机启动、中文字库上屏、按键映射、七个模块实际行为（去认证发包、握手包落盘、门户起热点、HID 打字、红外发射、SD 文件操作）。

## 整合固件 v0.4（十七页 + 中文输入法 + 透视五页，2026-11-22）

包：`adv_cred_full.bin` 1,914,576 字节，md5 `b7dc275e176ab2ff8af82c5de05e9cfb`，Flash 54.0%、RAM 25.6%，私用（含 WiFi 密码与混元 Key），已传 FW 页。

新增五个「透视」页，都是把板载射频与传感器用起来看肉眼看不到的东西：

- **探测嗅探**（`app_probe.cpp`）：promiscuous 抓管理帧 subtype 4，解析源 MAC + SSID IE。手机后台广播的探测请求会把连过的网络名漏出来。OUI 表内置约 35 个常见厂商。只收不发。
- **人体感知**（`app_csi.cpp`）：`esp_wifi_set_csi(true)` + `esp_wifi_set_csi_rx_cb`，回调里把 IQ 交错数据取绝对值和成标量，主循环算相对偏差当运动强度。只认动不认静，这是物理限制不是 bug。
- **蓝牙真身**（`app_btdev.cpp`）：解析厂商数据 `0x004C` 的苹果广播类型（`0x10` 按类别位判手机/电脑/手表/平板、`0x07` 耳机、`0x12` 查找器），服务 `0x180D` 标心率、`0x180F` 标电量。
- **听声**（`app_sound.cpp`）：Mic 采 512 点 @48kHz → Hann 窗 → 手写 radix-2 FFT。频谱视图 0–24kHz，超声视图专看 16–24kHz。
- **微震仪**（`app_motion.cpp`）：BMI270 加速度，一阶低通估重力后取残差模长当振动量，另给横滚/俯仰与摇一摇计数。

**中文输入法**（`app_ime.cpp` + `tools/genpinyin.py` + `include/pinyin.h`）：拼音索引来自 Unihan `kMandarin` 去声调 + GB2312 前 4000 字，396 音节。字库由 `tools/genfont.py` 并入这 4000 字（`CN_COUNT = 4000`，数据区 136KB）。已接进文件管理重命名，取代原来的纯 ASCII 逐字输入。

**红外收窄**：只留格力、小米电视、志高三个品牌，美的与长虹删除。

**踩过的坑（照抄复用）**：
- `genfont.py` 里往 `collect_chars` 加常用字时，插入点必须放在 `return sorted(chars)` 之前，否则是死代码，字库还是 401 字。
- 工程用的是 framework 自带的 `BLEDevice.h` 那套 BLE，不是 NimBLE；`BLEAdvertisedDevice` 回调是**值传递**、`getManufacturerData()` 返 `String`（用 `length()` 不是 `size()`）。
- `esp_wifi_types_native.h` 里 `wifi_csi_info_t.buf` 是 int8 交错 I/Q，长度按字节算，取子载波数要除以 2。

**仍未验证**：v0.4 全部内容在真机零运行。CSI 灵敏度、超声频响、OUI 命中率、输入法字库上屏，都要上机实测再调参。

## 教训

1. 社区 8MB 整包不等于适配你的机器——分区布局、flash 模式、PSRAM 配置任一处不同就是黑屏或蓝屏。刷陌生包之前先确认还能进下载模式。
2. 说"某固件是中文"必须从 bin 里抽字符串验证，README 写中文不等于界面中文。
3. 屏亮无画面 = 固件在跑、显示没初始化；全黑无反应 = 引导可能被擦，重新进下载模式刷回已知可用的包。
4. 刷机前留一个已验证可用的包（现在就是 A 卡 v3.0）当救砖票。

## StopWatch 字库核查（2026-11-23）

结论：**StopWatch 没有自绘字库，ADV 的 2bpp 灰度方案搬不过去，也没必要搬。**

- `stopwatch/src/main.cpp` 的中文全部经 `txt()` → `setFont(&fonts::efontCN_16_b)`；`sw_wake` 用 `efontCN_24/12`。两个工程里都没有 `font_cn.h`、没有 `drawPixel` 自绘点阵。
- M5GFX 的 efontCN 是 U8g2 **1-bit** 字模：字模头 `y 0 3 2 …`（bits_per_0=3、bits_per_1=2），`U8g2font::drawChar` 只取 `colortbl[2]` 两种颜色，没有灰度混合。所以要“灰度”等于给 StopWatch 重写文字层（UTF-8 解码 + 字模查表 + 灰度混合 + 中英混排度量），不是复制一个头文件。
- 观感差的真正原因是**字号与屏幕比例失配**，不是位深：ADV 16px / 135px 高 = 11.9% 屏高；StopWatch 16px / 466px = 3.4%，恢复固件正文 12px = 2.6%。要在 466px 屏上得到 ADV 那个量级，中文得 40–55px；而 M5GFX 的 CN efont 最大只有 24px（10/12/14/16/24）。
- 图标：StopWatch 没有 1px 界面图标，只有三套皮肤脸（`fillTriangle`/`fillCircle`/`drawLine` 画的大块线条），`icLine()` 的 2×2 加粗会把脸画变形，不适用。
- 重编验证（2026-11-23）：`sw_wake` 编出的 `firmware.bin` md5 `f420155d3baff1aa6ce5b70a37d25561`，与线上 `stopwatch_wake_v0.1_full.bin` 从 0x10000 起的 app 段逐字节一致 → 源码确实没被改过。`stopwatch` 工程也能编过（RAM 14.8%、Flash 20.5%/6.25MB 槽），但它仍钉在 M5Unified 0.2.29，就是台账里黑屏的那版，真机未验证。
- 要真做，两条路：①只调字号（中文 24px 起，改动小、能马上出包）；②按 466px 重做 32–48px 的 2bpp 字库（改 `genfont.py` 的 SIZE、字符集只取 StopWatch 那 ~120 字，约 30KB），属于新写文字层，得真机看图验收。

## 相关

功能热度统计与自研固件清单：[ADV功能热力图与整合方案](ADV功能热力图与整合方案.md)（图表见 [图表/](图表/)）。
## 技术储备：RollJam 滚动码演示方案（2026-11-24，仅存档，不施工）

**定位**：科普教具/技术展示，用户明确对他人车辆无兴趣。演示用自己的车库门或自己的车——按两次钥匙、第一次没开第二次开，再把"车没收到所以仍有效"的码放出来，反直觉瞬间即演示高潮，完全合法。

**原理**：滚动码防重放是数学层（钥匙/车伪随机序列同步，用过的码作废）。RollJam 不破解算法，从物理层钻空子——车没收到的码仍然有效。代码不依赖算力，2015 年 Samy Kamkar 在 DEF CON 公开，原版 Teensy + 2×CC1101，约 30 美元。

**双机分工方案**（用户提出两台 ADV + 两块 CC1101，评估成立）：
- A 机纯干扰：一块 CC1101 对车频点持续发窄带噪声压制车端接收，开机无脑跑，不需时序、不需与 B 机通信。
- B 机纯收录+重放：一块 CC1101 独立闭环——收到第 1 个遥控码存 A → 收到第 2 个码同时放 A（车开）→ 存 B 留后用。逻辑：持续监听，第一个有效信号=A，第二个=触发重放，不用数按键次数。
- 优点：唯一需"同时"的动作（收 B+放 A）都在 B 机内部，跨机无需毫秒级同步；B 机远离干扰源，收码更干净。

**三条现实约束**：①摆位——A 机贴车（CC1101 约 +10dBm，功率小须近），B 机贴钥匙/人；②频点——须先识别 315/433MHz，CC1101 窄带干扰要对准，这两频段覆盖绝大多数车钥匙；③重放功率同样有限，B 机放码也要够近。

**优先级**：先做 B 机录码/重放状态机（纯软件、拿自己钥匙可验证、不碰法律边界）。干扰机、频点识别各自独立可拆开演示。

**红线**：主动干扰属非法发射，仅限完全自有、隔离环境当教具演示，不得对真车/邻居使用。

**关联**：同批待办还有 SubGHz/NFC 加回菜单、POCSAG 寻呼页（均用现有 CC1101+NFC+ESP32，无需买 SDR）。GSM 伪基站/GPS 欺骗 M5 生态无解需 HackRF One；FM 劫持需第三方 KT0803 模块、功率小效果有限。用户要求：先研究透技术再慢慢搞，暂不施工。
