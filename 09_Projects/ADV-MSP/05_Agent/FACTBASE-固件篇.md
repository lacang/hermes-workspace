---
permalink: vault/09-projects/adv-msp/05-agent/factbase-固件篇
title: FACTBASE 固件篇 — Flipper v2.0.0 / Bruce v1.1.0 菜单·功能·双语·路径事实底稿
type: note
---

# FACTBASE 固件篇（P0 事实核验底稿）

- 生成日期：2026-11-30（CST）
- 性质：**只读调查底稿**。未改源码、未改固件、未刷机、未连接设备、未提交 Git。唯一写入是本文件。
- 核验对象：Flipper 移植版 v2.0.0（`Dolphin-U219-CardputerADV-ZH-v2.0.0-full-8MB.bin`）、Bruce v1.1.0 字体接入版（`Bruce-U219-CardputerADV-ZH-v1.1.0.bin`）。
- 核验方法：回到两份源码工作树实读菜单数组、应用声明、二级菜单字符串、双语映射与错误提示；与 037 / 039 词条表、041 / 042 / 043 报告交叉比对。**"源码里有字符串"不等于"功能真机可用"**，全文分档标注。

## 证据级别定义（全文通用，与 FACTBASE-硬件篇一致）

| 标签 | 对应任务四档 | 含义 |
|---|---|---|
| 【实测】 | 已验证（限软件侧） | 本次真实执行的 `sha256sum` / 文件读取 / 源码行号读取 |
| 【源码】 | 源码确认未实机验证 | 本底稿实读的具体文件:行号，**未**在真机运行 |
| 【日志】 | 根据官方资料/项目记录推断 | 来自 038 / 040 / 041 / 042 / 043 等既有报告 |
| 【推断】 | 根据官方资料推断 | 有间接证据，无直证 |
| 【尚未验证】 | 尚未确认 | 无源码/无实测；或需真机、仪表、隧道恢复 |

五级状态沿用 043：`build / static / flash_layout / flash / functional`。两套候选固件当前 **`flash=false`、`functional=false`**。

---

## 0. 固件身份与源码树对应关系（边界声明）

| 项 | Flipper 线 | Bruce 线 |
|---|---|---|
| 冻结产物 | `Dolphin-U219-CardputerADV-ZH-v2.0.0-full-8MB.bin` | `Bruce-U219-CardputerADV-ZH-v1.1.0.bin` |
| SHA256（本次实测） | `10d43b993edbfc884fb0e139cc0415b9cfe042b04764ac5d63488f22b528b7ba` | `0e4726c269cc4323ee50ca3a194a796aa4301d39614344c67d0ade64ae4370a6` |
| 大小 | 3,300,368 B | 5,367,808 B |
| 源码工作树 | `/opt/data/cache/scratch/dolphin_real` | `/opt/data/cache/scratch/advmsp/repos/bruce/firmware-main`（无 `.git`） |
| 证据 | 【实测】`sha256sum` 与 043 冻结令一致 | 【实测】`sha256sum` 与 043 冻结令一致 |
| 源码↔固件同一性 | 【尚未验证】工作树 git HEAD `728a19e4`，存在未提交改动；本次未重编、未比对编译产物 | 【尚未验证】当前 `.pio/build/m5stack-cardputer/firmware.bin` SHA 为 `126ce3b7…`（app-only 4,500,976 B），与 v1.1.0 合并包不同；041 报告记录 v1.1.0 由该树编译属【日志】 |

> 因此：**下面的菜单/功能清单是"当前源码树的事实"**；把源码树等同于已冻结二进制，证据不足（缺口 GAP-06）。

---

## 1. Flipper v2.0.0 功能清单

### 1.1 主菜单结构（顶层 12 项）

主菜单由 `loader_menu_build_menu()` 组装：`Apps` 容器 + `FLIPPER_APPS` + `FLIPPER_EXTERNAL_APPS` + `Settings` 容器。
来源【源码】：`build_cardputer_adv/generated/applications.c:93,171`（本次实读的生成文件）、`components/loader/loader_menu.c:141-171`、`components/loader/loader.h:9`（`#define LOADER_APPLICATIONS_NAME "Apps"`）。
中文显示名按 `zh_lookup()` 的**整串精确 `strcmp`**推导：命中即输出 `English（中文）`，未命中保持英文。
来源【源码】：`components/gui/zh_dict.c:1357-1388`、`components/gui/canvas.c:264-275`；词条【日志/源码】037 + `zh_dict.c`。

| # | 英文原名（源码精确串） | 双语显示名（推导） | appid / path | 用途 | 证据与来源 |
|---|---|---|---|---|---|
| 1 | `Apps` | Apps（应用） | `LOADER_APPLICATIONS_NAME` | 插件/应用二级容器，22 项（见 1.2） | 【源码】`loader.h:9`；037「Apps=应用」 |
| 2 | `Sub-GHz` | **Sub-GHz（未命中，显示英文）** | `subghz` | CC1101 Sub-GHz 收发：读/录/发/干扰/频谱，见 §5.1 | 【源码】`applications.c:93`；字典只有 `SubGhz`≠`Sub-GHz` |
| 3 | `125 kHz RFID` | **未命中，显示英文** | `lfrfid` | 125 kHz 低频 RFID 读/写/模拟，见 §5.3 | 【源码】`applications.c:172`；字典有 `LF RFID` |
| 4 | `NFC` | **未命中，显示英文** | `nfc` | NFC 读/写/模拟，PN532 + ChameleonUltra(BLE)，见 §5.2 | 【源码】`applications.c:173`；字典为小写 `nfc` |
| 5 | `Infrared` | Infrared（红外） | `infrared` | 红外遥控/学习/通用库，见 §5.4 | 【源码】`applications.c:174`；`zh_dict.c`「Infrared=红外」 |
| 6 | `Recorder` | Recorder（录制器） | `recorder` | 录音/录制类插件 | 【源码】`applications.c:175`；037「Recorder=录制器」 |
| 7 | `NRF 2.4GHz` | **未命中，显示英文** | `nrf24` | 2.4GHz nRF24L01+ 频谱/干扰/MouseJacker，见 §5.6 | 【源码】`applications.c:176`；字典有 `nRF24 Jammer` |
| 8 | `WiFi` | **未命中，显示英文** | `wlan` | ESP32-S3 Wi-Fi：连接/握手抓包/Deauth/ Evil Portal，见 §5.5 | 【源码】`applications.c:177`；字典为 `Wifi` |
| 9 | `Bluetooth` | Bluetooth（蓝牙） | `ble_spam` | BLE Spam / Walk / 服务枚举，见 §5.5 | 【源码】`applications.c:178`；037「Bluetooth=蓝牙」 |
| 10 | `Bad USB` | **未命中，显示英文** | `bad_usb` | BadUSB HID 键盘脚本 | 【源码】`applications.c:179`；字典有 `BadUsb` |
| 11 | `Clock` | Clock（时钟） | `clock` | 时钟/闹钟 | 【源码】`applications.c:180`；037「Clock=时钟」 |
| 12 | `Settings` | Settings（设置） | 容器 | 8 项设置（见 1.3） | 【源码】`loader_menu.c:171-175`；037「Settings=设置」 |

> 注：`FLIPPER_APPS` 只含 `subghz` 一项，其余无线电模块均为 `MENUEXTERNAL` 外部应用（`applications.c:171-182`）——这是移植版的真实分组，不是官方 Flipper 原版菜单顺序。

### 1.2 `Apps` 二级菜单（22 项，`FLIPPER_INTERNAL_EXTERNAL_APPS`）

来源【源码】：`build_cardputer_adv/generated/applications.c:184-209`、`components/loader/loader_applications.c:191-198`（submenu header = `"Applications"`）。
"命中"列指英文原名是否在 `zh_dict.c` 中**精确整串命中**（大小写敏感）：

| 英文原名 | 命中→双语显示 | 用途 | 英文原名 | 命中→双语显示 | 用途 |
|---|---|---|---|---|---|
| Tamagotchi | 拓麻歌子 | 电子宠物 | Authenticator | 未命中 | TOTP 动态口令 |
| Pong | Pong（乓） | 乒乓球游戏 | Game 15 | 未命中 | 数字华容道 |
| FindMy Flipper | 查找我的设备 | 寻找设备 | Snake 2.0 | 未命中 | 贪吃蛇 |
| Weather Station | 气象站 | 气象站接收 | Blackjack | 未命中 | 21 点 |
| QRCode | 二维码 | 二维码生成 | Blackjack Split | 未命中 | 分牌 21 点 |
| Slots | 未命中 | 老虎机 | Texas Holdem | 未命中 | 德州扑克 |
| nRF24 Jammer | 2.4G 干扰 | 2.4G 干扰 | Asteroids | 未命中 | 小行星游戏 |
| XRemote | 未命中 | 通用遥控 | [GPIO] RGB LED | 未命中 | GPIO RGB LED |
| Key Copier | 未命中 | 钥匙复制 | ProtoPirate | 未命中 | 协议分析（RF） |
| Tetris | 未命中 | 俄罗斯方块 | DOOM | 未命中 | DOOM 游戏 |
| ZeroFIDO | 未命中 | FIDO2 认证 | Dice D&D | 未命中 | 骰子 |
| — | — | — | 共 22 项 | 22 项全查：6 命中 / 16 未命中 | GAP-13 |

### 1.3 `Settings` 二级菜单（8 项）

来源【源码】：`applications.c:153-169`、`loader_menu.c:178-190`。
- 内部设置：`Power`（电源）、`Storage`（存储）、`Module Pins`（模块引脚）、`Sound & Display`（声音与显示）。
- 外部设置（通过 path 启动）：`About`（关于）、`Bluetooth`（蓝牙，`bt_settings`）、`Animation Customize`（动画定制）、`Passport`（护照）。
- 四项英文原名均在 `zh_dict.c` 精确命中（例：`Power=电源`），但真机显示未验证。

### 1.4 Flipper 双语机制（与 Bruce 的根本差异）

- 【源码】`components/gui/zh_dict.c:1357-1388`：`zh_lookup_bilingual()` 对 `zh_table[]` 做**整串 `strcmp` 精确匹配**，命中输出 `"%s（%s）"`（英文在前+全角中文括号），超 320 字节兜底退回英文；`zh_lookup()` 走同一路径。
- 【源码】`components/gui/canvas.c:264-275, 288-309`：所有 `canvas_draw_str` / `canvas_draw_str_aligned` 都先 `zh_lookup(str)`；左对齐且命中超宽时调用 `canvas_marquee_try()` 横向滚动。菜单项标签由 `menu.c:48/54/60`、`submenu.c:107/165/173` 经上述函数绘制 → **全局覆盖内部页、状态栏、扩展应用**，不是逐模块改字符串。
- 【日志】037 共 1364 条；042 记录已修正 27 条嵌套双括号瑕疵（文档字段，不影响运行时绘制）；038 为 v2.0.0 编译报告。
- 【尚未验证】Marquee 平滑度、长中文截断、真机实际命中表现（GAP-11）。

---

## 2. Bruce v1.1.0 功能清单

### 2.1 顶层菜单结构（16 项，`MainMenu::_menuItems`）

来源【源码】：`src/core/main_menu.cpp:31-56`（条件编译项已按 cardputer 环境展开）、`src/core/menu_items/*.h:8`（`MenuItemInterface(" getName ")` = 逻辑标识）、`src/core/main_menu.cpp:9-27`（`zhDispName()` 显示映射）、`:103-108`（`getName()` → `zhDispName()`）。
board 环境【源码】：`boards/m5stack-cardputer/m5stack-cardputer.ini` extends `${env.build_flags}`（**非** `env_light`），故 `LITE_VERSION` 未定义 → `#if !defined(LITE_VERSION)` 的 LoRa / FM / Ethernet / Wire Tools / JS Interpreter 全部编入。

| # | `getName()` 逻辑标识（不改） | `zhDispName()` 显示名 | 用途 | 证据来源 |
|---|---|---|---|---|
| 1 | `WiFi` | WiFi（无线网络） | Wi-Fi 连接/AP/攻击/WiFite/反向 Shell 等 | `WifiMenu.h:8`；`WifiMenu.cpp:55` |
| 2 | `BLE` | BLE（低功耗蓝牙） | BLE 扫描/Spam/键盘/Sniffer/iBeacon | `BleMenu.h:8`；`BleMenu.cpp` |
| 3 | `RF` | RF（射频） | CC1101/单脚 RF 收发、频谱、ProtoPirate | `RFMenu.h:8`；`RFMenu.cpp:17` |
| 4 | `NRF24` | NRF24（2.4G无线模块） | 2.4G 频谱/Jammer/MouseJack | `NRF24.h:8`；`NRF24.cpp` |
| 5 | `LoRa` | LoRa（远距离无线电） | LoRa Chat/改频/改用户名 | `LoRaMenu.h:8`；`LoRaMenu.cpp` |
| 6 | `FM` | FM（调频） | FM 广播/频谱/Hijack TA | `FMMenu.h:8`；`FMMenu.cpp` |
| 7 | `IR` | IR（红外） | 红外收发/TV-B-Gone/Jammer | `IRMenu.h:8`；`IRMenu.cpp:17` |
| 8 | `Ethernet` | Ethernet（以太网） | W5500 主机扫描/DHCP 耗尽/MAC 泛洪 | `EthernetMenu.h:8`；`EthernetMenu.cpp` |
| 9 | `GPS` | GPS（全球定位系统） | Wardriving/GPS Tracker/BLE+Wi-Fi 扫描 | `GpsMenu.h:8`；`GpsMenu.cpp` |
| 10 | `RFID` | RFID（射频识别） | PN532/ST25R3916/125kHz/EMV/NDEF | `RFIDMenu.h:8`；`RFIDMenu.cpp:17` |
| 11 | `Files` | Files（文件） | SD/LittleFS/WebUI/Connect/大容量存储 | `FileMenu.h:8`；`FileMenu.cpp` |
| 12 | `JS Interpreter` | JS Interpreter（脚本解释器） | 加载 JS 脚本 | `ScriptsMenu.h:8`；`ScriptsMenu.cpp` |
| 13 | `Clock` | Clock（时钟） | 时钟/计时器 | `ClockMenu.h:8`；`ClockMenu.cpp` |
| 14 | `Others` | Others（其他） | BadUSB/HID/iButton/QR/麦克风等 | `OthersMenu.h:8`；`OthersMenu.cpp` |
| 15 | `Wire Tools` | Wire Tools（线缆工具） | UART/I2C/SPI/JTAG/万用表/逻辑分析仪 | `WireToolsMenu.h:8`；`WireToolsMenu.cpp` |
| 16 | `Config` | Config（设置） | 显示/LED/音频/系统/引脚等设置 | `ConfigMenu.h:8`；`ConfigMenu.cpp` |

> **重要区分**：`getName()` 是 `disabledMenus`（隐藏应用）与串口命令 `appname.equalsIgnoreCase()` 的键，**保持英文**；`zhDispName()` 只改可见标签。来源【日志】040 §3.1、【源码】`main_menu.cpp:9-27,103-108`。
> `ConnectMenu.cpp` 存在（`ConnectMenu.h:8` = `"Connect"`）但**未注册进 `_menuItems`**，顶层不可直达；`FileMenu` 内有 `Connect（连接）` 选项，实际入口关系【尚未验证】（GAP-05）。

### 2.2 无线电相关二级菜单（源码字符串，均为硬编码双语）

来源【源码】：`src/core/menu_items/*.cpp` 的 `options`（每个文件的 `options = {` 行已定位）。全部为【源码确认未实机验证】。

| 顶层 | 二级菜单真实标签（节选，英文（中文）） |
|---|---|
| RF | `Scan/copy（扫描/复制）`、`ProtoPirate（ProtoPirate（协议 pirates））`、`Record RAW（原始录制）`、`Custom SubGhz（自定义SubGhz）`、`Spectrum（频谱）`、`RSSI Spectrum（RSSI频谱）`、`SquareWave Spec（方波频谱）`、`Spectogram（频谱图）`、`Listen（监听）`、`Bruteforce（暴力破解）`、`Jammer（干扰器）`、`Config（设置）`。标题 `Radio Frequency（射频）` + 模块探测结果 `(CC1101)` 或 ` Tx:/Rx:` |
| RFID | `Read tag（读取标签）`、`Read EMV（读取EMV）`、`Read 125kHz（读取125kHz）`、`Scan tags（扫描标签）`、`Load file（加载文件）`、`Erase data（擦除数据）`、`Emulate NDEF`、`Write NDEF`、`Amiibolink`、`Chameleon`、`PN532 BLE`、`PN532 UART`、`SRIX Tool`、`Add MIF Key`；标题后缀按探测显示 `(PN532-G33)/(PN532-G36)/(PN532-I2C)/(PN532-SPI)/(ST25R-SPI)/(ST25R-I2C)` |
| IR | `TV-B-Gone`、`Custom IR`、`IR Read`、`IR Jammer`、`Config`；配置：`Ir TX Pin`、`Ir RX Pin`、`Ir TX Repeats` |
| WiFi | `Connect to Wifi`、`Start WiFi AP`、`Turn Off WiFi`、`AP info`、`Wifi Atks`（内含 `Evil Portal`、`NetCut`、`ReverseShell`、`Listen TCP`、`Client TCP`、`SOCKS4 Proxy`、`TelNET`、`SSH`、`Sniffer`、`Channel Analyzer`、`Dual Band Analyzer`、`Jam Detect`、`SDR`、`Scan Hosts`、`Wireguard`、`Responder`、`Brucegotchi`、`WiFite`、`WiFi Pass Recovery`）等 45 个双语标签 |
| BLE | `Disconnect`、`Media Cmds`、`BLE Scan`、`iBeacon`、`Bad BLE`、`BLE Keyboard`、`BLE Spam`、`BLE Suite`、`Ninebot`、`Presenter mode`、`BLE Sniffer`；主入口 `Spam`/`Walk` 等在 `ble_spam` 子模块 |
| NRF24 | `Information`、`Spectrum`、`MouseJack`、`NRF Jammer`、`Config pins` |
| LoRa | `Chat`、`Change username`、`Change Frequency` |
| FM | `Brdcast std/rsvd/stop`、`FM Spectrum`、`Hijack TA` |
| GPS | `Wardriving`、`GPS Tracker`、`Scan WiFi Networks`、`Scan BLE Devices`、`Scan Both`、`Baudrate`、`GPS Config` |
| Ethernet | `Scan Hosts`、`DHCP Starvation`、`MAC Flooding`，未插模块报 `W5500 not found（未找到W5500）` |
| Wire Tools | `UART Terminal`、`I2C Bus`、`SPI Bus`、`JTAG Scanner`、`Multimeter`、`Logic Analyzer` |

### 2.3 Bruce 双语与字体机制

- 【日志】040：本 Bruce 无 i18n/语言包，全部为源码硬编码字面量；汉化=改显示字符串 + 生成 CJK 字库。二级/内部菜单 **283 处**替换（Config 89、WiFi 49、RFID 19、RF 19 等），顶层新增 `zhDispName()` 17 项映射。
- 【日志/源码】041：v1.1.0 把 `include/ZhBilingual16.h`（CJK GFXfont，9,681 B 位图）通过 `src/core/zh_font.cpp:74 setFreeFont(&Zh16Font)` 真正链接进固件；`display.cpp:265/279/300/305/1142/1205/1248/1288` 使用 smart 绘制入口。静态字节比对：v1.1.0 偏移 265,232 检出 32 字节唯一签名，v1.0.0 未检出。
- 【源码】board flag `-DLOAD_GFXFF=1`（`boards/m5stack-cardputer/m5stack-cardputer.ini`）启用 FreeFont 路径。
- 【尚未验证】字形清晰度、行高/下划线/换行真机观感（GAP-11）；大量模块内直接 `tft.print` 未逐一接入 smart 入口（041 自述剩余项）。

---

## 3. 无线电协议 / 频段与源码位置对照

**证据级别统一为【源码确认未实机验证】**；下列"支持"仅指源码存在实现/枚举，不等于真机可用或合规。

| 固件 | 模块 | 频段 / 协议（源码事实） | 源码位置 |
|---|---|---|---|
| Flipper | Sub-GHz / CC1101 | 频率表 300–348 / 387–464 / 779–928 MHz，含 315、433.92（默认）、868.35、915 MHz；66 个协议 `.c`（Came、Somfy、Keeloq、TPMS 等）；驱动 `cc1101.c` | `lib/subghz/subghz_setting.c:16-85`；`lib/subghz/protocols/*.c`；`lib/drivers/cc1101.c` |
| Flipper | Sub-GHz 危险频段 | 读 SD `/ext/subghz/assets/dangerous_settings` 的 `yes_i_want_to_destroy_my_flipper` 后 `set_dangerous_frequency()` | `applications/main/subghz/subghz_dangerous_freq.c:9-30` |
| Flipper | NFC | 协议枚举 ISO14443-3a/3b/4a/4b、ISO15693-3、FeliCa、MIFARE Ultralight/Classic/Plus/Desfire、SLIX、ST25TB、NTAG4xx、Type4Tag、EMV；读卡后端 **PN532**，另可切 ChameleonUltra over BLE | `components/nfc/protocols/nfc_protocol.h:179-199`；`applications/main/nfc/scenes/nfc_scene_detect.c:6-11` |
| Flipper | 125 kHz RFID | EM4100(32/16)、Electra、H10301、Idteck、Indala26/224、FDX-A/B、HID Generic/Ex、Viking、Jablotron、Paradox、Keri、NexWatch、GProxII、Noralsy | `lib/lfrfid/protocols/lfrfid_protocols.c:1-42` |
| Flipper | Infrared | 编码/解码 NEC、RC5/RC6、Samsung、SIRC、Kaseikyo、Pioneer、RCA；SD 资源库 tv/ac/audio/fans/leds/projectors | `lib/infrared/encoder_decoder/*`；`applications/main/infrared/resources/infrared/assets/` |
| Flipper | Wi-Fi | ESP32-S3 原生 Wi-Fi（非 CC1101）：Scan/Handshake/Deauth/Sniffer/Evil Portal/SSID Spam | `applications/main/wlan_app/scenes/scene_main.c:34-70` |
| Flipper | BLE | ESP32-S3 BLE：`attack_names[]`（SwiftPair 等）、Walk 服务/特征枚举 | `applications/main/ble_spam/scenes/scene_spam_menu.c:3-26`、`scene_running.c:16` |
| Flipper | GPIO | 手动引脚控制**已移植**；源码注释明确 "USB-UART bridge is not ported to ESP32 yet" → 该功能缺失 | `applications/main/gpio/application.fam`（注释 + `sources=`） |
| Bruce | RF / CC1101 | 频率表 57 项，300–348 / 387–464 / 779–928 MHz，含 433.92（默认）、868.35/868.4/868.8/868.95、915、928；可输入 280–928 MHz，`Invalid frequency` 报错 | `src/modules/rf/rf_utils.cpp:22-84`、`rf_utils.h:18`；`src/core/settings.cpp:765-785`；`platformio.ini:247,302` |
| Bruce | RFID | 模块枚举 PN532(I2C/SPI/UART/BLE)、ST25R3916(SPI/I2C)、M5 RFID2、Chameleon、Amiibolink；Read EMV / 125kHz / NDEF / SRIX / MIF key | `src/core/menu_items/RFIDMenu.cpp:17-80`；`src/core/settings.cpp:788+`；`platformio.ini:247-248,282-289` |
| Bruce | Infrared | 基于 `IRremoteESP8266`（lib_deps）；NEC 等协议在受限环境有 `DECODE_*/SEND_*` 开关，**cardputer 环境未设 `-D_IR_ENABLE_DEFAULT_=false`** → 库默认协议集；具体启用清单未从编译产物枚举 | `platformio.ini:277,257-272`；`IRMenu.cpp:17` |
| Bruce | NRF24 / LoRa / FM / GPS / Ethernet | RF24 1.4.11、LoRa（RadioLib）、Si4713 FM、TinyGPSPlus、W5500 以太网 | `platformio.ini:243,299,302,296,282`；对应 `menu_items/*.cpp` |
| Bruce | Wi-Fi / BLE | ESP32-S3 原生；Wi-Fi 含 Evil Portal/WiFite/SSID Spam/Responder/Wireguard；BLE 含 Spam/Sniffer/Keyboard | `WifiMenu.cpp:55+`（45 双语标签）、`BleMenu.cpp` |

**关键硬件差异（与 FACTBASE-硬件篇交叉）**：U219 Cap 上的 **CC1101 + ST25R3916** 在 Bruce 线上有明确 pin 定义（`m5stack-cardputer.ini:92-98`，CS=5 / GDO0=15 / SW0=13 / NFC_CS=6 / NFC_IRQ=4）；而 **Flipper 移植线的 NFC 走 PN532**，ST25R3916 在该线的驱动状态【尚未验证】（GAP-07）。两线不可互换事实。

---

## 4. 真实操作路径与提示文本（源码字符串）

| 固件 | 操作路径（源码依据） | 正常 / 报错提示文本（源码原文） | 证据 |
|---|---|---|---|
| Flipper | 主菜单 → `Sub-GHz` → `Read` / `Read RAW` / `Playlist` / `Jammer` / `Bruteforce` / `Saved` / `Add Manually` / `Add Manually [Advanced]` / `Frequency Analyzer` / `Radio Settings` | `NFC Not Available`（`nfc_app.c:466`）、`RFID Unavailable`（`lfrfid.c:203`）、`WiFi Unavailable`（`wlan_app.c:391`）、`NRF24 Not Available`（`nrf24_app.c:151`）；四串均在 `zh_dict.c:565/571/713/944` 命中 → 双语显示，但未实机验 | 【源码】`applications/main/subghz/scenes/subghz_scene_start.c:18-69` |
| Flipper | 主菜单 → `Infrared` → `Universal Remotes` / `Learn New Remote` / `Saved Remotes` / `GPIO Settings`（debug 开启另有 `Learn New Remote RAW`、`Debug RX`） | 同上双语机制 | 【源码】`infrared_scene_start.c:22-59` |
| Flipper | 主菜单 → `WiFi` → `Select Wifi`（未连）/ `<SSID> Attack` + `Switch Wifi` + `Disconnect`（已连）→ `Capture Handshake` / `Deauth` / `Sniffer` / `Packet Capture` / `SSID Spam` | `WiFi Unavailable` | 【源码】`wlan_app/scenes/scene_main.c:34-70` |
| Flipper | 主菜单 → `NRF 2.4GHz` → `Spectrum Analyzer` / `Jammer` / `MouseJacker` | `NRF24 Not Available` / `NRF24 not found` | 【源码】`nrf24/scenes/scene_menu.c:17-30` |
| Bruce | 主菜单 → `RF（射频）` → `Scan/copy（扫描/复制）` / `Spectrum（频谱）` / `Jammer（干扰器）` … → `Config（设置）` → `RF Frequency（射频频率）` | `CC1101 not found!`、`Invalid frequency`、`Wrong freq, set to 433.92` | 【源码】`RFMenu.cpp:17,48`；`src/modules/rf/*`（`displayError`）；`settings.cpp:765-785`；`rf_utils.cpp:282-285` |
| Bruce | 主菜单 → `RFID（射频识别）` → `Read tag（读取标签）` / `Read 125kHz` / `Read EMV` / `Chameleon` … | `RFID module not found!`、`PN532 not found!`、`Chameleon not found`、`Amiibolink not found`、`Failed reading. Tag not found` | 【源码】`RFIDMenu.cpp:17-80`；`src/modules/rfid/*` |
| Bruce | 主菜单 → `IR（红外）` → `TV-B-Gone` / `Custom IR` / `IR Read` / `IR Jammer` → `Config（设置）` | 模块内直接字符串，未逐项枚举 | 【源码】`IRMenu.cpp:17,38` |
| Bruce | 主菜单 → `WiFi（无线网络）` → `Connect to Wifi` / `Start WiFi AP` / `Wifi Atks` → … | `Failed to get netif handle（获取网络接口句柄失败）` | 【源码】`WifiMenu.cpp:55+` |

> 提示文本均为源码字面量；**未做真机截图核对**（GAP-11）。

---

## 5. 关键缺口 / 未验证清单（13 项）

| ID | 缺口 | 级别 |
|---|---|---|
| GAP-01 | Flipper v2.0.0：`flash=false`、`functional=false`，未刷机、无真机功能回归 | 【日志】043/042 |
| GAP-02 | Bruce v1.1.0：同上，`flash=false`、`functional=false` | 【日志】043/042 |
| GAP-03 | Flipper 顶层 7 个标签（`Sub-GHz`、`125 kHz RFID`、`NFC`、`NRF 2.4GHz`、`WiFi`、`Bad USB`、`[GPIO] RGB LED`）未在 `zh_dict.c` 精确命中；真机是否只显英文未验 | 【源码】+【尚未验证】 |
| GAP-04 | Bruce 顶层 `getName()` 英文逻辑标识与 `disabledMenus`/串口命令的绑定未实机验证 | 【源码】+【尚未验证】 |
| GAP-05 | Bruce `ConnectMenu.cpp` 有实现但未进 `_menuItems`，顶层可达路径未定位 | 【源码】 |
| GAP-06 | 当前源码树与两份冻结固件的字节级同一性未证实（Bruce `.pio` SHA≠v1.1.0；Flipper 工作树有未提交改动） | 【实测】+【尚未验证】 |
| GAP-07 | Flipper NFC 后端为 PN532，非 U219 板载 ST25R3916；该芯片在 Flipper 线驱动状态未定位 | 【源码】+【尚未验证】 |
| GAP-08 | Flipper GPIO 的 USB-UART bridge 未移植（源码注释自述）→ 已知功能缺失 | 【源码】 |
| GAP-09 | Flipper 危险频段依赖 SD 卡开关文件，实际生效与频段合规未验 | 【源码】+【尚未验证】 |
| GAP-10 | Bruce IR 具体启用协议清单未从编译产物枚举（cardputer 未限制库默认） | 【源码】+【尚未验证】 |
| GAP-11 | Marquee 滚动 / CJK 字体行高、下划线、长中文截断的真机观感未验证；Bruce 仍有大量直 `tft.print` 未接 smart 入口 | 【日志】+【尚未验证】 |
| GAP-12 | 7 个来源未定位 `v1.17-zh-*` 变体已隔离，与两条线关系未定位，**不得作为事实依据** | 【日志】043 |
| GAP-13 | Flipper `Apps` 二级 22 项的"命中/未命中"仅由源码静态比对得出（6 命中 / 16 未命中），译名质量与真机显示未逐条核对 | 【源码】+【尚未验证】 |

### 明确不写的结论（证据纪律）

- 不写"已验证可用""已支持 433/868/915 真机收发""NFC 可读写 MIFARE"——源码有实现 ≠ 功能可用。
- 不把 Bruce 顶层 `getName()` 的英文当成"未汉化"，也不把 `zhDispName()` 的显示名当成"逻辑标识已改"。
- 不引用 8/7 个 v1.17-zh 变体作为任何功能事实依据；不引用修复前的 `Cardputer-ADV_Pinout.txt` 旧引脚值。
- 未定位的项写"未定位"，不填 0、不填估值。

---

## 6. 汇总口径（供机器校验）

- **Flipper v2.0.0**：顶层主菜单 **12** 项（10 个可独立启动功能 App + `Apps` 容器 + `Settings` 容器）；`Apps` 二级 22 项；`Settings` 二级 8 项；可独立启动 App 合计 **32**（10+22）。
- **Bruce v1.1.0**：顶层主菜单 **16** 项（全部为可进入功能模块）；`ConnectMenu` 另有实现但未注册顶层。
- 关键缺口：**13** 项。
- 源码确认但实机未验证的功能模块（两线全部）：Flipper 的 Sub-GHz / NFC / 125 kHz RFID / Infrared / Wi-Fi / BLE / NRF 2.4GHz / GPIO / Bad USB / Clock / 22 个 Apps 插件；Bruce 的 WiFi / BLE / RF / NRF24 / LoRa / FM / IR / Ethernet / GPS / RFID / Files / JS Interpreter / Clock / Others / Wire Tools / Config（16 项全部）。
- 唯一"已验证（限软件侧）"的事实：两份冻结固件的 SHA/大小、菜单与功能源码结构、双语映射逻辑、字体字节进入 v1.1.0 二进制。
