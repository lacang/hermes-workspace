---
permalink: vault/03-research/设备/bruce-官方功能中文手册
title: Bruce官方功能中文手册
type: note
---

# Bruce 官方功能中文手册

> 内容来源：Bruce 官方 wiki（https://wiki.bruce.computer/ ）逐页抓取翻译整理，非源码分析、非自行编写。抓取时间 2026-11-26，覆盖 29 个功能/配置页 + 首页。菜单项/选项保留英文原文在括号里，方便对着屏幕找。
>
> 你手上两块设备的可用性我在每个功能下都标了：**ADV** = Cardputer ADV（8MB 无 PSRAM，Bruce 中文 1.17-zh，配 CC1101 帽 cs=5 / io0=15）；**S3** = M5StickS3（8MB，Bruce-CN 1.16.1-cn）。需要外接模块的会写清楚要买哪个模块。

## 先记住这几条（比翻功能更重要）

1. **Bruce 是个 ESP32 固件，主打"攻击/红队"功能**，官方原话是面向 Red Team（红队）操作的进攻性固件。它不是日常工具，是一台多功能的无线安全测试设备。
2. **名字和吉祥物来自电影《大白鲨》（Jaws）**，不是"布鲁斯"这个名字本身有什么深意——这条是官方明确纠正过的，别再往外讲错版本。
3. **攻击类功能（Deauth、Evil Portal、Karma、Jammer、BLE Spam、暴力破解、ARP 欺骗等）：仅限自有或授权设备，国内对他人使用违法。** 本手册照官方原文翻译，不删内容，但每条都给你标了这句红线。看归看，别拿别人的路由器、别人的手机、别人的车钥匙去试。
4. **很多功能要外接模块**：RF 要 CC1101、NRF24 干扰要 NRF24 模块、RFID 要 PN532/ST25R3916、GPS 要 GPS 模块、FM 要 Si4713、LoRa 要 SX1276/SX1262、以太网要 W5500。你 ADV 上已配 CC1101 帽，所以 RF 那章大部分能用；其余按章末标注买模块。
5. **ADV 的 WebUI 基本起不来**：无 PSRAM + 开 WiFi + 挂 SD 会内存不足，官方 FAQ 让用 WebUI 传文件，但你这块板子跑不动，传文件改用串口/Connect 更现实。S3 同理需实测。
6. **官方未详述的地方我直接标"官方未详述"**，不编。wiki 里写着 `TODO` 或空白的功能（如 RF 的 Listen、Bruceforce）也照实说没写。

---

## 一、WiFi

入口：主菜单 → WiFi。官方说这一页包含"攻击、evil portal、telnet、SSH 和 Brucegotchi"等一系列 WiFi 功能。

### 先讲非攻击的常用项

**连接 WiFi（Connect to Wifi）**：连到一个指定网络。连上之后才能用 TCP 监听、ARP 投毒、站点取消认证、Telnet、SSH、扫描主机这些功能。这是很多 WiFi 攻击的前置动作。ADV/S3 都能用（板载 WiFi）。

**开启热点（Start WiFi AP）**：Bruce 自己变成一个 WiFi 热点，最多 4 个设备连进来互相传数据。

**关闭 WiFi（Turn Off WiFi）**：断开并关掉无线。这一项只在 WiFi 已经打开时才出现。

**热点信息（AP info）**：显示 Bruce 当前连着的网络详情——SSID、保存的密码、能不能上网、支持的 PHY 模式、信号强度、网关和本机 IP、信道和信道宽度、BSSID、由 BSSID 查出的厂商、认证模式、WPS 状态、单播和组播加密方式。只在 Bruce 作为站点连着网络时出现。

### WiFi 攻击（Wifi Atks）—— 仅限自有或授权设备，国内对他人使用违法

**目标攻击（Target Atks）**：扫描附近的 WiFi 热点，然后可以：看它更多信息（MAC 和信道）、发取消认证帧、克隆热点名字做 Evil Portal、取消认证+克隆、取消认证+克隆+验证（当你想拿到某个 WiFi 密码时用）。

**Karma 攻击（Karma Attack）**：这个官方写得最长，我按原文给你拆清楚。原理是：手机/设备想连 WiFi 时会不停广播"探测请求"（probe request），等于在大喊"星巴克的 WiFi 在吗？"（或它记住的其他网络）。Karma 攻击监听这些探测，然后立刻回"在，我就是那个网络！"——其实根本不是。设备信以为真连上来，你就能把它引到假登录页偷密码，或只做流量监控。

新代码做了什么（官方原文要点）：
1. 嗅探探测请求，抓设备找的 SSID（"Home WiFi""Starbucks"之类）。
2. 智能响应：不再是见到什么都回，而是——按"指纹"跟踪客户端（不只靠 MAC，因为现代设备会随机化 MAC）、优先处理"探测过多个网络"的脆弱客户端、限制响应频率避免泛洪。
3. 自动开 Portal：设备对某个 SSID 表现出兴趣时，自动起一个 Evil Portal（假登录页）抓凭据。
4. 克隆检测：看到很多设备探测同一个热门 SSID（如 xfinitywifi），就克隆那个网络钓更多目标。
5. 分层攻击：按信号强度（近的优先）、探测过多少网络、最近是否出现过来排优先级。
6. 广播模式：从数据库主动播报常见 SSID（不只是被动等探测），让设备即使没问也连上来。

广播/完整模式要先在 SD 卡或 LittleFS 根目录放 `ssid_list.txt`（一行一个 SSID），官方给了约 15000 条的现成列表在 firmware 仓库 sd_files 目录。

主要模式：被动（Passive，只听不回）、广播（Broadcast，主动播报数据库里的 SSID）、完整（Full，又听又播）。
开关项：Auto Karma（自动回应探测）、Auto Portal（自动起假登录页）、Deauth（发取消认证包踢客户端）、Beaconing（发信标帧宣告网络）、HS Capture（抓 WPA 握手包留着以后破解）。
攻击策略：Clone Mode（检测并克隆热门 SSID）、Tiered Attack（按信号和活动分级，高→中→快）、Clone Detection（自动识别并模仿常被探测的网络）。
信道控制：手动选信道（上一个/下一个）、自动跳信道（间隔 500-3000ms）、按活动智能跳。
主动广播：开始/停止播报、速度（快 200ms / 正常 300ms / 慢 500ms）、显示进度和统计。
Portal 模板：从 HTML 模板选（Google、路由器等）、从 SD/LittleFS 加载自定义文件、可选密码校验。
其他：轮转 MAC（定期改 BSSID）、保存探测（导出 CSV/PCAP）、查看抓取（看存的 portal 凭据和握手包）、清除探测（重置所有抓取数据）。

它应对的防御：MAC 随机化——用行为指纹（探测模式、支持的速率等）在 MAC 变化时仍跟踪设备；现代安全——能模拟 WPA2/WPA3 网络，不只是开放网络。

**信标轰炸（Beacon SPAM）**：往空中刷 SSID 帧。子项：搞笑 SSID（Funny SSID，刷内置的一串搞笑名字）、Rick Roll（刷恶搞歌词当 SSID）、随机 SSID（Random SSID，数字字母随机拼）、单个 SSID（Single SSID，你输入一个名字反复刷）、自定义 SSID（Custom SSIDs，读 .txt 文件里的列表，一行一个、每个最多 32 字符、数量不限）。

**取消认证洪泛（Deauth Flood）**：对能找到的所有热点猛发取消认证包（会把周围设备全踢下线）。仅限自有或授权设备，国内对他人使用违法。

**增强取消认证（Enhanced Deauth）**：不选"全炸"，而是选目标。子项：站点取消认证（Station Deauth Single，扫网络、列出信号强度和信道，踢你选的那个）、踢掉所有客户端（Deauth All Clients，把某个热点的所有客户端都踢，可从扫描结果选或直接选信道）、目标列表（Deauth Target List，扫某热点下的客户端，再挑要踢哪些）。仅限自有或授权设备，国内对他人使用违法。

### Evil Portal（恶意门户）—— 仅限自有或授权设备，国内对他人使用违法

Bruce 建一个开放 WiFi，自带 DNS、DHCP 和 web 服务器做"强制门户"（captive portal）。它给出一个假登录页，声称"登录即可上网"，实际上是社工攻击，会记录输入的用户名和密码。

**关键点（官方纠正过的网关地址）**：Evil Portal 网关默认是 `172.0.0.1`。你可以先用自己设备连上门户，浏览 `http://172.0.0.1/creds` 或 `http://172.0.0.1/ssid` 来改 SSID。这个网关地址可以在 Config 里改成 `192.168.4.1` 或自定义（见下面 Config → Evil Wifi Settings → Set Gateway IP）。别记错默认那个 172 开头的地址。

如果设备有 SD 卡，用户名密码会记到卡上的 `Bruce_creds.csv`，方便查看。

**示例门户（Example Portals）**：官方在 firmware 仓库 sd_files 目录给了现成模板。

**从 HTML 设置 AP 名（Setting AP Name from HTML）**：在 HTML 文件第一行加标签 `<!-- AP="你的名字" -->`，Bruce 加载时会自动解析第一行、提取这个值设为 AP 名。没有这个标签就会问你 AP 名。好处是不改代码就能改名字、部署更快。注意标签必须在文件的第一行，不影响其他 HTML 内容。

### 其他 WiFi 功能

**NetCut**：通过毒化 ARP 缓存把单个主机从你所在网络切断，需要时再恢复。先扫描列出所有主机，用 `*VIP`、`[CUT]`、`[TRL]` 标记状态。选中主机后可：断开（Cut，毒化让它失去网关）、恢复（Resume）、恶搞模式（Troll Mode，反复断/通，网速一卡一卡）、切换 VIP（Toggle VIP，标记为受保护，批量操作会跳过，标记存 LittleFS 重启还在）、信息（Info，看 IP/MAC/状态）。列表底部还有作用于所有非 VIP 主机的：全部断开、全部恶搞、全部恢复、恶搞节奏（Troll Timing，断/通各持续多久，1-300 秒）、重新扫描。需要 WiFi 连接，没连会提示你连。仅限自有或授权设备，国内对他人使用违法。

**监听 TCP（Listen TCP）**：在指定端口监听进来的 TCP 连接，让设备当服务器处理客户端通信。

**TCP 客户端（Client TCP）**：让 ESP32 作为 TCP 客户端连远程服务器，可配目标 IP 和端口，双向传数据。

**SOCKS4 代理（SOCKS4 Proxy）**：Bruce 当 SOCKS4 代理，默认端口 1080，你的 App 流量走 ESP32。启动：WiFi → SOCKS4 Proxy，屏幕显示 IP 和端口，按 Esc 退。电脑上用 `curl -x socks4://<esp32_ip>:1080 http://example.com`，或用 proxychains 在配置里写 `socks4 <esp32_ip> 1080` 再 `proxychains <命令>`。注意发命令的设备和 ESP32 要在同一个网络。

**TelNET / SSH**：连 TelNet / SSH 服务器执行远程命令。这两个官方写得很短（就一句话），更深入的用法标"官方未详述"。

**DPWO-ESP32**：搜某些路由器运营商的默认凭据（官方给了项目链接）。

**嗅探器（Sniffer）**：用原始监控模式把 `.pcap` 存到 SD 卡，也可以只存 EAPOL/握手包，还能停止向之前探测到的信标猛发取消认证包。

**信道分析仪（Channel Analyzer）**：混杂模式下在 1-11 信道跳，估算每个信道有多忙，画柱状图显示负载百分比、峰值和信号表。上下键改每信道停留时间（150-1000ms），久一点更准，短一点扫得快。

**干扰检测（Jam Detect）**：监视每个信道的取消认证/解除关联帧速率，超过阈值就报警（这就是别人对你做干扰/取消认证攻击时的表现）。上下键改阈值（每秒 5-250 个取消认证包），默认 10。

**扫描主机（Scan Hosts）**：按子网掩码对当前网络做 ARP 扫描（相当于 arp -a），列出所有在线主机，再选主机做指定端口的 TCP 扫描（20/21/22/23/25/80/137/139/443/3389/8080/8443/9090 等）。选中目标后可：主机信息（Host Info，发现开放端口）、SSH 连接（SSH Connect）、站点取消认证（Station Deauth，朝这台设备刷取消认证帧）、ARP 欺骗（ARP Spoofing，给主机和网关发假 ARP 响应造成通信中断，是利用二层漏洞做中间人攻击的第一步）、ARP 投毒（ARP Poisoning，用随机 MAC 给所有主机和网关发假 ARP 响应，可能让全网混乱、所有设备找不到网关）、DHCP 耗尽（DHCP Starvation，用随机 MAC 的 DHCP 发现包淹没网络耗尽地址池，让新客户端拿不到地址）、MAC 泛洪（MAC Flooding，用随机源 MAC 的帧填满交换机 MAC 表）。需先连 WiFi。带攻击字样的仅限自有或授权设备，国内对他人使用违法。

**Wireguard**：想用 Cardputer 连 WireGuard 隧道，把你的 WireGuard `.conf` 文件放到 SD 卡根目录、命名为 `wg.conf`。不会生成 .conf 的看官方 WireGuard 快速上手文档。

**Responder**：知名的基础设施渗透工具（Responder），Bruce 这里做的是它的 LLMNR 投毒功能（官方致谢了贡献者）。仅限自有或授权设备，国内对他人使用违法。

**Brucegotchi**：一个"多合一"玩意，同时干好几件事——Pwngrid 轰炸、在不同信道对附近 WiFi 做取消认证、收集并保存握手包（EAPOL）。仅限自有或授权设备，国内对他人使用违法。

**WiFi 密码恢复（WiFi Pass Recovery）**：用你选的字典恢复 WiFi 密码，拿一个抓到的握手包，用字典里的密码一个个试，试对就显示。用法：WiFi → Wifi Password Recovery → 选字典 → 选握手包（.pcap/.cap）→ 等它试 → 找到了就显示。注意：必须是有效的抓到的握手包；字典放 `/wordlists`，握手包放 `/BrucePCAP`；随时按 SEL 停；字典要你自己手动放进去。这是暴力破解——仅限自有或授权设备，国内对他人使用违法。

### WiFi → Config（配置）

**改 MAC（Change MAC）**：显示当前 MAC 是默认的还是自定义的，可：恢复默认 MAC（Default MAC，清掉自定义回到硬件地址）、设置 MAC（Set MAC，按 XX:YY:ZZ:AA:BB:CC 格式输入）、随机 MAC（Random MAC，生成一个）。自定义 MAC 存进 bruce.conf。

**添加/删除恶意 WiFi（Add/Remove Evil Wifi）**：把某个 SSID 加进列表，开 Evil Portal 时能直接选；删除就是移除之前加的。

**SSH/Telnet 日志（SSH/Telnet Log）**：开关 SSH 和 Telnet 的会话记录。开了且有 SD 卡，每次会话写到 `/Bruce/Terminal/` 下，命名 `<协议>-<主机>_<n>.log`，头部记录协议、主机、用户、端口。

**恶意 WiFi 设置（Evil Wifi Settings）**：
- 设置网关 IP（Set Gateway IP）：选 Evil Portal 网关地址——`172.0.0.1`、`192.168.4.1` 或自定义。
- 密码模式（Password Mode）：抓到的密码写进日志时记多少——`Save 'password'`（完整）、`Save 'p******d'`（首尾字符）、`Save '*hidden*'`（不记）、`Save length`（只记长度）。
- 重命名 /creds（Rename /creds）：改列出所抓凭据的端点，默认 `/creds`。
- 允许 /creds 访问（Allow /creds access）：允许/禁止通过门户读凭据列表。
- 重命名 /ssid（Rename /ssid）：改设置门户 SSID 的端点，默认 `/ssid`。
- 允许 /ssid 访问（Allow /ssid access）：允许/禁止通过门户改 SSID。
- 显示端点（Display endpoints）：门户运行时是否在设备屏幕上显示这些端点。

**隐藏网络（Hidden Networks）**：开关网络扫描是否包含隐藏 SSID。

---

## 二、BLE 蓝牙

入口：主菜单 → BLE。官方定位是"和 BLE（低功耗蓝牙）相关的功能"。

**断开 BLE（Disconnect BLE）**：BLE 当前激活时用来断开，官方说无需多解释。

**媒体命令（Media Commands）**：控制手机的多媒体功能（基本所有安卓机都能用）：截图、播放/暂停音乐、停止播放等。仅限自有或授权设备，国内对他人使用违法。

**BLE 扫描（BLE Scan）**：扫描附近的 BLE 设备。

**BadBLE**：模拟键盘，向已配对设备投放 DuckyScript 脚本（BadUSB 的蓝牙版）。注意：设备必须事先配对好才能用；断开 BLE 后要重启设备才能再用这个功能。仅限自有或授权设备，国内对他人使用违法。

**BLE 轰炸（BLE Spam Features）**：
- iOS 轰炸：AirPods Pro 和 Apple TV 弹窗轰炸；旧版 SourApple（iOS 崩溃利用）；旧版 AppleJuice（iOS 配对轰炸）。
- Windows 轰炸：SwiftPair 配对通知，支持自定义名字。
- 安卓轰炸：Google FastPair 配对通知。
- 三星轰炸：Galaxy Watch / Galaxy Buds 配对通知。
- 全部轰炸（Spam All）：按顺序轮流跑所有协议（安卓→三星→Windows→AppleTV→AirPods→SourApple→AppleJuice）。
- 自定义轰炸（Custom Spam）：用 HID 服务广播任意设备名。
- iBeacon：模拟苹果 iBeacon/AirTag，可用 Beacon Locator 这类 App 追踪，还能估算距离。

以上 BLE Spam 全部：仅限自有或授权设备，国内对他人使用违法。

**BLE Suite（蓝牙安全测试套件）**：官方说这是一个"全面的 BLE 安全测试平台"，提供侦察、协议利用、后期利用能力；成功率取决于目标设备的固件和补丁级别，现代/已打补丁的设备能抵抗大部分攻击。
- 侦察：快速漏洞扫描（测 HFP 的 CVE-2025-36911 和 FastPair 漏洞）、深度设备画像（完整服务枚举+特征分析）。
- 攻击套件：FastPair 套件（内存破坏、状态混淆、加密溢出、弹窗轰炸）、HFP 套件（CVE-2025-36911 测试、建立连接、完整攻击链、HID 支点）、音频套件（AVRCP 劫持、音频栈崩溃、电话注入）、HID 套件（按键注入、DuckyScript、针对特定系统的利用）。
- 高级攻击：内存破坏（多种 FastPair 利用技术）、DoS（连接泛洪、广播轰炸、协议模糊测试）、载荷投放（DuckyScript 注入、PIN 暴力破解、认证绕过）。
- 链式攻击：通用攻击链（按探测到的服务自动尝试 HFP→HID→FastPair）。
- 智能功能：扫描时自动识别 HFP/FastPair 服务、上下文感知的攻击建议、无缝支点链（HFP→HID）、按 RSSI 排序设备。
- 用法：主菜单进 BLE Suite → 选攻击类型 → 扫附近 BLE 设备 → 选目标 → 执行。结果显示在屏幕上，有 SD 卡会记录。

BLE Suite 全部：仅限自有或授权设备，国内对他人使用违法。

---

## 三、RF 射频（Sub-GHz）

入口：主菜单 → RF。官方：用 CC1101 模块可以做很多 RF 功能——监听射频信号、回放保存的信号、看频谱。

**需要的模块（Module）**：要 CC1101 模块才能用这些功能，有些设备内置了 CC1101。**你的 ADV 已经配了 CC1101 帽（cs=5 / io0=15），这章大部分能用；S3 需要外接 CC1101 模块。** 官方支持列表：M5Stack RF433R/RF433T（固定 433MHz、只支持 ASK/OOK、好接）、CC1101 SPI 模块（多频率多调制、接线复杂）；非官方 FS1000A 发射+XY-MK-5V 接收（固定 433MHz、只 ASK/OOK）。HC-11、HC-12、LoRa 模块不支持/不能用。默认引脚 Tx=GROVE_SDA、Rx=GROVE_SCL。有些模块距离差，改天线能改善。

**扫描/复制（Scan/Copy）**：扫描并复制 ASK/OOK 调制的 RF 信号，从默认频率（433MHz，M5 RF433R 和 FS1000A 常用）开始。
- 模式（Mode）：解码（Decode，用 RCSwitch 解码器尝试解码）、RAW（显示 RCSwitch 库拿到的原始信号）。
- 过滤（Filter）：代码（Code，解码模式下只显示解码信号，噪声环境更可靠）、全部（All，解码和原始都抓）。
- 回放（Replay）：发送 Bruce 最近抓到的信号。
- 保存（Save）：把信号存成 `.sub` 文件到 `./BruceRF` 目录（LittleFS 或 SD 卡）。
- 仅 CC1101 菜单：范围（Range，选扫描频率或一个范围来侦测频率）、阈值（Threshold，扫描灵敏度，-60 更严格更精确、-80 更宽泛误差大）。

**录制原始信号（Record Raw）**：用 ESP32 RMT 驱动录 RAW 信号并显示，检测到最小输入信号就开始录。用 CC1101 可选录制频率。这里可以保存和回放信号。

**自定义 SubGhz（Custom SubGhz，兼容性有限）**：发送 `.sub` 文件里的信号（Bruce 存在 BruceRF 里的或从网上下的），支持 Keeloq 解码。

**频谱类**：频谱（Spectrum，检测到 RF 就显示波形）、RSSI 频谱（RSSI Spectrum， movimento 图表显示）、方波频谱（SquareWave Spectrum，按信号时序显示方波）、瀑布图（Spectogram，指定频率范围的水印频谱）。

**监听（Listen）**：官方写了 TODO，未详述。

**Bruceforce**：官方写了 TODO，未详述（从名字看是 RF 暴力破解方向，但官方没写内容，不编）。

**干扰器-间歇（Jammer Intermittent）**：在输出上启动 PWM 信号干扰，不损坏发射器，用收音机听该频率能听到"weeeoooooiiiiiioooooeeee"的声音。仅限自有或授权设备，国内对他人使用违法。

**干扰器-全开（Jammer Full）**：在输出上启动完整方波信号，干扰 433MHz 附近（用 CC1101 时是 Config 里设的 RF 频率）的射频频谱。仅限自有或授权设备，国内对他人使用违法。

**配置（Config）**：RF TX/RX 引脚（用 M5Stack、FS1000A 等单引脚模块时在这选引脚）、RF 模块（M5 RF433T/R 或非官方模块；CC1101——StickCPlus 1.1/2 会给你两个选项：CC1101(legacy，总线上只用 CC1101) 和 CC1101(Shared SPI，和 SD 卡共享 SPI 总线，但要加一个晶体管)）。

**像 Flipper 一样回放载荷**：Bruce 能发送类似 Flipper Zero Subghz 数据库里的原始格式。

**发送 .sub 文件的 4 种方法**：① RF 菜单里的 Custom SubGhz App；② Files 菜单里的 SDCard/LittleFS 文件管理器；③ WebUI 点图标；④ 串口命令，如 `subghz tx_from_file OpenGate.sub`。

---

## 四、RFID / NFC

入口：主菜单 → RFID。官方：用内置、外接 RFID 模块、Chameleon Ultra 或 PN532 来读/写/复制/模拟。

**先懂名词**：RFID（射频识别）用电磁场自动识别和追踪贴在物体上的标签；NFC（近场通信）是 RFID 的一个子集，距离更近（几厘米），适合非接触支付、设备间数据共享、智能门禁。标签分三类：可写标签（能改数据，但通常不能写 Block 0——那里放厂商数据或唯一标识）、可克隆标签（克隆会复制标签信息，有安全风险，常需要写 Block 0，得用支持的可克隆卡）、可模拟标签（用 ST25R3916 几乎能模拟所有标签/协议/标准；用 PN532 目前只能模拟 NDEF 和 ISO/IEC 1443-4 标签）。

**常见卡类型**：MIFARE Classic 1k/4k（13.56MHz，1KB/4KB，门禁/交通/会员常用，官方给了可克隆版链接）、NTAG 系列（NTAG213/215，13.56MHz，手机可读的 NDEF 记录）、EM4100 和 T5557（125kHz，低频门禁、工牌、钥匙扣、资产追踪）。

**支持的模块**：
- 13.56MHz：M5Stack RFID2 模块、MFRC-522（走 I2C，配置里选 M5 RFID2）、PN532（I2C/SPI/BLE）、ST25R3916（SPI 或 I2C）。
- 125kHz：RDM6300。

**功能**：
- 13.56MHz：读、写、克隆、模拟、写 NDEF 记录（仅 NFC 标签）、擦除、存文件、读文件——官方都打了勾。
- 125kHz：读、存文件——官方打了勾（这一页到这就结束了，其余官方未详述）。

**你的设备**：ADV 和 S3 都没有内置 RFID，要买模块（推荐 PN532 或 ST25R3916，按你要玩的频段选）。仅限自有或授权设备，国内对他人使用违法（门禁卡尤其别乱克隆）。

---

## 五、红外 IR

入口：主菜单 → IR。官方：各种红外功能，包括 TV-B-Gone、收发红外命令。

**支持的模块**：多数设备内置红外发射器；也支持 M5Stack Mini 红外收发单元（更好接）；非官方的 KY-005（发射）、KY-022（接收）——这些 KY 模块在 3.3V 板上可能要改才能有理想距离；Elecrow 的 Arduino 红外模块在 3.3V 下直接好用；树莓派红外帽（3.3V 设计，未测试但应该能用）；LOLIN D1 IR Shield（要焊接）；DIY 板。不支持：YT-IRTM（串口连接、只支持 NEC 协议）、Flirc 和其他 USB 接口的红外收发器。默认引脚：TX 用内置 LED、RX 用 GROVE_SCL。官方还"求"不同红外模块的距离对比数据。

**功能**：TV-B-Gone（发红外信号关掉各种屏幕——就是那个"关掉全世界电视"的玩法）、自定义红外（Custom IR，发 LittleFS 或 SD 卡文件里的自定义红外码）、红外读取（IR Read，读取并解码进来的红外信号）。**你的 ADV/S3 都有内置红外发射，这章直接用。**

**像 Flipper 一样回放 .ir 文件**：`.ir` 文件官方在 firmware 仓库 sd_files/infrared 目录，Flipper-IRDB 仓库也有很多。发送的 4 种方法：① IR 菜单里的 Custom IR App（单条选命令）；② Files 菜单的文件管理器（发全部命令）；③ WebUI 点图标（发全部）；④ 串口命令如 `ir tx_from_file AC_LG_SX122CL_off.ir`（发全部）。

---

## 六、NRF24 2.4G

入口：主菜单 → NRF24。官方：用 NRF24（或 GT24）模块干扰 2.4GHz 信号并查看频谱。需要 NRF24 模块，有些设备内置。**你的 ADV/S3 都没内置，要外接 NRF24 模块。**

模块选型：GT24（用外置天线时要拆掉某个元件以获得最佳性能，官方有图）、GT24 Mini（想用外置天线时这个可能更好）。接线图官方按设备给了（StickC、StickS3、Cardputer、Cardputer Adv 都有 CC1101/NRF24 接线图）。

**干扰功能**：仅限自有或授权设备，国内对他人使用违法。这一页功能正文官方写得很少（主要是模块和接线），具体 NRF24 有哪些干扰子菜单官方未详述。

---

## 七、FM 收音/发射

入口：主菜单 → FM。官方：用 Si4713 模块在 76-108MHz 发射音频。

**需要的模块**：Si4713，官方确认能用的有 Adafruit Si4713 和 CJMCU-4713。**你的两块设备都要外接这个模块。**

**音频输入**：目前音频通过 3.5mm（P3）线传输，需要一个外部设备（比如手机）通过 P3 线把音频送进 FM 发射器——例子就是手机用 P3-P3 线连到发射器放音乐。

**接线**：Si4713 的 RST 接 ATTENTION，SCL 接 Grove G33（M5StickC）/Grove G1（Cardputer），SDA 接 G32/G2，GND 接 GND，VIN 接 5V。注意：要先开机，再用一根线碰 RST 脚并快速点一下 GND 来激活复位（或用按钮/电阻）。

**功能**：
- 标准广播（Broadcast Standard）：把 Si4713 的声音发到选定频率，先选十位（80/90/100MHz），再选个位（81/82/83/84MHz），最后选小数（81.1/81.2/81.3MHz）。开始广播后可以退出菜单干别的，广播在后台运行。有自动模式。
- 保留频段广播（Broadcast Reserved）：和标准广播一样，但在保留频段 76-87.5MHz。**官方标了 Danger：视国家而定可能违法，仅供教育目的。** 仅限自有或授权设备，国内对他人使用违法。
- 停止广播（Broadcast Stop）。
- FM 频谱（FM Spectrum）：官方标"Work in progress（进行中）"，显示给定频率的噪声频谱，有自动模式。
- 劫持 TA（Hijack TA）：官方标 Danger + 进行中——劫持交通广播电台让周围车的收音机自动开机并设定频率；目前广播能工作、TA 标志已设，但汽车收音机自动开机和切换还不管用，频率固定在交通信息台 107.7MHz。**仅限自有或授权设备，国内对他人使用违法。**
- 自动模式（Auto Mode）：Si4713 监听所有频率，选噪声最小的那个（即空闲电台）。

---

## 八、GPS

入口：主菜单 → GPS。需要 GPS 模块，有些设备内置，也能外接 UART 口。**你的两块设备都要外接 GPS 模块。**

**Wardriving（驾驶扫描）**：连了 GPS 模块就能用 Bruce 做 wardriving，生成能上传到 WiGLE 的 .csv。WiGLE 是全球收集并绘制 WiFi 和蜂窝网络数据的在线平台。用法：在 WiGLE.net 注册账号 → 加入名为"Bruce"的小组 → 在 WiGLE 账户页选 API Token 复制"Encoded for use"里的整串（别分享）→ 把 token 粘到 SD 卡根目录 bruce.conf 的 `wigleBasicToken` 行 → 菜单 Others > SD Card > BruceWardriving > 时间戳.csv → 选"WiGLE Upload" → 选 WiFi → 等上传完。也可以把 .csv 拷出来到 WiGLE 网站上传。官方提示：WiGLE 的 SSID 统计页能看到全球最常用的 WiFi 名字，可以给 Evil Portal 提供灵感。

**GPS 追踪器（GPS Tracker）**：坐标一变化就记录设备 GPS 坐标，生成的 .csv 可以用地图网站/软件提取并画出轨迹。

---

## 九、时钟 Clock

入口：主菜单 → Clock。官方很短：连上 WiFi 同步后，在屏幕上显示当前时间。时间格式和同步设置在 Config 菜单里改（见配置章）。官方未详述更多。你的 ADV/S3 都能用。

---

## 十、Connect 连接

入口：主菜单 → Connect。官方：Bruce 设备之间通过 WiFi 通信。

**发送/接收文件（Send/Receive File）**：两台 Bruce 之间通过 WiFi 传文件。一台设为"接收（Receive）"模式，另一台发文件。**这是给 ADV 传文件的实用途径（WebUI 在 ADV 上起不来时）。**

**发送/接收命令（Send/Receive Command）**：两台 Bruce 之间通过 WiFi 收发串口命令。一台设为接收，另一台发命令。

---

## 十一、文件管理 Files

入口：主菜单 → Files。官方列了四个子项：SD、LittleFS、WebUI、Mass Storage，但正文只详述了后两个。

**WebUI**：能管理文件/文件夹、看设备屏幕、执行串口命令、运行 IR/RF/BadUSB 这类载荷。**但你的 ADV 无 PSRAM + WiFi + SD 内存不足，WebUI 基本起不来，传文件改用 Connect 或串口。**

**大容量存储（Mass Storage）**：把设备模拟成 USB 存储设备，通过 USB 访问 SD 卡或 LittleFS 里的文件。

**SD 和 LittleFS 两项**：官方页面只列了名字，具体文件操作未详述（实际用就是文件浏览器，可运行 .ir/.sub/.js 等）。标"官方未详述"。

---

## 十二、配置 Config

入口：主菜单 → Config。官方：这一菜单包含很多设置，有的跟设备有关，有的跟功能有关。

**显示与 UI（Display & UI）**：亮度（100/75/50/25/1%）、变暗时间（10/20/30/60 秒或禁用）、方向（默认/横屏180°/竖屏+90°/竖屏-90°）、UI 颜色（内置配色，或自定义 RGB565 的主色/次色/背景色，或反色）、UI 主题（从 SD 卡/LittleFS 加载，或恢复默认）。

**LED 配置**：LED 颜色（内置或自定义 RGB）、LED 效果（纯色常亮、呼吸、色彩循环、色轮、追逐、带尾迹追逐；速度 1 慢-10 快，可同步编码器；方向顺时针/逆时针）、LED 亮度（关/10/25/50/75/100%）、LED 闪烁开关（某些通知是否闪）。

**音频配置**：声音开关、音量。

**系统配置（System Config）**：
- 瞬时启动（InstaBoot）：跳过开机画面和声音。
- WiFi 启动时连接（WiFi Startup）：存了凭据就开机自动连已知网络。
- 启动应用（Startup App）：开机启动哪个——无、Brucegotchi、时钟、自定义 SubGHz、GPS 追踪器、JS 解释器、大容量存储、PN532 BLE、PN532 UART、嗅探器、Wardriving、WebUI。
- 隐藏/显示应用（Hide/Show Apps）：选主菜单里显示哪些应用。
- 时钟：NTP 设时区（连 WiFi 时同步）、手动设时间、夏令时开关、12/24 小时制。
- 高级（Advanced）：切换 BLE API；网络凭据（配 AP 模式的 SSID 和密码）；BadUSB/BLE（键盘布局、按键间隔毫秒、是否显示输出）；恢复出厂设置（Factory Reset，所有配置数据重置——代价：会清空配置）。

**电源（Power）**：深度睡眠（省电）、睡眠、重启、关机。

**安装应用商店（Install App Store）**：没装时能装，需连 WiFi。装好后从 `JS Interpreter -> Tools` 找到应用商店。

**开发者模式（Dev Mode）**：给开发者和高级用户的特殊菜单，配硬件接口、切串口模式。**激活方法：在主菜单滚动 5 次。** 里面有 I2C 查找、各模块引脚配置（CC1101/NRF24/LoRa/W5500/SD 卡/I2C/UART/GPS 引脚）、串口切 USB 或 UART、禁用开发者模式。

**关于（About）**：固件版本、内存、网络、存储、屏幕、GPIO、电池信息。

---

## 十三、其他 Others

入口：主菜单 → Others。官方：不属于其他菜单的功能都在这。

**二维码（QRCodes）**：显示 Bruce AP 或任意字符串的二维码，可在 bruce.conf 里添加。

**Megladon**：官方原话"变成 Bruce，吃掉海里所有的鱼！"——一个游戏（致敬《大白鲨》的主题）。官方未详述玩法。

**麦克风频谱（Mic Spectrum）**：显示设备麦克风拾取到的音频频谱。

**麦克风录音（Mic Record）**：录设备麦克风的声音，存成 `.wav` 文件。

**BadUSB**：支持 DuckyScript 载荷。用法：写好载荷上传（可用 WebUI）→ 选 BadUSB 菜单项 → 浏览到文件 → 连上设备就开始播放脚本。其他触发方式：Others 菜单里的 SD/LittleFS 文件管理器（选 .txt）、WebUI 点图标、串口命令 `badusb run_from_file HelloWorld.txt`。StickC/Core/Core2 上用 BadUSB 需要 CH9329（官方给了接线图）。**你的 ADV/S3 都是 ESP32-S3，支持 BadUSB。** 仅限自有或授权设备，国内对他人使用违法（插到别人电脑上执行脚本属入侵行为）。

**USB 键盘（USB Keyboard）**：把 Bruce 当 USB 键盘连到另一台设备用。

**点击器（Clicker）**：USB 鼠标自动点击，可调点击间隔，通常用来在一些点击游戏里作弊。

**iButton**：读写复制 iButton 信息，官方给了接线图。

**定时器（Timer）**：设时分秒倒计时，时间到响铃并关闭。

---

## 十四、JS 解释器 JS Interpreter

入口：主菜单 → JS Interpreter。官方：让你用 JavaScript 写应用或游戏。

**示例脚本**：官方在 firmware 仓库 sd_files/interpreter 目录给了现成的。

**上传脚本**：把脚本放进 `/BruceJS` 文件夹，就会出现在 JS Interpreter 菜单里。用 WebUI 上传。注意：只能传 `.js` 文件；如果有 TypeScript（`.ts`），要先编译成 `.js`。

**写脚本**：更多文档官方指向 interpreter 页（模块有 core 的 console/device/dialog/display/globals/keyboard/math/notification/runtime/storage，hardware 的 audio/badusb/gpio/i2c/ir/mic/rfid/serial/subghz/wifi 等）。这一页本身没展开，标"官方未详述细节"。

**ProtoPirate**：见下章。

---

## 十五、ProtoPirate（一种 RF 协议引擎/应用）

入口：完整固件里直接在 **RF → ProtoPirate**，不需要 JS 文件。官方特别注明：这一页记录的是 firmware PR #2979 里**提议的实现，不是已发布的稳定版**。它和 Scan/copy 共用 Bruce beta 的原生 RF 协议引擎。默认可模拟（emulation），发送需要明确确认。

**两个前端**：原生 App 存到 `/BruceRF/ProtoPirate/`；可选的 `ProtoPirate.js`（复制到 `/BruceJS/ProtoPirate.js` 用 JS 解释器打开）存到 SD 的 `/subghz/ProtoPirate/`，需要匹配的固件（老 RX1 二进制不够）。两者读文件前都检查 256KiB 输入上限。LITE 版不含此功能。

**协议库**：合并目录有 92 个条目（66 beta + 26 ProtoPirate），其中 83 个是源文件不是 83 个协议；编解码器只实现一份，由共享服务分发。全 PSRAM 版允许 8192 个 RMT 符号做更长抓包，抓包列表有 200kB 上限。10 个 beta 回调是占位符，正确列为仅接收（SecPlus_v2、Somfy_Telis/Keytis、CAME_Atomo、Nice_Flor_S 和 5 个 TPMS 条目）。Fiat V2、Ford V3、Scher-Khan 在锁定的上游源码里没有编码器。

**已实现**：实时抓包（4 个标准 AM/FM 预设）、选频/跳频、解码保存的 RAW 和 .sub 文件、有限历史、文件浏览、保存、时序分析、整流 RAW 回放、协议模拟（按钮/计数器编辑、每次明确发送后计数器自动前进）。26 个解码模块、23 个编码模块。抓包保留有符号时序、多行 RAW 和截断元数据；截断抓包和已知校验失败不作为有效模拟输入。

**当前限制**：不是完整的 Flipper 功能对齐，也不是生产认证版。设备加密密钥库加载、暴力破解恢复、型号数据库、远程分析器、F4/本田专用射频预设都没移植；加密帧可能解不出。固定信号的接收修正（Kia V1/V2、Ford V0 的曼彻斯特位问题和保存字段问题）已在软件层修好并通过回归测试，但官方强调这是合成软件验证，不是独立物理信号验证。构建环境没有硬件测试条件，官方列了一堆上板验证清单（冷启动、SD 读写、CC1101 收/放/模拟、NRF24 通信、EMV 读卡、各模块反复切换）。

**验证状态**：软件层过了很多测试（ASan/UBSan 下的原生 API 检查、 Chrysler 解码检查、JS 前端 mock 场景等），有报告者用自己运行原版 ProtoPirate 的 Flipper 收到了这个 Bruce 构建发出的信号（仅针对测过的那个信号，不代表车真的接受了命令）。**对你的意义：这是 beta/提议功能，别当稳定工具用；你 ADV 的 1.17-zh 中文包大概率不含这个新的原生 ProtoPirate，能用的话也是老的 JS 版。**

---

## 十六、LoRa

入口：主菜单 → LoRa。官方：Bruce 设备之间做简单聊天。**需要 LoRa 模块（SX1276 或 SX1262）。** 只能和同样是 Bruce 的设备通信，不能和 Meshtastic、Meshcore 等其他 LoRa 实现互通。你的两块设备都没内置 LoRa，要外接。

---

## 十七、以太网 Ethernet

入口：主菜单 → Ethernet。官方：Bruce 支持 W5500 以太网 SPI 卡，做一些二层和三层攻击。**需要 W5500 模块。**

功能：
- 扫描主机（Scan Hosts）：对网络做 ARP 扫描，还能用主机信息功能扫单台主机的所有端口。
- SSH 连接（SSH Connect）：尝试用 SSH 连进主机。
- ARP 欺骗（ARP Spoofing）：给主机和网关发假 ARP 响应造成通信中断，是用二层漏洞做中间人攻击的第一步。
- ARP 投毒（ARP Poisoning）：用随机 MAC 给所有主机和网关发假 ARP 响应，可能让全网混乱、所有设备找不到网关。

带攻击字样的仅限自有或授权设备，国内对他人使用违法。

---

## 十八、怎么操作这台设备（控制方式）

### 用户界面 UI（User Interface）
屏幕顶部是状态栏，从左到右显示：时间（如有）、WireGuard 连接状态、GPS 激活、蓝牙连接、WebUI 激活、WiFi 连接、SD 卡挂载、电量百分比+指示条+充电绿框（如有）。下半屏是主界面。

不同设备操作方式不同：
- M5Stack Sticks：侧边键左/右=上一个/下一个（长按上一个键=关机），M5 键=确认/选择。
- T-Embed：编码器滚轮左/右、编码器按键确认、侧边键返回（长按=深度睡眠）。
- **Cardputer（你的 ADV）：方向键左/右，Enter=确认，Esc=返回，还有键盘快捷键。**

### 键盘快捷键（Keyboard Shortcuts，仅 Cardputer）
在主菜单时：`i`=红外码，`r` 或 `s`=RF 码，`b`=BadUSB，`w`=WebUI，`f`=SD 卡文件管理器（如有），`l`=LittleFS 文件管理器。不在主菜单时这些快捷键禁用。文件选择器里按首字母跳到文件，左右键翻整页。可以在 `/shortcuts.json` 自定义，右侧动作串可以是任意支持的串口命令，大小写字母算不同键、符号也支持。官方给了示例（如 `"1": "rf tx_from_file BruceRF/plug1_on.sub"`）。

### 串口（Serial）
Bruce 接受串口命令输入。支持的命令：ir、subghz、music_player、say、led、power、clock、screen、color、tone、gpio、i2c、storage、settings、factory_reset、badusb、js、crypto、uptime、date、free、info、webui、loader。多数兼容 Flipper Zero CLI。

发送方式：网页终端（Spacehunh Serial Terminal、ESPConnect）、Arduino IDE 串口监视器/Putty、bash（如 `echo "say My name is Bruce" | busybox microcom -s 115200 /dev/ttyACM0 -t 1000`）、Python 脚本、手机 App（SerialManager、Serial USB Terminal）、WebUI 的 Serial Cmd 按钮、curl（`curl -XPOST "http://bruce.local/cm" -d "cmnd=say My name is Bruce"`）。串口参数：115200、8 数据位、1 停止位、无校验、无流控。

常用命令举例：`ir rx`（读红外）、`ir tx NEC 04000000 08000000`（发 NEC 码关 LG 电视）、`ir tx_from_file AC_LG_SX122CL_off.ir`（发文件里的红外）、`subghz tx_from_file plug1_on.sub`（发 RF）、`subghz tx 445533 433920000 174 10`（发自定义 RF）、`say 文字`（文字转语音，需喇叭）、`music_player`（播放音乐）、`tone`（蜂鸣）、`power sleep/off/reboot`、`gpio mode/set/read`、`i2c`（扫 I2C 设备）、`storage list/remove/read`（文件操作）、`settings`（看设置）、`settings RfModule 1`（改模块设置）、`factory_reset`（恢复默认）。注意：LittleFS 上文件名区分大小写且不能含空格/转义符。

### WebUI
启动：主菜单 → Files → WebUI，选"我的网络（My Network，用当前 WiFi 或提示连接）"或"AP 模式（AP Mode，设备自建 WiFi）"。然后浏览器打开 `http://bruce.local` 或屏幕显示的 IP。默认账号 `admin`、密码 `bruce`（可在 WebUI 设置里改）。

功能：用 Navigator 看设备屏幕、管理 LittleFS 和 SD 卡文件（上传文件/文件夹、新建文件/文件夹、运行、下载、重命名、删除）、用编辑器编辑文本文件、运行 .ir/.sub/.js、执行串口命令。Navigator 右侧按钮：导航、确认、长按、返回、上一个/下一个；也可用键盘（方向键导航、Backspace 返回、Enter 确认、M 长按、PageUp/PageDown 翻页、Escape 关闭、R 刷新）。编辑器快捷键像 VS Code：CTRL+S 保存、ALT+ENTER 运行、CTRL+/ 注释、TAB/SHIFT+TAB 缩进。设置里能改账号密码、切换导航遮罩、重启。开机自启：Config → Startup WiFi 开启 + Config → Startup App 设为 WebUI。**再次提醒：你的 ADV 因无 PSRAM + WiFi + SD 内存不足，WebUI 基本起不来，别在这上面耗时间。**

### 无头模式（Headless Mode）
设备没屏幕没按键也能用。设置：串口连上设备 → 发 `wifi add 网络名 密码` 连 WiFi → 发 `webui` 启动 WebUI → 发 `info` 看分配到的 IP → 浏览器用这个 IP 连 WebUI。

---

## 十九、外接模块速查

- **CC1101**（RF 射频必需）：低功耗 sub-1GHz 收发模块。用前关机接好线，开机后进 `RF → Config → RF Module` 选 "CC1101 on SPI"；报 "CC1101 not found" 就关机查线。可设自定义频率（300-348 / 387-464 / 779-928 MHz），留空或非法会回到默认 433.92MHz；这个频率只影响接收和干扰，从 .sub 文件发送永远用文件里写的频率。**ADV 已配（cs=5/io0=15）。**
- **NRF24 / GT24 / GT24 Mini**（NRF24 2.4G 干扰必需）：2.4GHz 低功耗收发，用于扫频和干扰。GT24 用外置天线要拆元件，GT24 Mini 更适合外接天线。
- **SD 卡模块**：给没有内置读卡器的设备加 SD 卡支持，官方给了 StickC、StickS3 接线图。ADV 内置 SD。
- 其他官方模块页还有 CH9329 USB HID、GPS、Micro SD Sniffer、W5500 以太网模块（本手册正文已覆盖用法，接线图在 wiki 对应页面）。

---

## 二十、配套手机/电脑 App 与安装

**两个配套 App**（独立项目独立发行）：
- **Bruce App**：桌面（Linux/Windows/macOS）和安卓。刷固件、跑串口命令、实时镜像设备屏幕。下载：Linux `BruceApp-linux-x86-64-latest.zip`、Windows `BruceApp-windows-latest.zip`、macOS `BruceApp-macos-latest.zip`、安卓 `signed-bruce-app-release.apk`。
- **Bruce Remote for iOS**：iPhone，走低功耗蓝牙连接，镜像屏幕+方向盘操控真实固件菜单，还有 IR/Sub-GHz/NFC 抓放、文件管理、离线抓包库和社区应用商店。下载 `Bruce-app-ios.ipa`。官方说正准备上架 App Store、Google Play、F-Droid，之前先用 GitHub Release 下载。iOS 的 .ipa 没签名，要用自己的签名身份装（Sideloadly/AltStore 免费 Apple ID 装的 7 天过期要重装，或 Xcode 16+ 编译）。

**安装 Bruce 固件**（How to Install）：① 官方 Web Flasher（最简单）；② Bruce App；③ Launcher（刷一次后可 OTA 更新）；④ M5Burner（在设备类别里搜 Bruce 点 Burn，官方版由 "owner" 上传且有照片）；⑤ 命令行 esptool.py（`esptool.py --port /dev/ttyACM0 write_flash 0x00000 Bruce_device_version.bin`）。你已经在用中文包，这章给你参考。

---

## 二十一、常见问题 FAQ（官方原文整理）

- **怎么往 SD/LittleFS 传文件？** 用 WebUI（但你的 ADV 起不来，改用 Connect 或串口）。
- **默认密码？** AP 模式 WiFi 密码 `brucenet`；WebUI 账号 `admin`、密码 `bruce`（可在 WebUI 设置里改）。
- **红外/RF 收发不灵？** 红外要对视、不能被实物挡、太阳光会干扰；RF 全向传播但金属会挡；把收发两端凑近（<10cm）试；非官方模块检查引脚（设置里可改）；用手机摄像头看红外 LED 闪不闪、用万用表/示波器看数据脚、用另一台设备对比信号（RF 用 rtl_433、红外用 Tasmota 或 Broadlink RM4 Pro）；多数 RF 模块只支持 433MHz ASK/OOK，检查 .sub 文件或源信号兼不兼容；看串口日志有没有解码失败；有些设备用滚动码防重放，即使解码对了也放不了。
- **某个功能我的设备没有？** 查 Bruce 主页底部的兼容设备表——比如 BadUSB 只在 ESP32-S3 设备上有（你的 ADV 和 S3 都是 S3，有）。
- **板子不受支持？** 得自己做移植，看官方 Porting to Devices 文档。
- **SD 卡能放什么文件？** 官方给了一批示例（Evil Portal、NFC、红外）；RF 的 .sub 和红外的 .ir 还有两个很实用的外部来源。
- **怎么自定义 Bruce？** 在文件系统根目录放 `boot.jpg` 或 `boot.gif` 当开机图、放 `boot.wav` 当开机音；也能用 LittleFS/SD 管理器在设备上直接渲染图片。

---

## 附：你两块设备的可用性总表

| 功能 | ADV（1.17-zh，CC1101 帽） | S3（1.16.1-cn） | 需外接 |
|---|---|---|---|
| WiFi 全部 | 可用 | 可用 | 无 |
| BLE 全部 | 可用 | 可用 | 无 |
| RF（CC1101） | 可用（已配帽） | 需外接 CC1101 | CC1101 |
| RFID | 需外接 | 需外接 | PN532/ST25R3916 |
| IR | 内置 | 内置 | 无 |
| NRF24 | 需外接 | 需外接 | NRF24/GT24 |
| FM | 需外接 | 需外接 | Si4713 |
| GPS | 需外接 | 需外接 | GPS |
| 时钟/Connect/文件/配置/其他 | 可用 | 可用 | 无 |
| WebUI | 基本起不来（无PSRAM） | 需实测 | 无 |
| JS 解释器 | 可用 | 可用 | 无 |
| LoRa | 需外接 | 需外接 | SX1276/SX1262 |
| 以太网 | 需外接 | 需外接 | W5500 |
| BadUSB | 可用（S3） | 可用（S3） | 无 |

> 本手册所有攻击功能的描述均为官方原文翻译，仅供你在自有/授权设备上学习和测试。国内对他人设备使用这些功能违法，请注意法律风险。