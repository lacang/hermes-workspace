---
permalink: vault/03-research/设备/adv-功能逐个深挖
title: ADV功能逐个深挖
type: note
---

# Cardputer ADV 功能逐个深挖

> 口径：沿用《ADV功能热力图与整合方案》的 **51 项**归一化功能，不另编。每项都回源码确认「有/无/做到哪一层」，行号可复查。
> 硬件基线：ESP32-S3FN8，8MB Flash，**无 PSRAM**，512KB SRAM，1.14" ST7789 240×135，TCA8418 键盘，ES8311，BMI270，microSD，**只有红外发射没有接收**（M5 官方 K132-ADV 规格页只写 "Infrared emitter"）。
> 取数时间：2026-11-22。

## 0. 先说结论

1. **“有菜单”和“有实现”差得很远。** 51 项里，Bruce 覆盖 33 项、Evil 覆盖 25 项（热力图矩阵口径）；Lewis 39 个菜单项背后是 65 个 .cpp，但其中 9 项（OKX、FX、GitHub、天气、ADS-B、卫星、天文、台风、地震）是纯网络客户端，断网只剩空白页。
2. **最值钱的能力几乎都在 Bruce 一家**：WiFi 攻击链、BLE spam、IR 解码学习、NRF24、125kHz、Sub-GHz、抓包落 pcap。其余固件是“消费端”，不是“工具端”。
3. **红外是唯一零外设就能做深的功能**，但 ADV 只焊了发射管，**接收要自己接一个 VS1838B**（约 ¥1）。所以“学习遥控”这类功能，刷了不改硬件就只能看界面。
4. **无 PSRAM 卡死的不是攻击功能，是“同时做两件事”**：TLS 握手 70KB、全屏 sprite 63.3KB、pcap 缓冲，三样一起要就要命。攻击类（deauth/beacon/spam）反而都很轻。
5. 第一版别拼功能数量。**通讯+信息+攻击**做 8 个做透，比 51 个能点开更有用。

## 1. 分类口径

按主人给的四类，共 51 项：

| 类 | 项数 | 含 |
|---|---:|---|
| A 管理类 | 12 | 文件、配网、设置、自检、OTA、商店、脚本、USB MSC、密码、Web 管理、硬件调试、串口 |
| B 攻击类（含信息侦查） | 15 | 红外、BadUSB、WiFi 扫描/去认证/握手/门户、BLE spam/扫描、NFC、Sub-GHz、NRF24、125kHz、频谱、端口扫描、无人机 |
| C 展示类 | 7 | 时钟、IMU、二维码、截图、BadApple、天文卫星、天气资讯 |
| D 应用类 | 17 | 聊天、LoRa、GPS、录音、SSH、AI、FM、编辑、蓝牙媒体、哈希、NES、小游戏、摩斯、米家、阅读、计算器、音乐 |

“通讯 / 信息 / 攻击”是横向标签，打在 B 类和 D 类的对应项上——这三类就是主人的重心。

---

## 2. A 管理类（12 项）

| 功能 | 硬件依赖 | 哪些固件有 | 基础版做到什么（行号） | 特色版做到什么（行号） | 我们的能力边界 | 优化方向 |
|---|---|---|---|---|---|---|
| 文件管理 SD | 纯软件 | Bruce / Launcher / Lewis / MicroHydra / GameStation / UltRemote | 列目录、删、改名、看文本：Lewis `src/globals.cpp:181`（"Files" APP_FILES） | WiFi 网页上传下载：Bruce `src/core/wifi/webInterface.cpp:127` `listFiles()`、`:585` `/listfiles` 路由；流式 PNG 截图直写 SD：Sparks `src/app_screenshot.cpp:29` | SD 走 SPI，和 CC1101/LoRa 共用总线（Plai `main/hal/board.h:22` 明写 "shared with SD card"），挂模块后不能同时高速读写 | 文件操作要异步+分块，别在一次 loop 里遍历大目录；挂载失败要能降级到内存盘 |
| 连接 WiFi / 配网 | 纯软件 | 全部 7 个 | 软键盘输密码连 AP：Lewis `src/globals.cpp:283`（SET_WIFI） | 手机网页配网（软 AP + 表单）：Sparks `src/app_web.cpp`（3970 行）；Bruce 同一套 `webInterface.cpp` | ESP32-S3 **只有 2.4GHz**，5G SSID 扫不到也连不上；配网时无法同时做攻击 | 配网页做"扫到即填"，别让用户在 56 键上敲 SSID |
| 设置/主题/电源 | 纯软件 | 全部 7 个 | 亮度、音量、休眠：Bruce / Sparks 设置页 | 15 项颗粒度设置 + 时区表：Lewis `src/globals.cpp:283-297`（含 PC MODE、GNSS Config、Debug bar、Format SD）、时区表 `:393-398` | 无 RTC 芯片，断电丢时间，只能开机 NTP | 设置项要能导出成 JSON 存 SD，重刷不用重配 |
| 系统信息 / 自检 | 纯软件 | Bruce / Sparks / Lewis / Plai | 电量、Flash、堆、版本 | I2C 总线扫描找模块：Sparks `src/app_i2c_scan.cpp`；Bruce 自检页把电池/堆/Flash/SD 一屏列完 | 无 PSRAM，`ESP.getFreeHeap()` 常态 70–140KB（Lewis `src/chat.cpp:1-20` 实测 heap=74524） | 自检要输出"建议做什么"（如"堆<40KB，建议关掉 XX"），不只是数字 |
| OTA / 分区管理 | 纯软件 | Launcher（Bruce 借它） | 无 | SD/网页刷 .bin、双分区回滚：`bmorcelli/Launcher` | 8MB Flash 分区表定死，OTA 分区约 3.5MB；自己加功能会挤爆 | 分区表一次定死，留 512KB SPIFFS 给配置和码库 |
| 应用商店 / 在线安装 | WiFi | Launcher / MicroHydra / Bruce | SD 里放 .mpy 直接跑：MicroHydra | 从 GitHub Release 拉清单安装：Launcher | 无 PSRAM，MicroPython 堆很小，装大库会 OOM | 只做"本地 SD 商店"，不联网拉清单——省 TLS |
| 脚本运行 | 纯软件 | Bruce（JS）/ UserDemo（MPY REPL）/ MicroHydra | REPL 敲一行跑一行：UserDemo `main/apps/app_repl` | Bruce 内置 mQuickJS 解释器跑 .js：`src/modules/bjs_interpreter/mqjs_stdlib.c` | 解释器本身就吃 30–60KB 堆，跑起来只剩几十 KB | 脚本只做"配置生成器"，不做业务逻辑 |
| USB 大容量存储 | USB 线 | Bruce / Launcher | 无 | USB MSC 把 SD 挂成 U 盘：Bruce `src/core/massStorage.cpp:29` `beginUsb()`、`:2` `SOC_USB_OTG_SUPPORTED` | **USB 外设只能选一种模式**，MSC 和 HID 不能同时；切模式要重启 | 进 MSC 前先卸载 SD 文件句柄，否则电脑看到空盘 |
| 密码 / 凭据管理 | 纯软件 | Bruce | 明文条目存 SD：Bruce `src/core/passwords.cpp` | 分组 + 搜索 | 无安全元件（无 ATECC），**存了就是明文**，谈不上安全 | 只存 WiFi 密码和 API key，且默认不落盘 |
| 无线文件传输 / Web 管理 | WiFi | Bruce / Launcher | 网页列文件：`webInterface.cpp:585` | 网页上传 + 在线删 + 直接改配置 | 手机和机器要在同一网段；AP 模式功耗高，电池掉得快 | 只开 60 秒窗口，超时自动关 AP |
| 硬件调试 I2C/SPI/GPIO | Grove 线 | Bruce / Sparks | I2C 扫描地址：Sparks `src/app_i2c_scan.cpp` | UART/I2C/SPI/JTAG/通断五件套 + SUMP 逻辑分析仪：Bruce `src/core/menu_items/WireToolsMenu.cpp:10-18`（逻辑分析仪那行被注释掉） | Grove 只出 3.3V，接 5V 器件要电平转换；引脚和 SD/CC1101 抢 | 保留 I2C 扫描 + UART 终端两个就够，其余砍掉省 flash |
| 串口 / UART 终端 | Grove 线 | Bruce | 波特率 + 透传：`src/modules/wire/uart_terminal.cpp` | 十六进制视图、脚本发送 | 同上，3.3V | 加"常用 AT 指令"预设，减少敲键盘 |

---

## 3. B 攻击类（15 项，含信息侦查）

这一节多一列「做到好用要买什么」，价格与库存都标明来源与日期，没核到就写需外购，不编库存。

### B1 红外遥控（通讯 + 攻击）

| 项 | 内容 |
|---|---|
| 硬件依赖 | **板载只有发射**（GPIO44）。收要外接 VS1838B/HX1838 接收头 |
| 有谁 | Bruce、Evil、UserDemo、UltRemote、Sparks、Lewis（6 家） |
| 基础版 | 手输 addr/data 发 NEC：UserDemo `main/apps/app_ir/app_ir.cpp:135` 提示输入，`:184` `ir_wrap_send()` |
| 特色版 | ①**解码学习**：Bruce `src/modules/ir/ir_read.cpp:239` 起，用 IRrecv 收原始时序并回放；②**空调状态机**：Sparks `src/app_ir.cpp:44` 用 IRac 生成整帧；③**Flipper 码库**：UltRemote `src/Models/FileRemote.h` 直接解析 `.ir` 文件 |
| 能力边界 | 发射 38kHz 载波靠 RMT 硬件，随便发；**接收全社区只有 Bruce 一家做**，而且要求你焊一个接收头 |
| 优化方向 | 先做"收→存 SD→重发"三步闭环，码库直接吃 Flipper 的 `.ir`，别自己造格式 |
| 外购 | VS1838B 接收头 ≈¥1（淘宝通用件，未核链接）；不买就等于没有学习功能 |

### B2 BadUSB / HID 键盘（攻击）

| 项 | 内容 |
|---|---|
| 硬件依赖 | USB-C 数据线 + 目标机；板载原生 USB-OTG，**不用买** |
| 有谁 | Bruce、Evil、UserDemo、Sparks、Lewis（5 家） |
| 基础版 | 按键码表 + 单字符串输入：Lewis `src/ducky.cpp:19-28` 手写 HID usage 表 |
| 特色版 | Ducky Script 解释器 + 布局映射 + 从 SD 读脚本：Bruce `boards/m5stack-cardputer/m5stack-cardputer.ini:42` 开 `USB_as_HID`，`src/modules/badusb_ble/ducky_typer.cpp:699` `new USBHIDKeyboard()`；Evil 侧 `Evil-Cardputer-v1-5-9.ino:1002` `#include <USBHIDKeyboard.h>` |
| 能力边界 | 与 USB MSC 互斥（同一 USB 外设只能选一种模式）；没有 PSRAM 不影响，脚本按行读 |
| 优化方向 | 脚本编辑器做在机器上（56 键够敲），别只支持拷卡进去 |
| 外购 | 无。数据线要能传数据，充电线不行 |

### B3 WiFi 扫描 / AP 发现（信息）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无 |
| 有谁 | Bruce、Evil、Lewis、Sparks、UserDemo（5 家） |
| 基础版 | `WiFi.scanNetworks()` 出 SSID+RSSI 列表：Bruce `src/modules/wifi/wifi_atks.cpp:273` |
| 特色版 | 隐藏 SSID 也扫（`scanNetworks(false, showHiddenNetworks)` 同 `:273`）；信道占用图：Bruce `src/modules/wifi/channel_analyzer.cpp`；Evil 的 `Wifi Channel Visualizer`（`Evil-Cardputer-v1-5-9.ino:369`） |
| 能力边界 | 扫描时 STA 断开；一次全扫约 2–4 秒；**2.4G only** |
| 优化方向 | 结果缓存到 SD，做成"路过就记"的被动清单，比反复主动扫省电 |
| 外购 | 无 |

### B4 WiFi 去认证 / 握手（攻击核心）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无 |
| 有谁 | Bruce、Evil（只有这俩真做） |
| 基础版 | 单 AP 广播 deauth：Bruce `src/modules/wifi/deauther.cpp:260` `buildOptimizedDeauthFrame()`，`:328` `sendDeauthFrames()`，`:351-354` 一气发 deauth/disassoc 四个方向、每帧 26 字节 |
| 特色版 | ①定向到某个 STA（`sendDeauthToAP` `:335`）；②自动挑信号最好的 AP；③四种帧轮发提高成功率（`:351-354`）；④Evil 的 `Auto Deauther`（`:364`）、`Client Sniffing and Deauth`（`:370`） |
| 能力边界 | **开了 802.11w/PMF 的路由器打不掉**（管理帧被加密保护）；`esp_wifi_80211_tx` 静态 TX buffer 会耗尽，Bruce 在 `src/core/wifi/wifi_common.cpp:21` 专门写了 `ESP_ERR_NO_MEM` 重试——**实际帧率被硬件限住，不是想发多少发多少**；不知道 BSSID 就没法打 |
| 优化方向 | 别追帧率，追"扫到 STA→锁定→单发"，成功率比洪泛高得多 |
| 外购 | 无。这是 ADV 零成本最能打的一项 |

### B5 握手包 / PMKID 捕获（信息）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无（要一张大点的 SD 卡） |
| 有谁 | Bruce、Evil；Lewis 只有 16 条 probe 的实时列表，**不落 pcap**（`src/wsniff.cpp:18` `PROBE_N=16`） |
| 基础版 | 抓 4 次握手判可用：Bruce `src/modules/wifi/sniffer.cpp:252` `handshakeUsable()` |
| 特色版 | 写 pcap 到 SD 给 hashcat 用（同文件 pcap 写出逻辑）；PMKID 直接抓：Bruce `src/modules/wifi/karma_attack.cpp:2326` `pmkidCaptured++`，`:2460` 上屏计数 |
| 能力边界 | 无 PSRAM，每包缓冲走 `heap_caps_malloc(...MALLOC_CAP_SPIRAM)` 失败后降级 8BIT 堆：`sniffer.cpp:701-703`。snaplen 2500 字节时，**1MB 空闲堆只够 ~419 个包**，靠"抓完立刻写卡"腾空间；SD 写速度是真正的瓶颈 |
| 优化方向 | snaplen 压到 300（握手帧足够），包队列做环形缓冲 + 单独写卡任务，别在主循环里 fwrite |
| 外购 | 无 |

### B6 热点 / 门户钓鱼（攻击）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无 |
| 有谁 | Bruce、Evil、Lewis（Lewis 只有页面） |
| 基础版 | 开同名 AP + DNS 劫持到本地页：Bruce `src/modules/wifi/evil_portal.cpp` |
| 特色版 | 模板切换、多套 HTML 存 SD、输入即落盘：同上；Evil 的 `Evil Twin`（`Evil-Cardputer-v1-5-9.ino:365`）带原 AP 克隆 |
| 能力边界 | 只对 HTTP 有效，**HTTPS 站点伪造不了**（证书过不去）；2.4G 单 AP，客户端一多就连不上；页面资源要小，240×135 没人看，主要给手机看 |
| 优化方向 | 模板走 SD + 变量替换，别把 HTML 编进固件吃 flash |
| 外购 | 无 |

### B7 BLE 广播垃圾 / 伪装（攻击）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无 |
| 有谁 | Bruce、Evil |
| 基础版 | 固定名字一直广播：Evil `BLENameFlood` |
| 特色版 | 按厂商协议仿真：Bruce `src/modules/ble/ble_spam.cpp`（Apple 弹窗、Samsung FastPair、Google FastPair、SwiftPair、Beacon）；Evil 的 `Wall Of Flipper`（`:373`）、FindMy 假信标 |
| 能力边界 | WiFi 和 BLE 共用射频，**同时开 WiFi 攻击会互相抢时隙**，广播间隔被迫拉长；连续 spam 十分钟机器明显发热掉电 |
| 优化方向 | 做成"按目标机型选协议"，别一股脑全发；加个 30 秒自动停 |
| 外购 | 无 |

### B8 BLE 扫描 / 探测（信息）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无 |
| 有谁 | Bruce、Evil、Lewis、Sparks |
| 基础版 | 扫设备名+RSSI：Sparks `src/app_ble.cpp:199` `scanNearbyBleDevices()`，`:208-210` 主动扫描 100ms 间隔 |
| 特色版 | 厂商 ID 解析、按类型分色、找 AirTag/FindMy：Bruce `src/modules/ble/ble_common.cpp:153` 起 NimBLE scan；Evil `Apple BLE Sniff` |
| 能力边界 | NimBLE 常驻约 40–60KB 堆；**扫描时不能同时做 BLE spam** |
| 优化方向 | 加"陌生设备告警"——同一地址跟了你三条街就提醒，这才是反跟踪的实用点 |
| 外购 | 无 |

### B9 NFC / RFID 读写模拟（攻击）

| 项 | 内容 |
|---|---|
| 硬件依赖 | **必须买**。13.56MHz 部分要 ST25R3916 或 PN532 |
| 有谁 | Bruce、Evil、Sparks |
| 基础版 | 读 UID、读块：Bruce `src/core/menu_items/RFIDMenu.cpp:19` `Read tag`；Sparks `src/app_nfc.cpp` 走 I2C 0x50 |
| 特色版 | ①**Crypto1 加密读写 MIFARE Classic**：Bruce `src/modules/rfid/ST25R3916.cpp:2260-2301`（crypto1_init/word/byte + nested auth `:2278`）；②**卡模拟**：Evil `Evil-Cardputer-v1-5-9.ino:51237` 移植 Flipper 的被动目标模式；③加密写 `:50385`；④写 UID 卡 `:53138` |
| 能力边界 | 读距 ≤4cm；**125kHz 完全做不了**（那是另一套线圈）；Crypto1 只能攻 MIFARE Classic，CPU 卡/DESFire 别想 |
| 优化方向 | 只做三件事：读 UID、拷 MIFARE Classic、模拟 UID 卡。这三件覆盖 90% 门禁场景 |
| 外购 | **M5 Unit NFC U216（ST25R3916，I2C 0x50）$6.30（原价 $7.00），官方店 2026-11-22 显示 4 件现货**；或 Cap CC1101 & NFC U219（$18.95，**官方页显示 Out Of Stock**）；PN532 淘宝 ¥10–35（常见 ¥14–18，通用件未逐个核链接），走 UART 也能用 |

### B10 Sub-GHz 射频（CC1101）（通讯 + 攻击）

| 项 | 内容 |
|---|---|
| 硬件依赖 | **必须买 CC1101** |
| 有谁 | Bruce、Evil、Sparks |
| 基础版 | 定频收发：Bruce `src/modules/rf/rf_scan.cpp:209`（433.92MHz 默认） |
| 特色版 | 频率扫描找信号、录制回放、Brute Force：Bruce RF 菜单；Evil `Cap Sub-GHz`；Sparks `src/app_cc1101.cpp`（走 EXT14 的 SPI） |
| 能力边界 | 只能 300–928MHz 的 OOK/2-FSK 简单协议；**滚动码（车库门新款）回放无效**；天线决定一切，裸模块 10mW 只有几十米 |
| 优化方向 | 做"录一次→自动判协议→生成按键"的向导，比给一堆参数有用 |
| 外购 | CC1101 裸模块带 SMA 天线 $1.09–2.47（¥8–18，AliExpress 有货）；官方 U219 套装 $18.95 但现在缺货 |

### B11 NRF24 2.4G（攻击）

| 项 | 内容 |
|---|---|
| 硬件依赖 | **必须买 NRF24L01+PA+LNA** |
| 有谁 | 只有 Bruce |
| 基础版 | 信道干扰：Bruce `src/modules/NRF24/nrf_jammer.cpp:90` `nrf_start(mode)`，`:183` 逐信道跳 |
| 特色版 | MouseJack（劫持无线鼠标键盘）、2.4G 频谱、扫描 |
| 能力边界 | 只干扰不解析；MouseJack 要看目标鼠标是否用未加密 NRF24；**发射时功耗 100mW 级，电池掉得飞快** |
| 优化方向 | 只保留"2.4G 信道占用图 + MouseJack 测试"两项，jammer 属于纯破坏不留价值 |
| 外购 | NRF24L01+PA+LNA 模块 ≈¥18（淘宝/1688 通用件），需飞线 7 根到 Grove |

### B12 125kHz RFID（信息）

| 项 | 内容 |
|---|---|
| 硬件依赖 | **必须买**（RDM6300 或自制线圈+运放） |
| 有谁 | 只有 Bruce |
| 基础版 | 读 ID、模拟：Bruce `RFIDMenu.cpp:22` `Read 125kHz`、`src/modules/rfid/rfid125.cpp` |
| 特色版 | iButton 读取、写入 T5577 卡 |
| 能力边界 | 只能读 ID 不能破；写要 T5577 白卡 |
| 优化方向 | 一般用不上，优先级最低 |
| 外购 | RDM6300 模块约 ¥15（需外购，未核库存）；T5577 卡 ¥2/张 |

### B13 信道分析 / 频谱（信息）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无 |
| 有谁 | Bruce、Evil、Lewis（**Lewis 那个是音频频谱，不是射频**——`src/spectrum.cpp:8-11` 采样率 16kHz、FFT 256 点，喂的是麦克风） |
| 基础版 | 逐信道扫 RSSI 画柱：Bruce `src/modules/wifi/channel_analyzer.cpp` |
| 特色版 | 双频分析 `src/modules/wifi/dual_band_analyzer.cpp`；AP 数量/重叠度评分 |
| 能力边界 | **ESP32-S3 只有 2.4GHz 射频，dual_band 里的 5G 部分在 ADV 上永远没数据**；扫一轮 13 信道要 1–2 秒，画不出实时瀑布 |
| 优化方向 | 做成"哪个信道最空"的一行结论，别做瀑布图——240×135 显示不下 |
| 外购 | 无 |

### B14 网络诊断 / 端口扫描（信息）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无（要已连上 WiFi） |
| 有谁 | Bruce、Evil、Lewis |
| 基础版 | TCP connect 探端口：Lewis `src/netprobe.cpp`；主机发现 `src/lanscan.cpp`；Evil `Scan IP Ports`（`:376`） |
| 特色版 | 路由器型号识别：Lewis `src/router.cpp`；Web 目录爬取：Evil `Web Crawler`（`:380`） |
| 能力边界 | 单连接串行，**扫 /24 网段按 1 秒超时要 4 分钟**；lwIP 并发 socket 有限（约 8–16 个） |
| 优化方向 | 只扫常见 12 个端口 + ARP 主机发现，别做全端口 |
| 外购 | 无 |

### B15 无人机探测 Remote ID（信息）

| 项 | 内容 |
|---|---|
| 硬件依赖 | 无 |
| 有谁 | Lewis、Evil |
| 基础版 | 混杂模式收 RemoteID 广播并解析：Lewis `src/ridapp.cpp:274` 回调、共用 `src/odid.cpp` |
| 特色版 | 厂商名识别 `:948` `odidVendorName()`、雷达图、告警 `src/rid_alert.h` |
| 能力边界 | 只能收 **WiFi NAN/Beacon 承载的 RID**；蓝牙 5 承载的收不到（要另开 BLE 扫描）；合法无人机才广播，黑飞的不发 |
| 优化方向 | 加"位置+时间+操作者 ID"落 CSV，做成取证记录而不是雷达动画 |
| 外购 | 无 |

---

## 4. C 展示类（7 项）

| 功能 | 硬件依赖 | 哪些固件有 | 基础版（行号） | 特色版（行号） | 能力边界 | 优化方向 |
|---|---|---|---|---|---|---|
| 时钟 / 计时 / 日历 | 无（无 RTC 芯片） | Lewis、UserDemo、Sparks、Bruce | 大字时钟 + 秒表：Lewis `src/globals.cpp:181`（"Time"）、UserDemo `main/apps/app_timer` | NTP 对时 + 19 条时区表：Lewis `src/globals.cpp:393-398`；Bruce `src/modules/others/timer.cpp` | 断电丢时间，开机要 2–5 秒 NTP；没网就停在最后时间 | 开机先读 SD 里上次时间戳，先显示再对时 |
| IMU 姿态 / 指南针 | 板载 BMI270 | Lewis、Sparks | 加速度三轴读数：Lewis `src/globals.cpp:181`（"IMU"） | 姿态角/水平仪/用力可视化：Lewis `src/imu.cpp` | **BMI270 只有加速度+陀螺，没有磁力计，做不了真指南针**；要指南针得加 BMM350（U231，$6.50 官方有货） | 就做水平仪 + 摇一摇交互，别碰"指南针"三个字 |
| 二维码 | 无 | 只有 Bruce | 文本→QR 上屏：Bruce `src/modules/others/qrcode_menu.cpp:32` `qrcode_display()`、`:43` `display_custom_qrcode()`，用 `lib/TFT_eSPI_QRcode`（`:2`） | 直接生成 WiFi 配网码 `WIFI:T:WPA;S:..;P:..` | 240×135 最多画 60×60 模块，**超过约 70 字符就糊到扫不出** | 只用于 WiFi 分享和短链接，长文本别做 |
| 屏幕截图 | microSD | 只有 Sparks | — | 逐行流式 PNG 直写 SD，避开 160KB tdefl：Sparks `src/app_screenshot.cpp:29`、`:164`（自己写 RLE zlib） | 整帧 240×135×2 = **63.3KB**，一次进 RAM 就吃掉一半可用堆，所以必须流式 | 直接把这套流式 PNG 抄过来，别自己造 |
| 视频播放 BadApple | microSD | 只有 Lewis | 读 SD 上预转的 1bit 帧：`src/badapple.cpp:5` `/video/badapple.dat` | 帧率自适应、音频不同步的取舍 | 只能放**预转换的位图序列**，无 PSRAM 不可能解 H.264；240×135 全屏 1bit 一帧 4KB，SD 读取速度决定帧率 | 定位成"开机动画/彩蛋"，不要当播放器 |
| 天文 / 卫星 / 航班 | WiFi | 只有 Lewis | 列表 + 时间：`src/globals.cpp:216`（Astro/Sats/Planes/ADS-B） | 头顶卫星过境倒计时、飞机轨迹 | 全靠第三方 API，没网全废；**没有 SDR，收不到真 ADS-B**，只能查网页数据 | 只留"今晚能看到什么"一屏，砍掉飞机 |
| 天气 / 在线资讯 | WiFi | 只有 Lewis | 今日温度/天气图标：`src/globals.cpp:216`（"Weather"） | 多城市、单位切换 `:293` | HTTPS 握手要 ~70KB 堆（Lewis `src/chat.cpp:1-20` 实测只剩 74.5KB），**无 PSRAM 下 TLS 经常直接失败**；能用 HTTP 的源优先 | 天气只走一个 HTTP 源，失败就用缓存，别重试三次 |

---

## 5. D 应用类（17 项）

| 功能 | 硬件依赖 | 哪些固件有 | 基础版（行号） | 特色版（行号） | 能力边界 | 优化方向 |
|---|---|---|---|---|---|---|
| 局域网点对点聊天 | 无 | UserDemo、Evil、Plai | ESP-NOW 广播文本：UserDemo `main/apps/app_chat`（`:16` 引 esp_now_wrap） | 昵称/频道/加密、漫游中继 | ESP-NOW 要求同信道，**没有中继就是几十米**；无确认重传 | 加"附近有谁"设备列表，比盲发有用 |
| LoRa / Meshtastic | **SX1262 模块** | Plai、Lewis、Bruce、Evil | 点对点发文本：Lewis `src/lora.cpp`；Bruce `src/modules/lora/*.cpp:45`（SX1276/SX1262 双支持） | Meshtastic 全网状、位置共享、频道加密：Plai `main/hal/board.h:22`（SX1262 走 SPI2，与 SD 共总线） | 天线和法规决定距离；**433/470MHz 在中国要遵守发射功率与频点规定**；SPI 与 SD 抢总线，写卡时会丢包 | 先做 Meshtastic 兼容（生态现成），不要自造协议 |
| 地图 / GPS 轨迹 | GPS 模块 | Lewis、Sparks、Bruce | NMEA 解析显示经纬度：Lewis `src/gnss.cpp:111`（115200 8N1）、Sparks `src/app_gps.cpp` | 离线世界地图 + 轨迹 + wardrive 联动：Lewis `src/worldmap.cpp`、`src/wardrive.cpp:11` 写 `/wardrive.csv` | GPS 冷启动 30–60 秒；地图瓦片塞不进 8MB flash，只能画矢量轮廓 | 只做"轨迹 + 航点 + 回放"，地图用极简线框 |
| 录音 / 麦克风 | 板载 ES8311 | Bruce、UserDemo、Sparks | 录 WAV 到 SD：Bruce `src/modules/others/mic.cpp`（I2S + 增益 `:36`） | 实时波形、回放、增益调节 | 无 PSRAM 只能流式写卡，**缓冲区一小就爆音**；16kHz×16bit = 32KB/s，1 分钟 1.9MB | 固定 16kHz 单声道，缓冲 4KB 双缓冲即可 |
| SSH 客户端 | WiFi | Lewis、Bruce、Evil | 密码登录 + 终端：Evil `SSH Shell`（`Evil-Cardputer-v1-5-9.ino:375`） | 真 libssh 栈（密钥、端口）：Lewis `src/ssh_app.cpp` + `src/globals.cpp:193` | SSH 握手内存峰值高，**要先释放 64.8KB 的全屏 sprite 才有戏**（Lewis `ssh_app.cpp` 注释）；屏幕 240×135 只能 30×17 字符 | 做"一键连预存主机"，别做交互式全键盘 vim |
| AI 对话 / 语音助手 | WiFi + 云端 | Lewis、Xiaozhi、Evil | HTTP 问答：Lewis `src/chat.cpp`（OpenAI 兼容） | 语音唤醒 + 流式 TTS：Xiaozhi（需 xiaozhi.me 服务端与激活码） | 全靠云；无 PSRAM 下 TLS 极限（见上）；语音还要 Opus 编解码约 100KB | 只做文本问答 + 预存 prompt，语音留给手机 |
| FM 收音 | **RDA5807 模块** | Bruce、Sparks、Lewis | 调频收到喇叭：Bruce `src/modules/fm/fm.cpp:272` `radio.tuneFM()` | 自动搜台、RDS | 需外接 RDA5807（I2C）+ 耳机线当天线；**ADV 板上没有 FM 芯片** | 优先级最低，除非你就是要听广播 |
| 文本 / 代码编辑 | 无 | UserDemo、MicroHydra | 打开→改→存：UserDemo `main/apps/app_texteditor` | 语法高亮、多标签、行号 | 240×135 约 **30 列 × 8 行**；大文件必须分块读，全文进内存会 OOM | 只做"记事本 + 快速记"，别做 IDE |
| 蓝牙媒体控制 | 蓝牙 | Lewis、Bruce | BLE HID 发播放/音量键：Lewis `src/globals.cpp:201`（BT Media） | 配对记忆、多设备切换 | 要配对；和 BLE 扫描/攻击不能同时 | 与 BadUSB 共用一套 HID 代码，省 flash |
| 哈希 / 加密工具 | 无 | Lewis、Evil | MD5/SHA-256 计算：Lewis `src/crypto_engines.h:37`；$1$/$6$ crypt `:41` | `/etc/shadow` 校验 + H/s 基准：`src/hash_oven.h:1-3`（作者自己写"荒谬穷举挑战，展示 MCU 暴力破解的渺小"） | 单核每秒几千次哈希，**破 8 位以上密码在物理上不可能** | 定位成"校验工具 + 算力演示"，别宣传破解 |
| NES 模拟器 | microSD | GameStation | 跑 .nes：`geo-tp/Cardputer-Game-Station-Emulators`，`lib/arduino-nofrendo` + `src/nes/` | 声音、存档、按键映射 | 无 PSRAM，ROM 只能整块映射，**大 mapper（MMC3 以上）基本跑不动**；帧率 30–50 | 只支持 NROM/UxROM 小 ROM，别承诺兼容性 |
| 内置小游戏 | 无 | Sparks | 贪吃蛇/2048 类：`src/app_games.cpp` | 特效 + 高分榜存 SD | 逻辑简单，不占资源，是"展示类"最好的载体 | 做 3 个 30 秒能上手的，别做 10 个半成品 |
| 摩斯 / 背单词 | 无 | Sparks | 摩斯码发报练习：`src/app_morse.cpp`；单词卡 `src/app_vocab.cpp` | 记忆曲线、错题本 | 纯前端功能，零风险 | 摩斯可以和红外发射联动（闪光/蜂鸣），一鱼两吃 |
| 米家智能家居 | WiFi + token | Sparks | 局域网 miIO 控制：`src/app_mijia.cpp`、`src/miio_client.cpp:12`（UDP 54321）、设备表含 token `:2977` | BLE 网关直连 `src/mijia_ble.cpp` | **每个设备要单独拿 token**，拿不到就只能看列表；只支持局域网 | 做成"一键场景"（回家/睡觉），比设备列表有用 |
| 电子书阅读 | microSD | Lewis | 分页读 txt：`src/reader.cpp` | GBK/UTF-8 自适应、字号、进度记忆 | 中文字库点阵很吃 flash（一个 16×16 全字库 ~256KB），只能放子集；无 PSRAM 只能按页读 | 内置 3500 常用字 + 按需从 SD 加载生僻字 |
| 计算器 / 单位换算 | 无 | Lewis | 四则 + 单位：`src/globals.cpp:182`（Calc / Converter） | 科学函数、汇率（需网） | 无 | 直接抄 Lewis 的实现，别重写 |
| 音乐播放 | microSD + ES8311 | Lewis、Bruce | 播 MP3/WAV：Lewis `src/player.cpp` | 播放列表、封面、EQ | MP3 解码要 ~30KB + 输出缓冲；**无 PSRAM 只能低码率（≤128kbps）** | 只支持 MP3 128k + WAV，别碰 FLAC |

---

## 6. 外购清单（价格与库存，2026-11-22 抓取）

| 件 | 解锁什么 | 价格 | 库存 | 来源 |
|---|---|---|---|---|
| M5 Unit NFC（U216，ST25R3916，I2C 0x50） | NFC 读写、MIFARE Classic、UID 卡模拟 | **$6.30**（原价 $7.00） | **4 件现货** | shop.m5stack.com 商品页 |
| M5 Cap CC1101 & NFC（U219） | 一块同时给 Sub-GHz + NFC，直接扣在 ADV 上 | $18.95 | **Out Of Stock** | 同上，官方页显示缺货 |
| M5 Cap LoRa-1262（U214，SX1262+ATGM336H） | LoRa/Meshtastic + 自带 GPS | **$13.78**（原价 $14.50） | 有货 | 同上 |
| CC1101 裸模块（带 SMA 天线） | Sub-GHz 收发、录放 | $1.09–2.47（≈¥8–18） | 有货 | AliExpress 通用件 |
| NRF24L01+PA+LNA | 2.4G 干扰、MouseJack | ≈¥18 | 淘宝/1688 通用件，未核链接 | — |
| PN532（UART/I2C） | 替代 ST25R3916 做 NFC | ¥10–35（常见 ¥14–18） | 淘宝通用件，未核链接 | — |
| VS1838B 红外接收头 | **红外学习/解码**（ADV 只焊了发射） | ≈¥1 | 淘宝通用件 | — |
| RDM6300 | 125kHz 读卡 | ≈¥15 | 需外购，未核库存 | — |
| BMM350（U231） | 真指南针（BMI270 无磁力计） | $6.50 | 有货 | shop.m5stack.com |
| CUID 可写 IC 卡 / T5577 | 卡复制载体 | ¥2–5/张 | 淘宝通用件 | — |

一句话：**想玩攻击类，最低配是 U216（$6.30，现货 4 件）+ 一个 ¥1 的红外接收头**，共约 ¥50，就能把 NFC 和红外学习两条线补上。Sub-GHz 想上就等 U219 回货，或花 ¥15 买裸 CC1101 飞线。

---

## 7. 无 PSRAM 到底卡死了什么

先给硬数字（全部可复算）：

- 全屏 16bit 帧缓冲：240×135×2 = **63.3KB**；8bit 也要 31.6KB。
- Lewis 在带全屏 sprite 时实测 `heap=74524`，即加上 sprite 总共约 **136KB** 可用堆（`src/chat.cpp:1-20` 注释）。
- 一次 TLS 握手要 **~70KB** 中段内存（同注释）。→ **sprite + TLS 同时存在必然失败**，这就是 Lewis 的 SSH 要先 `deleteSprite` 再连的原因。
- pcap：snaplen 2500 字节时，1MB 空闲堆只放得下 **419 个包**（`1024×1024÷2500`）。按 100 包/秒算是 **244KB/s** 的写卡压力。
- deauth 帧 26 字节，1000 帧/秒也才 **25.4KB/s** —— 攻击类对内存几乎没要求。

结论分三档：

**被卡死的（做不了或只能做阉割版）**
1. 全屏动画 + 网络请求同时进行（TLS 与 sprite 抢同一块堆）。
2. 长时间抓包不落盘（缓冲只够几百包，必须边抓边写 SD）。
3. H.264/大图解码、视频播放（只能放预转 1bit 序列）。
4. NES 大 mapper ROM、MicroPython 装大库。
5. 语音助手在本地做 Opus 编解码（Xiaozhi 在 ADV 上只能靠云端+极小缓冲，掉帧正常）。
6. 多标签文本编辑器打开兆级文件。

**不受影响的（放心做）**
WiFi 扫描/deauth/beacon/Evil Portal、BLE spam/扫描、红外收发、NFC、Sub-GHz、NRF24、SSH 文本会话（窄屏）、128kbps 以内 MP3、计算器、时钟、IMU、二维码。

**半受影响（要工程手段）**
- 截图：必须流式逐行 PNG，不能整帧进 RAM —— Sparks `src/app_screenshot.cpp:29` 就是这么解的。
- 抓包：必须环形缓冲 + 独立写卡任务；Bruce 的降级链 `heap_caps_malloc(SPIRAM)→8BIT→malloc`（`src/modules/wifi/sniffer.cpp:701-703`）就是为无 PSRAM 板准备的。
- 录音：必须双缓冲流式写 SD。

---

## 8. 四个必答问题

### Q1 只做「通讯+信息+攻击」，第一版放哪 8 个？

| # | 功能 | 为什么是它 |
|---|---|---|
| 1 | WiFi 扫描 + 信道占用 | 所有攻击的前置；零外设；结果能直接告诉你"这层楼有几个网、哪个信道最挤" |
| 2 | 定向去认证（不是洪泛） | 零成本、见效最快；锁单个 STA 成功率远高于全信道广播；PMF 打不掉的会明确提示，不骗人 |
| 3 | 握手包/PMKID 抓取存 pcap | 唯一能带出机器、交给 hashcat 的"产出物"；把 snaplen 压到 300，无 PSRAM 也能连续抓 |
| 4 | Evil Portal（模板走 SD） | 交互式攻击里唯一有"人"参与的，产出是凭据；HTML 放卡里不占 flash |
| 5 | BLE 扫描 + 跟随告警 | 信息类里最实用的一个：同一 MAC 跟你三条街就报警，这是反跟踪，不是攻击 |
| 6 | BadUSB / Ducky Script | 零外设、有线即用；配机上编辑器，现场改脚本，比拷卡强 |
| 7 | 红外收发（收要 1 元接收头） | 唯一"零外设就能做完整闭环"的通讯功能；吃 Flipper 的 `.ir` 码库，生态现成 |
| 8 | NFC 读 UID + MIFARE Classic 拷贝 | 门禁是刚需；$6.30 一块 U216 就够，比 Sub-GHz 便宜且成功率高 |

不带 Sub-GHz 和 NRF24 进第一版：都要外购、都要飞线、成功率还看目标设备，属于第二阶段。LoRa 也不带——它是"通讯"里最贵、最慢见效的一条。

### Q2 哪些功能是「没硬件就没意义」

按主人原话列清楚，刷了也只能看界面：

**红外接收/学习**（需 VS1838B，¥1）、**NFC/RFID 13.56MHz**（需 U216 $6.30 或 U219）、**Sub-GHz**（需 CC1101）、**NRF24 干扰/MouseJack**（需 NRF24L01）、**125kHz RFID/iButton**（需 RDM6300）、**FM 收音**（需 RDA5807）、**LoRa/Meshtastic**（需 U214 $13.78 或 SX1262）、**GPS/地图/wardrive**（需 GPS 模块，U214 自带 ATGM336H）、**指南针**（BMI270 无磁力计，需 BMM350 $6.50）。

反过来，**这些不用买任何东西就能完整跑**：WiFi 全套（扫描/去认证/握手/门户/频谱）、BLE 全套（扫描/spam）、BadUSB、红外发射、SSH、AI 文本、文件管理、设置、截图、NES 小 ROM、计算器、时钟、IMU。

### Q3 无 PSRAM 卡死了哪些（给数字）

见第 7 节。核心三句：
- 63.3KB 全屏帧缓冲 + 70KB TLS ≈ 133KB，而带 sprite 时总堆只有 136KB，**余量 3KB，必然失败**。
- pcap 缓冲 1MB 堆只够 419 个 2500 字节的包，**长抓必须边抓边写卡**。
- 攻击类（26 字节/帧）内存占用可忽略，**无 PSRAM 不影响攻击能力，只影响"边攻击边显示华丽 UI"**。

### Q4 合规红线（中国大陆）

以下功能**只能用于自有设备、或持有书面授权的测试环境**，否则直接踩法：

1. **WiFi 去认证 / Beacon 洪泛 / Evil Portal** —— 干扰他人网络正常功能、诱骗他人凭据。《网络安全法》第 27 条（不得从事非法侵入他人网络、干扰网络正常功能、窃取网络数据）；情节严重可涉《刑法》285 条（非法获取计算机信息系统数据）、286 条（破坏计算机信息系统）。
2. **CC1101 / NRF24 干扰、任意频点发射** —— 《无线电管理条例》：发射设备需型号核准（SRRC），不得擅自使用频率、不得加大功率、不得干扰合法无线电业务。433MHz 属微功率短距离，须符合工信部 2019 年第 52 号公告的功率/占空比限制；**自组装的 jammer 对外发射即违法**。
3. **NFC/门禁卡复制** —— 复制非本人持有的门禁卡，可能构成非法侵入或伪造证明材料；即便技术上可行，"有没有权限"是唯一界限。
4. **抓包留存 MAC、手机号、密码** —— MAC 地址、手机号属个人信息，《个人信息保护法》下无授权采集即违规；抓到的东西不能存、不能传。
5. **无人机 Remote ID 被动接收** —— 只收不发，本身不违法；但**不能用于干扰、不能 jammer 图传/遥控频段**（那是明确的无线电违法 + 危害航空安全）。
6. **BadUSB** —— 插到别人电脑上跑脚本，与"未经授权访问计算机信息系统"同性质；只在自己的机器上做演示。

安全做法：机器里内置一个"授权确认"页，每次进攻击类先勾选"我确认这是自有或已授权网络"，并把操作日志写 SD——既是免责，也是自证。

---

## 9. 复查指引

所有行号对应 2026-11-22 的克隆（`/opt/data/cache/scratch/fwstudy/`）。仓库前缀：
- Bruce：`BruceDevices_firmware/firmware-main`
- Evil：`7h30th3r0n3_Evil-M5Project/Evil-M5Project-main`
- Lewis：`Lewis-Peter_cardputer-adv-firmware/cardputer-adv-firmware-main`
- Sparks：`KyleBing_m5stack-cardputer-sparks/m5stack-cardputer-sparks-main`
- 其余按仓库名直读

判断标准只有一条：**有函数体、有缓冲区、有调用点**才算实现；只有菜单字符串、只有 `TODO`、只有 README 描述的一律记为"界面"。
