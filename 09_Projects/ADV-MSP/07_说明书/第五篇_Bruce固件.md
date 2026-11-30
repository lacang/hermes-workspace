---
permalink: vault/09-projects/adv-msp/07-说明书/第五篇-第二套固件-Bruce
title: 第五篇 第二套固件——Bruce v1.1.0
type: note
---

# 第五篇 第二套固件——Bruce v1.1.0

> **诚实声明**：本篇描述的是 Bruce v1.1.0 字体接入版（冻结产物 `Bruce-U219-CardputerADV-ZH-v1.1.0.bin`，SHA256 `0e4726c2…4370a6`，5,367,808 B）【实测：SHA256 与大小，来源：FACTBASE-固件篇 §0；043 冻结令】。
>
> 它的验收状态同样是 **flash=false、functional=false——未刷机、未做真机功能验收**（GAP-02）。本篇所有菜单、功能、字体机制均为当前源码树的事实，不是真机结果。源码树（`/opt/data/cache/scratch/advmsp/repos/bruce/firmware-main`，无 `.git`）与冻结二进制的字节级同一性未证实：当前 `.pio/build/m5stack-cardputer/firmware.bin` 的 SHA 为 `126ce3b7…`（app-only 4,500,976 B），与 v1.1.0 合并包不同；041 报告记录 v1.1.0 由该树编译属【日志】，GAP-06【尚未确认】。
>
> 证据档位沿用全书四档：【已验证】/【源码确认·未实机验证】/【根据官方资料推断】/【尚未确认】。

---

## 第十四章 固件介绍与设计理念：和 Flipper 走两条路

### 本章要回答的问题

- Bruce 是什么？它和 Flipper 移植版的设计目标有什么不同？
- 为什么 Bruce 的菜单里会出现 Wi-Fi 攻击、BadUSB、线缆工具这些"不像无线电"的东西？
- 源码里有这个菜单，是不是就等于这台设备支持这个功能？

### 学习目标

读完你能说清 Bruce 的设计血统、它与 Flipper 的根本差异，以及"编译进菜单 ≠ 设备具备硬件"这一核心判断原则。

### 14.1 Bruce 是谁：一个"大而全"的多功能固件

Bruce 是 BruceDevices 组织维护的开源固件，官方仓库为 https://github.com/BruceDevices/firmware（注意：官方组织是 BruceDevices，`pr3y/bruce_old` 是历史仓库）【根据官方资料推断+实测链接，来源：图像篇 A20；FACTBASE-资料图片篇 §1.1】。它以"功能覆盖面广"著称——把 Wi-Fi、BLE、射频、红外、以太网、GPS、脚本解释器等大量工具集成在一个固件里【源码确认，来源：FACTBASE-固件篇 §2；项目内 040/041 报告】。

【图：BruceDevices/firmware 官方仓库页面｜BruceDevices｜https://github.com/BruceDevices/firmware｜设计来源，对应本章 14.1｜授权状态：未获取书面授权，仅标注来源与出处】

### 14.2 与 Flipper 的路线差异

两套固件代表了两种设计哲学【根据官方资料推断+源码确认，来源：FACTBASE-固件篇 §1、§2；全书契约 §1.3】：

- **Flipper 移植版**： inherits Flipper Zero 的"场景式应用 + 全局双语贴纸"范式，界面优雅、双语靠底层统一机制；12 个顶层项，其中无线电功能分散在 Apps 外部应用里。
- **Bruce**：采用"顶层 16 个大模块 + 硬编码双语标签"的平铺结构，功能覆盖面极广；双语是逐条改显示字符串 + 接入 CJK 字库实现的，没有 i18n 语言包。

一个直观对比：Flipper 的双语是"一层贴纸覆盖全局"（见第四篇第九章）；Bruce 的双语是"逐条替换字面量"，据 040 报告统计，二级与内部菜单共 283 处替换（Config 89、WiFi 49、RFID 19、RF 19 等），顶层新增 17 项 `zhDispName()` 显示映射【日志，来源：FACTBASE-固件篇 §2.3；040 报告】。

### 14.3 核心判断原则：编译进菜单 ≠ 设备有硬件

Bruce 的 board 环境 `boards/m5stack-cardputer/m5stack-cardputer.ini` 继承 `env.build_flags`（**不是** `env_light`），所以 `LITE_VERSION` 未定义，于是 `#if !defined(LITE_VERSION)` 下的 **LoRa / FM / Ethernet / Wire Tools / JS Interpreter 全部被编进固件**【源码确认，来源：FACTBASE-固件篇 §2.1，main_menu.cpp:31-56；m5stack-cardputer.ini】。

**但"编进固件"只说明软件代码在，不说明这台设备有对应的芯片**。本机确认的硬件集合是 Cardputer-ADV 主机 + U219（CC1101 + ST25R3916）+ 外接 U002（红外）。NRF24、LoRa、Si4713 FM、W5500 以太网、GPS 这些模块所需的芯片都**不在**这个集合里，需要外接模块才能工作【根据官方资料推断 + 源码确认，来源：第三篇硬件基线；FACTBASE-固件篇 §3】。这是第五篇最需要读者记住的一条：后面每讲一个模块，都要问一句"硬件在不在本机上"。

### 14.4 两套固件的取舍对照

把本篇与第四篇并排看，两套固件的设计取舍更加清楚【根据官方资料推断+源码确认，来源：FACTBASE-固件篇 §1、§2；040/041 报告】：

| 维度 | Flipper 移植版 v2.0.0 | Bruce v1.1.0 |
|---|---|---|
| 双语机制 | 底层 `zh_lookup` 全局"翻译贴纸"，命中才显中文 | 源码逐条硬编码 `English（中文）`，无 i18n |
| 中文覆盖 | 1364 条词条表；顶层 7 项未命中显英文 | 283 处二级/内部替换 + 17 项顶层显示映射 |
| 顶层结构 | 12 项（10 App + 2 容器），Apps 二级 22、Settings 二级 8 | 16 项平铺大模块 |
| 功能覆盖 | 偏"无线电工具 + Flipper 应用生态" | 偏"大而全"，含 Wi-Fi 攻击、线缆工具、脚本 |
| 硬件映射 | NFC 走 PN532/ChameleonUltra（非板载 ST25R） | RFID 有板载 ST25R-SPI/I2C 路径 |
| 验证状态 | flash=false、functional=false | flash=false、functional=false |

这张表不是"谁优谁劣"的评判——两套固件服务于不同设计目标，第六篇会专门做不带价值判断的功能对照。这里只想强调一点：**它们的硬件映射结论不能互换**，例如"Flipper 的 NFC 用板载 ST25R"这种说法放到第四篇就是错的，"Bruce 的 NFC 走 PN532"放到本篇也以偏概全【源码确认+尚未确认 GAP-07】。

### 14.5 章末小结与延伸阅读

本章确立了 Bruce"大而全、硬编码双语、模块编译范围宽"的画像，并立下"编译进菜单 ≠ 设备支持"的判断原则。下一章讲它最独特的技术点——CJK 字体是如何真正进入固件的。

**延伸阅读**：BruceDevices/firmware https://github.com/BruceDevices/firmware；项目内 040/041 汉化与字体报告；FACTBASE-固件篇 §2。

---

## 第十五章 主界面与 CJK 字体机制：中文是怎么显示出来的

### 本章要回答的问题

- Bruce 没有 i18n 语言包，中文是怎么来的？
- "CJK GFXfont 字体接入"具体做了什么？凭什么说 v1.1.0 真的把字库编进去了？

### 学习目标

读完你能解释硬编码双语 + CJK 字库 + smart 绘制入口的组合，并说出 v1.1.0 与 v1.0.0 在字体上的可核查差异。

### 15.1 直觉：先把字翻译成英文（中文），再给屏幕装一套中文字体

Bruce 的汉化走两步：第一步，把源码里的英文显示字符串逐条改成 `English（中文）` 这样的硬编码字面量（没有语言包、没有运行时翻译函数）；第二步，给屏幕装一套能画出汉字的点阵字体，否则括号里的中文会显示成方框或乱码【日志+源码确认，来源：FACTBASE-固件篇 §2.3；040/041 报告】。

### 15.2 字库接入的可核查证据

据 041 报告【日志+源码确认，来源：FACTBASE-固件篇 §2.3；041 报告】，v1.1.0 把 `include/ZhBilingual16.h`（CJK GFXfont，9,681 B 位图）通过 `src/core/zh_font.cpp:74` 的 `setFreeFont(&Zh16Font)` 真正链接进固件；`display.cpp` 的 265/279/300/305/1142/1205/1248/1288 行使用 smart 绘制入口。board flag `-DLOAD_GFXFF=1`（m5stack-cardputer.ini）启用了 FreeFont 路径【源码确认】。

**二进制层面的旁证**：静态字节比对显示，v1.1.0 在偏移 265,232 处有 32 字节唯一签名，v1.0.0 未检出——这说明字库确实进了 v1.1.0 二进制，而不只是源码里有【实测（字节比对），来源：FACTBASE-固件篇 §2.3；041 报告】。

### 15.3 尚未确认的观感与覆盖缺口

必须如实标注【尚未确认】：字形清晰度、行高/下划线/换行的真机观感没有验证（GAP-11）；而且 041 自述仍有大量模块内部直接使用 `tft.print`，没有逐一接入 smart 绘制入口——这意味着**部分界面文字可能仍是英文或乱码**，不能因为"字库进二进制了"就宣称"全界面中文完美"【日志+尚未确认，来源：FACTBASE-固件篇 §2.3；GAP-11】。

### 15.4 从源码到屏幕：一段硬编码字符串的路径

为了把"硬编码双语 + 字库"这套机制讲透，我们追踪一段假想的字符串会怎样走到屏幕【源码确认+根据官方资料推断，来源：FACTBASE-固件篇 §2.3；040/041 报告；main_menu.cpp:9-27】：

顶层某模块在 `main_menu.cpp` 里通过 `getName()` 返回英文标识（如 `RFID`）。当菜单渲染时，`zhDispName()` 把它映射成显示名 `RFID（射频识别）`——注意这个中文是**写死在源码里的字面量**，不是运行时查表翻译。二级菜单的 `options` 数组里同样写着 `Read tag（读取标签）` 这样的整串【源码确认】。然后绘制进入 `display.cpp` 的 smart 入口，由 FreeFont 路径（`-DLOAD_GFXFF=1`）调用 `Zh16Font` 这个 GFXfont 的点阵数据，把「射频识别」「读取标签」这些汉字画出来【源码确认】。

这条链路解释了三件事：① 为什么 Bruce 的中文是"逐条"的——因为每条都是手写的字面量，改一处只影响一处；② 为什么字库必须真正链进二进制——没有点阵数据，汉字画不出来；③ 为什么"字库进了 v1.1.0"仍不等于"全界面中文"——041 自述仍有大量模块直接 `tft.print` 绕过 smart 入口，那些地方可能仍是英文或乱码【日志+尚未确认，GAP-11】。

对照第四篇的 Flipper：那里是在 `canvas` 绘制层统一查表，一个机制覆盖全局；Bruce 则把工作分摊到"每条字符串 + 每个绘制入口"上。两种做法没有绝对高下，但证据状态不同——Flipper 的未命中靠字符串对齐判断，Bruce 的覆盖缺口靠是否接入 smart 入口判断【根据官方资料推断】。

### 15.5 知识卡片、章末小结与延伸阅读

**知识卡片——Bruce 双语/字体链路**：硬编码 `English（中文）` 字面量（283 处二级/内部替换 + 17 项顶层 zhDispName）→ `ZhBilingual16.h` CJK GFXfont（9,681 B）→ `zh_font.cpp:74 setFreeFont(&Zh16Font)` → `display.cpp` smart 绘制入口（`-DLOAD_GFXFF=1`）。字库进二进制：【实测】；真机观感：【尚未确认】GAP-11。

**章末小结**：Bruce 用"逐条硬编码 + 字库"实现中文，与 Flipper 的"全局贴纸"形成对照。下一章列出 16 个顶层模块的中英对照，这是操作 Bruce 的地图。

**延伸阅读**：src/core/zh_font.cpp、display.cpp（项目源码）；项目内 041 字体报告。

---

## 第十六章 菜单结构：16 个顶层模块（中英对照）

### 本章要回答的问题

- Bruce 的主菜单有几项？每项叫什么？
- 为什么菜单里显示的中文名和代码里的英文标识不一样？

### 学习目标

读完你能列出 16 个顶层模块的中英对照，并理解 `getName()`（逻辑标识）与 `zhDispName()`（显示名）的区别。

### 16.1 顶层 16 项

来源【源码确认】：`src/core/main_menu.cpp:31-56`（条件编译项按 cardputer 环境展开）、`src/core/menu_items/*.h:8`（`MenuItemInterface(" getName ")`）、`main_menu.cpp:9-27`（`zhDispName()` 显示映射）、`:103-108`（`getName()` → `zhDispName()`）。

| # | `getName()` 逻辑标识（不改） | `zhDispName()` 显示名 | 用途 |
|---|---|---|---|
| 1 | `WiFi` | WiFi（无线网络） | 连接/AP/攻击/WiFite/反向 Shell |
| 2 | `BLE` | BLE（低功耗蓝牙） | 扫描/Spam/键盘/Sniffer/iBeacon |
| 3 | `RF` | RF（射频） | CC1101/单脚 RF 收发、频谱、ProtoPirate |
| 4 | `NRF24` | NRF24（2.4G无线模块） | 2.4G 频谱/Jammer/MouseJack |
| 5 | `LoRa` | LoRa（远距离无线电） | LoRa Chat/改频/改用户名 |
| 6 | `FM` | FM（调频） | FM 广播/频谱/Hijack TA |
| 7 | `IR` | IR（红外） | 红外收发/TV-B-Gone/Jammer |
| 8 | `Ethernet` | Ethernet（以太网） | W5500 主机扫描/DHCP 耗尽/MAC 泛洪 |
| 9 | `GPS` | GPS（全球定位系统） | Wardriving/GPS Tracker |
| 10 | `RFID` | RFID（射频识别） | PN532/ST25R3916/125kHz/EMV/NDEF |
| 11 | `Files` | Files（文件） | SD/LittleFS/WebUI/Connect/大容量存储 |
| 12 | `JS Interpreter` | JS Interpreter（脚本解释器） | 加载 JS 脚本 |
| 13 | `Clock` | Clock（时钟） | 时钟/计时器 |
| 14 | `Others` | Others（其他） | BadUSB/HID/iButton/QR/麦克风 |
| 15 | `Wire Tools` | Wire Tools（线缆工具） | UART/I2C/SPI/JTAG/万用表/逻辑分析仪 |
| 16 | `Config` | Config（设置） | 显示/LED/音频/系统/引脚设置 |

【图：Bruce 固件真机菜单照片（版本未知）｜项目本地真机照片（非下载）｜见 FACTBASE-资料图片篇 §5 本地截图登记｜本地 14 张卡机菜单照片含多套界面，对应本章 16.1｜版本提示：本地图未显示 v1.0.0/v1.1.0，无法归属；仅作菜单形态示意，不作新版截图使用】

### 16.2 逻辑标识与显示名的分工

**重要区分**【日志+源码确认，来源：FACTBASE-固件篇 §2.1 注；040 §3.1；main_menu.cpp:9-27,103-108】：

- `getName()` 返回的英文逻辑标识**保持不变**，因为它是 `disabledMenus`（隐藏应用）和串口命令 `appname.equalsIgnoreCase()` 的键；
- `zhDispName()` 只改可见标签。

所以不要把顶层 `getName()` 的英文误读成"未汉化"，也不要把 `zhDispName()` 的中文显示名误读成"逻辑标识已改"。这是两套不同的字符串，各司其职。

另有一个未注册项：`ConnectMenu.cpp` 存在（`ConnectMenu.h:8 = "Connect"`），但**没有注册进 `_menuItems`，顶层不可直达**；`FileMenu` 内有 `Connect（连接）`选项，实际入口关系尚未验证（GAP-05）【源码确认+尚未确认】。

### 16.3 章末小结与延伸阅读

本章给出了 16 项顶层菜单的地图，并讲清了逻辑标识与显示名的分工。下一章逐模块介绍功能，并在每个模块后紧跟"当前硬件是否支持"的判断。

**延伸阅读**：src/core/main_menu.cpp、src/core/menu_items/*.h（项目源码）；项目内 040 报告。

---

## 第十七章 逐模块介绍：真实存在的模块与它们的二级菜单

### 本章要回答的问题

- 每个模块的二级菜单里到底有什么？
- 哪些是源码里真实存在的字符串，哪些只是我的想象？

### 学习目标

读完你能逐模块说出 Bruce 二级菜单的真实标签（中英对照），并确认它们都是源码事实而非推测。

### 17.0 约定

以下二级菜单标签摘自 `src/core/menu_items/*.cpp` 的 `options` 数组，均为硬编码双语【源码确认·未实机验证，来源：FACTBASE-固件篇 §2.2】。它们**只是源码字符串**，未做真机截图核对（GAP-11）。

### 17.1 RF（射频，第 3 项）

二级：`Scan/copy（扫描/复制）`、`ProtoPirate（ProtoPirate（协议 pirates））`、`Record RAW（原始录制）`、`Custom SubGhz（自定义SubGhz）`、`Spectrum（频谱）`、`RSSI Spectrum（RSSI频谱）`、`SquareWave Spec（方波频谱）`、`Spectogram（频谱图）`、`Listen（监听）`、`Bruteforce（暴力破解）`、`Jammer（干扰器）`、`Config（设置）`。标题 `Radio Frequency（射频）` 后按探测显示 `(CC1101)` 或 ` Tx:/Rx:`【源码确认·未实机验证，来源：RFMenu.cpp:17,48】。

### 17.2 RFID（射频识别，第 10 项）

二级：`Read tag（读取标签）`、`Read EMV`、`Read 125kHz`、`Scan tags`、`Load file`、`Erase data`、`Emulate NDEF`、`Write NDEF`、`Amiibolink`、`Chameleon`、`PN532 BLE`、`PN532 UART`、`SRIX Tool`、`Add MIF Key`。标题后缀按探测显示 `(PN532-G33)/(PN532-G36)/(PN532-I2C)/(PN532-SPI)/(ST25R-SPI)/(ST25R-I2C)`【源码确认·未实机验证，来源：RFIDMenu.cpp:17-80】。

### 17.3 IR（红外，第 7 项）

二级：`TV-B-Gone`、`Custom IR`、`IR Read`、`IR Jammer`、`Config`；配置项 `Ir TX Pin`、`Ir RX Pin`、`Ir TX Repeats`【源码确认·未实机验证，来源：IRMenu.cpp:17,38】。IR 基于 `IRremoteESP8266`（lib_deps），cardputer 环境**未设** `-D_IR_ENABLE_DEFAULT_=false`，因此走库的默认协议集；具体启用清单未从编译产物枚举（GAP-10）【源码确认+尚未确认，来源：FACTBASE-固件篇 §3；platformio.ini:257-277】。

### 17.4 WiFi（第 1 项）与 BLE（第 2 项）

- **WiFi**：`Connect to Wifi`、`Start WiFi AP`、`Turn Off WiFi`、`AP info`、`Wifi Atks`（内含 `Evil Portal`、`NetCut`、`ReverseShell`、`Listen TCP`、`Client TCP`、`SOCKS4 Proxy`、`TelNET`、`SSH`、`Sniffer`、`Channel Analyzer`、`Dual Band Analyzer`、`Jam Detect`、`SDR`、`Scan Hosts`、`Wireguard`、`Responder`、`Brucegotchi`、`WiFite`、`WiFi Pass Recovery`）等 45 个双语标签【源码确认·未实机验证，来源：WifiMenu.cpp:55+】。
- **BLE**：`Disconnect`、`Media Cmds`、`BLE Scan`、`iBeacon`、`Bad BLE`、`BLE Keyboard`、`BLE Spam`、`BLE Suite`、`Ninebot`、`Presenter mode`、`BLE Sniffer`；主入口 `Spam`/`Walk` 在 `ble_spam` 子模块【源码确认·未实机验证，来源：BleMenu.cpp】。

### 17.5 其他模块速览

- **NRF24（第 4 项）**：`Information`、`Spectrum`、`MouseJack`、`NRF Jammer`、`Config pins`【源码确认·未实机验证】。
- **LoRa（第 5 项）**：`Chat`、`Change username`、`Change Frequency`【源码确认·未实机验证】。
- **FM（第 6 项）**：`Brdcast std/rsvd/stop`、`FM Spectrum`、`Hijack TA`【源码确认·未实机验证】。
- **GPS（第 9 项）**：`Wardriving`、`GPS Tracker`、`Scan WiFi Networks`、`Scan BLE Devices`、`Scan Both`、`Baudrate`、`GPS Config`【源码确认·未实机验证】。
- **Ethernet（第 8 项）**：`Scan Hosts`、`DHCP Starvation`、`MAC Flooding`；未插模块报 `W5500 not found（未找到W5500）`【源码确认·未实机验证，来源：EthernetMenu.cpp】。
- **Wire Tools（第 15 项）**：`UART Terminal`、`I2C Bus`、`SPI Bus`、`JTAG Scanner`、`Multimeter`、`Logic Analyzer`【源码确认·未实机验证，来源：WireToolsMenu.cpp】。

### 17.6 真实操作路径（源码还原）

把第十六、十七章的菜单串成路径，就是 Bruce 的源码级操作地图【源码确认·未实机验证，来源：FACTBASE-固件篇 §4；未做真机截图核对，GAP-11】：

- **RF（射频）**：主菜单 → `RF（射频）` → `Scan/copy（扫描/复制）` / `Spectrum（频谱）` / `Jammer（干扰器）` … → `Config（设置）` → `RF Frequency（射频频率）`。可输入 280–928MHz（这是 Bruce 输入框的校验范围；CC1101 实际枚举频点集中在 300–928 MHz，见第一篇第 5 章），非法值报 `Invalid frequency`；频率越界会被改回 `Wrong freq, set to 433.92`【源码确认·未实机验证，来源：RFMenu.cpp:17,48；settings.cpp:765-785；rf_utils.cpp:282-285】。
- **RFID**：主菜单 → `RFID（射频识别）` → `Read tag（读取标签）` / `Read 125kHz` / `Read EMV` / `Chameleon` … 探测不到对应芯片时报 `RFID module not found!` 或 `PN532 not found!`【源码确认·未实机验证，来源：RFIDMenu.cpp:17-80】。
- **IR**：主菜单 → `IR（红外）` → `TV-B-Gone` / `Custom IR` / `IR Read` / `IR Jammer` → `Config（设置）`；配置里可改 `Ir TX Pin`、`Ir RX Pin`、`Ir TX Repeats`【源码确认·未实机验证，来源：IRMenu.cpp:17,38】。
- **WiFi**：主菜单 → `WiFi（无线网络）` → `Connect to Wifi` / `Start WiFi AP` / `Wifi Atks` → …；网络接口异常时报 `Failed to get netif handle（获取网络接口句柄失败）`【源码确认·未实机验证，来源：WifiMenu.cpp:55+】。

请把这些路径当成"源码地图"而非"使用说明书"：它们告诉你代码里有哪些入口、报错字符串长什么样，但没有任何一条有本项目真机截图或录屏佐证【尚未确认】。

### 17.7 常见报错文本（源码字面量）

来源【源码确认·未实机验证，来源：FACTBASE-固件篇 §4；未做真机截图核对 GAP-11】：

- RF：`CC1101 not found!`、`Invalid frequency`、`Wrong freq, set to 433.92`
- RFID：`RFID module not found!`、`PN532 not found!`、`Chameleon not found`、`Amiibolink not found`、`Failed reading. Tag not found`
- WiFi：`Failed to get netif handle（获取网络接口句柄失败）`
- Ethernet：`W5500 not found（未找到W5500）`

### 17.8 章末小结与延伸阅读

本章把所有真实存在的二级菜单字符串摆出来，供读者建立"操作地图"。要再次强调：这些是源码字面量，没有真机截图核对。下一章逐模块判断"当前硬件是否支持"，把软件清单和硬件现实对齐。

**延伸阅读**：src/core/menu_items/*.cpp（项目源码）；FACTBASE-固件篇 §2.2、§4。

---

## 第十八章 每个模块，当前硬件是否支持

### 本章要回答的问题

- 这 16 个模块里，哪些在本机上真有硬件基础？哪些需要外接模块？
- 为什么我不能因为"菜单里有 LoRa"就以为这台机器能玩 LoRa？

### 学习目标

读完你能对每个模块给出"硬件在/需外接/不适用"的判断，并说明依据与证据档位。

### 18.1 判断方法

判断分两层：① **源码层**——模块是否在菜单里（见第十六、十七章，均为【源码确认·未实机验证】）；② **硬件层**——本机是否具备对应芯片。硬件层依据来自第三篇的设备事实基线：Cardputer-ADV（ESP32-S3 + Wi-Fi/BLE）、U219（CC1101 + ST25R3916）、外接 U002（红外）【源码确认+官方资料推断】。

### 18.2 逐模块硬件支持判断

| 模块 | 源码存在 | 本机硬件支持？ | 说明与证据 |
|---|---|---|---|
| WiFi | 是 | **有**（ESP32-S3 内置 Wi-Fi） | 能力声明存在，未专项验证【源码确认；manifest wifi=true】 |
| BLE | 是 | **有**（ESP32-S3 内置 BLE） | 同上【源码确认；manifest ble=true】 |
| RF | 是 | **有**（U219 CC1101：CS5/GDO0 15/SW0 13，SPI3） | 源码有明确 pin 定义（m5stack-cardputer.ini:92-98）；真机收发未验【源码确认·未实机验证】 |
| RFID | 是 | **部分**：板载 ST25R3916（CS6/IRQ4）有路径；125kHz/PN532 需外接 | 后缀 `(ST25R-SPI)/(ST25R-I2C)` 对应板载；`(PN532-*)` 需外接【源码确认+官方资料推断】 |
| IR | 是 | **有**（外接 U002 TX2/RX1；板载 LED TX44） | 两套发射端，源码确认未实机验证【源码确认·未实机验证】 |
| NRF24 | 是 | **需外接**（nRF24L01+ 不在本机硬件集） | 无外接模块则报 `NRF24 not found` 一类【源码确认+根据官方资料推断】 |
| LoRa | 是 | **需外接**（LoRa 模块/RadioLib，不在本机） | 虽编进固件，硬件不支持【源码确认+根据官方资料推断】 |
| FM | 是 | **需外接**（Si4713 FM 芯片，不在本机） | 同上【源码确认+根据官方资料推断】 |
| Ethernet | 是 | **需外接**（W5500，不在本机）；未插报 `W5500 not found（未找到W5500）` | 【源码确认·未实机验证】 |
| GPS | 是 | **需外接**（GPS 模块，不在本机） | 【源码确认+根据官方资料推断】 |
| Files | 是 | **有 SD 硬件**，但实际读取未验；曾见 `No databases found on SD card`（Flipper 线真机） | 【源码确认】+【尚未确认】 |
| JS Interpreter | 是 | **软件功能，无需专用硬件** | 加载 JS 脚本【源码确认·未实机验证】 |
| Clock | 是 | **软件功能** | 【源码确认·未实机验证】 |
| Others | 是 | **视子项**：BadUSB/HID 走 USB；麦克风用 ES8311（源码定义未实机） | 【源码确认·未实机验证】 |
| Wire Tools | 是 | **依赖 GPIO**：UART/I2C/SPI/JTAG 等；本机 GPIO 读写尚未确认 | 【源码确认】+【尚未确认，030:82】 |
| Config | 是 | **软件设置** | 【源码确认·未实机验证】 |

### 18.3 一张对照表：Flipper vs Bruce 的硬件落点

- **CC1101**：两线都有源码支持；Flipper 的 Sub-GHz 与 Bruce 的 RF 都落在 U219 板载 CC1101 上【源码确认】。
- **NFC**：Bruce 明确有 ST25R-SPI/I2C 路径（板载）；Flipper 走 PN532/ChameleonUltra（见第四篇第十二章）——**两线不可互换事实**【源码确认+尚未确认 GAP-07】。
- **红外**：两线都需区分外接 U002 与内部 LED TX44【源码确认·未实机验证】。
- **125kHz/NRF24/LoRa/FM/Ethernet/GPS**：两线凡涉及，都需要本机硬件集之外的模块【根据官方资料推断】。

### 18.4 章末小结与延伸阅读

本章把 16 个模块与硬件现实一一对齐：真正落在 U219 板载芯片上的主要是 RF（CC1101）、RFID 的 ST25R 路径与红外；Wi-Fi/BLE 靠 ESP32-S3；其余多为需外接模块的"软件在、硬件缺"。下一章专门立一条红线：不要把 Bruce 在其他硬件上的功能当成本设备功能。

**延伸阅读**：第三篇硬件基线；FACTBASE-硬件篇 §6 功能—硬件对应表；FACTBASE-固件篇 §3。

---

## 第十九章 不把 Bruce 在其他硬件上的功能当成本设备功能

### 本章要回答的问题

- 网上看到的 Bruce 演示（比如 LoRa 聊天、FM 广播、以太网攻击）是不是我这台机器也能做？
- 我该怎么判断一个 Bruce 功能是"本机可用"还是"别的硬件的演示"？

### 学习目标

读完你能建立"看硬件落点"的鉴别习惯，避免把社区里其他设备的演示误当成自己设备的能力。

### 19.1 三个常见误判来源

**误判一：把 Bruce 官方演示当成机型无关。** Bruce 是跨多款硬件的固件（不同板子配不同外设），网上很多演示用的是带 LoRA 模块、W5500、GPS 的其他开发板【根据官方资料推断，来源：A20 BruceDevices/firmware；FACTBASE-固件篇 §3 的 lib_deps 列表】。那些演示里的硬件，本机未必有。

**误判二：把"菜单存在"当成"功能可被使用"。** 第十八章已说明，LITE_VERSION 未定义使 LoRa/FM/Ethernet/Wire Tools/JS Interpreter 全被编进菜单，但这些模块对应的芯片不在本机硬件集里【源码确认+根据官方资料推断】。菜单在 ≠ 能用。

**误判三：把源码能力当成真机结果。** 本项目对 Bruce v1.1.0 的验收是 `flash=false`、`functional=false`，没有任何真机功能回归【日志，GAP-02】。因此即便某模块硬件具备（如 RF 落在 CC1101 上），也不能写成"已验证可用"。

### 19.2 一条可执行的鉴别流程

读到任何一条"Bruce 能做 X"的说法时，按顺序问三句【根据官方资料推断，本流程为本书方法论】：

1. **源码在不在？** 去对应 `menu_items/*.cpp` 看 `options` 有没有这项（第十六、十七章给了位置）。没有 → 说法不成立。
2. **硬件在不在？** 去第三篇/第十八章看这项是否需要本机硬件集之外的芯片。需要且没接 → 本机做不了。
3. **真机验没验？** 查验收状态。当前 `functional_verified = false` → 最多只能写"源码确认、未实机验证"。

这三问，正是全书证据纪律的缩影：**存在性、硬件对应性、验证状态，三者分开判**。

### 19.3 章末小结与延伸阅读

本章立下了"不跨设备套用功能"的红线。把它和第四篇的 NFC 后端澄清一起读，你会发现这本书反复训练的是同一种能力：把"软件说法"还原到"硬件事实"和"证据档位"上。

**延伸阅读**：A20 BruceDevices/firmware https://github.com/BruceDevices/firmware；FACTBASE-固件篇 §3、§5；附录法律安全章。

---

## 第二十章 全局标注：源码确认但实机未验证

### 本章要回答的问题

- Bruce v1.1.0 有没有任何功能被真机验过？
- 我应该怎么读这套固件的"功能清单"？

### 学习目标

读完你能准确说出 Bruce 的证据状态分布，并理解"截图不能证明版本"的约束在本篇同样适用。

### 20.1 功能证据状态清单

Bruce v1.1.0 的 **16 个顶层模块全部属于【源码确认·未实机验证】**（WiFi / BLE / RF / NRF24 / LoRa / FM / IR / Ethernet / GPS / RFID / Files / JS Interpreter / Clock / Others / Wire Tools / Config）【源码确认·未实机验证；GAP-02，来源：FACTBASE-固件篇 §6】。其中：

- **【实测】仅限软件侧**：冻结产物 SHA256/大小、菜单与功能源码结构、双语映射逻辑、CJK 字库字节进入 v1.1.0 二进制（偏移 265,232 的 32 字节签名）【实测，来源：FACTBASE-固件篇 §0、§2.3】。
- **【尚未确认】**：源码树与冻结二进制同一性（GAP-06）、ConnectMenu 顶层路径（GAP-05）、IR 具体启用协议清单（GAP-10）、Marquee/CJK 观感（GAP-11）、GPIO 读写（030:82）、7 个来源未定位的 v1.17-zh 变体（GAP-12，已隔离，**不得作为事实依据**）。
- **真机有限验证**：设备识别、烧录、启动、方向键高亮、部分中文显示（菜单/按钮无乱码）；这些不能推广到任何无线电功能的"可用"结论【实测（有限）+尚未确认，来源：FACTBASE-硬件篇 §7；全书契约 §1.4】。

### 20.2 截图诚实声明

本地 14 张 Cardputer-ADV 真机菜单照片中，**没有一张可确认为 v1.1.0 固件截图**；因此本篇只在"版本未知、不作新版截图"的标注下引用菜单照片，并把可确认版本的截图列为待补充项【尚未确认，来源：FACTBASE-资料图片篇 §5、§6】。

【图：待补充-Bruce v1.1.0 可确认版本的真机菜单截图。缺口：本地图未显示 v1.0.0/v1.1.0，无法归属（对应图片清单 P6）；建议在真机进入版本页重新截图，含版本号与日期】

### 20.3 读者如何自行验证 Bruce：四条边界

和第四篇一样，"项目未验收"不等于"读者不能自己试"，但 Bruce 的特殊之处在于模块多、外接依赖多，因此更要守住边界【根据官方资料推断，以下为本书方法论，不是项目实测结论】：

1. **先定位硬件落点**。想试 RF，先确认 U219 扣稳（CC1101 的 CS5/GDO0 15/SW0 13）；想试 RFID 的 ST25R 路径，先确认板载芯片的 CS6/IRQ4；想试 LoRa/FM/以太网/GPS，先问自己有没有把对应模块接上——没有外接硬件就别指望菜单项能出结果（第十八章）。
2. **再做只读观察**。优先尝试频谱、RSSI、扫描、读卡这类不发射的操作；`Jammer`（干扰器）、`Hijack TA`、`DHCP Starvation` 等发射或攻击类功能，只在自有设备、合规频段、授权范围内使用，详见附录法律安全章。
3. **看报错原文归因**。出现 `CC1101 not found!`、`RFID module not found!`、`W5500 not found（未找到W5500）` 时，按"硬件未接 / 驱动未通 / 引脚配置错 / 协议不匹配 / 信号源缺失 / 环境干扰"六类逐一排除（第九篇），不要一律归咎于固件。
4. **记录时带上证据档位**。看到菜单项 = "源码确认、本机可见"；看到读卡成功 = "本机实测读出某卡 UID，卡型与环境如下"；看到乱码 = "本机 CJK 观感问题，GAP-11 范畴"。不把任何一条写成"Bruce v1.1.0 已验证支持"。

这四条把第五篇的核心纪律落到了操作层：**存在性、硬件对应性、验证状态，三者分开判；现象与结论之间，永远隔着一层证据档位**【根据官方资料推断】。

### 20.4 第五篇小结与全书硬件固件层收束

第五篇到此结束。Bruce v1.1.0 是一套"16 顶层模块、硬编码双语 + CJK 字库、编译范围宽"的固件；真正落在 U219 板载芯片上的功能主要是 RF（CC1101）、RFID 的 ST25R 路径和红外，其余多为需外接模块或纯软件功能；全部停留在源码确认层，`functional_verified = false`。

至此，设备固件组负责的第三、四、五篇全部写完。回望这三篇，有一条主线贯穿始终：**从硬件事实基线出发，逐条核对源码，再诚实标注证据档位**。我们既不因为"源码里有"就宣称功能可用，也不因为"没真机验"就否认它的存在——这本书想教给读者的，正是这种在工程与科普之间保持精确的能力。接下来的双固件对照、实验与安全章节，将在此基础上展开。

**延伸阅读**：FACTBASE-固件篇.md 全文；043_冻结与验收报告；第六篇双固件功能对照；附录法律安全章。
