---
permalink: vault/03-research/设备/bruce-官方功能中文手册
title: Bruce官方功能中文手册
type: note
---

# Bruce 官方功能中文手册 / Bruce Official Features Manual (Chinese)

> **内容来源 / Source**：Bruce 官方 wiki（https://wiki.bruce.computer/ ）逐页抓取翻译整理，非源码分析、非自行编写。抓取时间 2026-11-26，覆盖 30 个功能/配置页 + 首页。所有菜单项、标题、按钮、选项一律"中文 / English"并列，方便你对着屏幕找。官方没写的地方标"官方未详述 / Not documented upstream"，不臆造。
>
> **你的两块设备 / Your devices**：下文用两个代号标注可用性。**ADV** = Cardputer ADV（8MB 无 PSRAM，Bruce 中文 1.17-zh，配 **U219 帽＝M5 官方 Cap CC1101**，含 CC1101 433 射频 + ST25R3916 NFC，cs=5 / io0=15；无 PSRAM + WiFi + SD 时内存不足，WebUI 基本起不来）。**S3** = M5StickS3（8MB，Bruce-CN 1.16.1-cn）。设备全清单见 `03_Research/设备/我的设备清单.md`。需外接模块的会写清楚买哪个。
>
> **来源标注约定 / Citation convention**：每个功能末尾的"来源 / Source"指官方 wiki 页面。截图均来自该 wiki 的 assets/images 目录，已本地化到 `bruce_manual_img/`。

## 先记住这几条 / Read these first

1. **Bruce 是 ESP32 固件，主打进攻性/红队功能 / Bruce is an ESP32 firmware focused on offensive, red-team features**。官方原话：a versatile ESP32 firmware that supports a ton of offensive features focusing to facilitate on Red Team operations。它不是日常工具，是一台多功能无线安全测试设备。来源 / Source：首页 Home。
2. **名字和吉祥物来自电影《大白鲨》（Jaws）/ The name and mascot come from the movie "Jaws"**。Bruce 是一条鲨鱼，不是"布鲁斯"这个名字本身有什么特殊含义。这条是官方明确的，别再讲错版本。来源 / Source：首页 Home + 官方美术图。
3. **攻击类功能仅限自有或授权设备，国内对他人使用违法 / Attack features: only on your own or authorized devices; illegal against others in China**。本手册照官方原文完整翻译，每一项只标一句这句红线，不扩写说教。看归看，别拿别人的路由器、手机、车钥匙去试。
4. **很多功能要外接模块 / Many features need external modules**：RF 要 CC1101、NRF24 干扰要 NRF24、RFID 要 PN532/ST25R3916、GPS 要 GPS、FM 要 Si4713、LoRa 要 SX1276/SX1262、以太网要 W5500。你 ADV 已配 CC1101 帽，RF 章大部分能用；其余按章末标注买模块。
5. **官方未详述的地方直接标出来 / Upstream-undocumented items are flagged**：wiki 里写着 TODO 或空白的功能（如 RF 的 Listen 监听、Bruceforce、NRF24 具体子菜单）照实说没写，不编。

---

## 一、认识 Bruce / Getting to know Bruce

Bruce 是什么 / What is Bruce：一个多用途 ESP32 固件，支持大量进攻性功能，主要为红队（Red Team）操作提供便利。它支持多家厂商的硬件，包括 M5Stack（Cardputer 和 Stick 系列）以及 Lilygo（T-Embed、T-LoRa Pager）。

Bruce 为谁而生 / What is Bruce for：它源于社区的观察——像 Flipper Zero 这类设备让人窥见 offensive security（进攻性安全）的世界，但价格偏高；而 M5Stack、Lilygo 的硬件生态结实、模块化，可以在不被高价束缚的前提下做到更多。

![Bruce 官方横幅 Bruce banner](bruce_manual_img/bruce_banner.png)

来源 / Source：首页 Home（https://wiki.bruce.computer/ ）。

---

## 二、用户界面与操作 / User Interface & Navigation

入口 / Entry：开机即见主菜单 / main menu。

屏幕顶部是状态栏 / status bar，从左到右显示：时间（如有）/ time、WireGuard 连接状态 / connected or not、GPS 激活 / GPS active、蓝牙连接 / Bluetooth connected、WebUI 激活 / WebUI active、WiFi 连接 / WiFi connected、SD 卡挂载 / SD card mounted、电量百分比+指示条+充电绿框（如有）/ battery level %, bar, green charging border。下半屏是主界面 / main user interface。

![主菜单 Main Menu](bruce_manual_img/main-menu.png)

不同设备操作方式不同 / Navigation differs by device：

- **M5Stack Stick 系列**：侧边键左/右 = 上一个/下一个 / side buttons left/right = previous/next；长按"上一个"键关机 / long-hold previous to power off；M5 键 = 确认/选择 / M5 button = enter/select。
- **T-Embed**：编码器滚轮左/右 / encoder wheel left/right；编码器按键确认 / encoder button = enter；侧边键返回（长按进深度睡眠）/ side button = back (long-hold = deep sleep)。
- **Cardputer（你的 ADV）**：方向键左/右 / direction buttons left/right；Enter = 确认 / enter；Esc = 返回 / back；另有键盘快捷键 / keyboard shortcuts。

来源 / Source：controlling-device/user-interface。

### 键盘快捷键 / Keyboard Shortcuts（仅 Cardputer）

在主菜单时可用 / Available only on the main menu：

- `i` → 红外码 / IR codes
- `r` 或 `s` → RF 码 / RF codes
- `b` → BadUSB
- `w` → WebUI
- `f` → SD 卡文件管理器（如有）/ file manager on SD card
- `l` → LittleFS 文件管理器 / file manager on LittleFS

不在主菜单时这些快捷键禁用 / Disabled outside the main menu。文件选择器里按首字母跳到文件 / press the first letter to jump to a file，左右键翻整页 / left-right scroll whole pages。

自定义 / Customize：在 SD 卡根目录放 `/shortcuts.json`，右侧动作串可以是任意受支持的串口命令 / the action string can be any supported serial command。大小写字母算不同键、符号也支持 / uppercase and lowercase count as different keys; symbols work too。官方示例 / official example：

```js
{
    "f": "loader open files",
    "i": "loader open ir",
    "r": "loader open rf",
    "b": "loader open badusb",
    "w": "loader open webui",
    "c": "loader open config",
    "1": "rf tx_from_file BruceRF/plug1_on.sub",
    "2": "rf tx_from_file BruceRF/plug2_on.sub",
    "t": "ir tx_from_file BruceIR/tv_telefunken_power.ir",
    "l": "ir tx_from_file BruceIR/desklamp_off.ir",
    "L": "ir tx_from_file BruceIR/desklamp_on.ir"
}
```

来源 / Source：controlling-device/keyboard-shortcuts。
---

## 三、WiFi / WiFi

入口 / Entry：主菜单 → WiFi。官方定位：包含攻击、恶意门户、telnet、SSH 和 Brucegotchi 等一系列 WiFi 功能 / various WiFi functions including attacks, evil portal, telnet, SSH and Brucegotchi。ADV/S3 都用板载 WiFi，本章都可操作。

![WiFi 主菜单 WiFi Main Menu](bruce_manual_img/wifi-main-menu.png)

![WiFi 功能 WiFi](bruce_manual_img/wifi.png)

### 3.1 先讲非攻击的常用项 / Non-attack essentials

**连接 WiFi / Connect to Wifi**：连到指定网络。连上后才能用 TCP 监听器 / TCP Listener、ARP 投毒 / ARP Poisoning、站点取消认证 / Station Deauth、TelNet、SSH、扫描主机 / Scan Hosts 这些功能。这是很多 WiFi 攻击的前置动作。ADV/S3 可用。

**开启 WiFi 热点 / Start WiFi AP**：Bruce 自己变成一个接入点 / Access Point，最多 4 个客人连进来互相共享数据 / up to 4 guests to share information。

**关闭 WiFi / Turn Off WiFi**：断开并关掉无线 / disconnects and shuts the radio down。这一项只在 WiFi 已打开时出现 / only appears while WiFi is on。

**热点信息 / AP info**：显示 Bruce 当前所连网络的详情——SSID、保存的密码、能否上网、支持的 PHY 模式、信号强度、网关和本机 IP、信道和信道宽度、BSSID、由 BSSID 查出的厂商、认证模式、WPS 状态、单播和组播加密方式。只在 Bruce 作为站点连着网络时出现 / only appears while connected as a station。官方未详述更多。

### 3.2 WiFi 攻击 / WiFi Atks —— 仅限自有或授权设备，国内对他人使用违法

**目标攻击 / Target Atks**：扫描 WiFi 接入点，可选：看更多信息（MAC 和信道）/ get more info (MAC and channel)、发取消认证帧 / send Deauth frames、克隆 AP 名做恶意门户 / clone AP name and make an Evil Portal、取消认证+克隆 / Deauth + Clone、取消认证+克隆+验证 / Deauth + Clone and verify（当你想拿到某 WiFi 密码时用）。

**Karma 攻击 / Karma Attack**：官方写得最长。原理——手机想连 WiFi 时不停广播"探测请求 / probe requests"，等于喊"星巴克 WiFi 在吗？"。Karma 监听这些探测，立刻回"在，我就是那个网络"，设备信以为真连上来，你就能引它到假登录页偷密码或只做流量监控。

新代码做了什么 / What the new code does（官方要点）：

1. 嗅探探测请求 / Sniffs for probe requests：抓设备找的 SSID（"Home WiFi""Starbucks"等）。
2. 智能响应 / Intelligent response system：按指纹跟踪客户端（不只靠 MAC，因为现代设备随机化 MAC）/ tracks clients by fingerprint, not just MAC；优先处理探测过多个网络的脆弱客户端 / prioritizes vulnerable clients；限制响应频率避免泛洪 / rate-limits responses。
3. 自动开门户 / Auto Portal Launch：设备对某 SSID 表现出兴趣时自动起一个 Evil Portal 抓凭据。
4. 克隆检测 / Clone Detection：很多设备探测同一热门 SSID（如 xfinitywifi）就克隆它钓更多目标。
5. 分层攻击 / Tiered Attack System：按信号强度（近的优先）、探测过多少网络、最近是否出现排优先级。
6. 广播模式 / Broadcast Mode：从数据库主动播报常见 SSID（不再只是被动等探测）。

广播/完整模式要先在 SD 卡或 LittleFS 根目录放 `ssid_list.txt`（一行一个 SSID），官方给了约 15000 条的现成列表在 firmware 仓库 sd_files 目录。

- 主要模式 / Main Karma Modes：被动 / Passive（只听不回）、广播 / Broadcast（主动播报数据库 SSID）、完整 / Full（又听又播）。
- 攻击开关 / Attack Settings (Toggle ON/OFF)：自动 Karma / Auto Karma（自动回应探测）、自动门户 / Auto Portal（自动起假登录页）、取消认证 / Deauth（发取消认证包踢客户端）、信标 / Beaconing（发信标帧宣告网络）、握手抓取 / HS Capture（抓 WPA 握手留着以后破解）。
- 攻击策略 / Attack Strategy：克隆模式 / Clone Mode、分层攻击 / Tiered Attack（高→中→快 / High → Medium → Fast）、克隆检测 / Clone Detection。
- 信道控制 / Channel Controls：手动选信道 / Manual channel (Next/Prev)、自动跳信道 / Auto channel hopping（500-3000ms）、按活动智能跳 / Smart hop。
- 主动广播 / Active Broadcast Attack：开始/停止播报 / Start-Stop、速度 / Speed（快 Fast 200ms / 正常 Normal 300ms / 慢 Slow 500ms）、显示进度和统计 / progress & stats。
- 门户模板 / Portal Template：从 HTML 模板选（Google、路由器等）、从 SD/LittleFS 加载自定义文件、密码校验选项 / password verification option。
- 其他 / Other Features：轮转 MAC / Rotate MAC、保存探测导出 CSV/PCAP / Save Probes、查看抓取 / View Captures、清除探测 / Clear Probes。

它应对的防御 / Key Defenses：MAC 随机化——用行为指纹（探测模式、支持速率等）在 MAC 变化时仍跟踪设备；现代安全——能模拟 WPA2/WPA3，不只是开放网络。

**信标轰炸 / Beacon SPAM**：往空中刷 SSID 帧 / Spams SSID frames in the air。子项：

- 搞笑 SSID / Funny SSID：刷内置的一串搞笑名字。
- Rick Roll：刷恶搞歌词当 SSID。
- 随机 SSID / Random SSID：数字字母随机拼。
- 单个 SSID / Single SSID：你输入一个名字反复刷。
- 自定义 SSID / Custom SSIDs：读 .txt 文件里的列表——一行一个、每个最多 32 字符、数量不限 / one SSID per line, up to 32 characters, as many as you want。

**取消认证洪泛 / Deauth Flood**：对能找到的所有接入点猛发取消认证包 / floods Deauth packets to all APs it can find。仅限自有或授权设备，国内对他人使用违法。

**增强取消认证 / Enhanced Deauth**：选目标而不是"全炸"。子项：

- 站点取消认证（单个）/ Station Deauth (Single)：扫网络、列出信号强度和信道，踢你选的那个。
- 踢掉所有客户端 / Deauth All Clients：把某热点的所有客户端都踢，可从扫描选或直接选信道。
- 目标列表 / Deauth Target List：扫某热点下的客户端，再挑要踢哪些。

以上三项仅限自有或授权设备，国内对他人使用违法。

### 3.3 恶意门户 / Evil Portal —— 仅限自有或授权设备，国内对他人使用违法

Bruce 建一个开放 WiFi，自带 DNS、DHCP 和 web 服务器做强制门户 / captive portal。它给出一个假登录页，声称"登录即可上网"，实际是社工攻击 / social engineering attack，记录输入的用户名和密码。

> **易错点纠正 / Common mistake**：Evil Portal 网关地址**默认是 `172.0.0.1`**（不是 192.168.4.1）。你可以用自己设备连上门户，浏览 `http://172.0.0.1/creds` 改凭据查看、浏览 `http://172.0.0.1/ssid` 改 SSID。这个网关地址可以在 Config 里改成 `192.168.4.1` 或自定义（见 3.8 的配置 / Evil Wifi Settings → Set Gateway IP）。官方原文两处都写了：正文用 172.0.0.1，配置菜单列出 172.0.0.1 / 192.168.4.1 / 自定义三个选项。

有 SD 卡时，用户名密码会记到卡上的 `Bruce_creds.csv`。

**示例门户 / Example Portals**：官方在 firmware 仓库 sd_files 目录给了现成模板。

**从 HTML 设置 AP 名 / Setting AP Name from HTML**：在 HTML 文件第一行加标签 `<!-- AP="你的名字" -->`，Bruce 加载时解析第一行、提取这个值设为 AP 名；没有标签就会问你 AP 名。标签必须在第一行 / in the very first line，不影响其他 HTML 内容。好处是不改代码就能改名字、部署更快。

### 3.4 其他 WiFi 功能 / Other WiFi features

**网络切断 / NetCut**：通过毒化 ARP 缓存把单个主机从你所在网络切断，需要时恢复。先扫描列出所有主机，用 `*VIP`、`[CUT]`、`[TRL]` 标状态。选中主机后可：

- 断开 / Cut：毒化让主机失去网关。
- 恢复 / Resume：恢复主机的 ARP 缓存。
- 恶搞模式 / Troll Mode：反复断/通，网速一卡一卡。
- 切换 VIP / Toggle VIP：标记为受保护，批量操作跳过；VIP 标记存 LittleFS，重启还在。
- 信息 / Info：看主机 IP、MAC、当前状态。

列表底部作用于所有非 VIP 主机 / applies to every host that is not VIP：全部断开 / Cut All、全部恶搞 / Troll All、全部恢复 / Resume All、恶搞节奏 / Troll Timing（断/通各持续多久，1-300 秒）、重新扫描 / Re-Scan。需先连 WiFi。仅限自有或授权设备，国内对他人使用违法。

**监听 TCP / Listen TCP**：在指定端口监听进来的 TCP 连接，让设备当服务器处理客户端通信 / act as a server。

**TCP 客户端 / Client TCP**：ESP32 作为 TCP 客户端连远程服务器，可配目标 IP 和端口，双向传数据。

**SOCKS4 代理 / SOCKS4 Proxy**：Bruce 当 SOCKS4 代理，默认端口 1080，App 流量走 ESP32。启动：WiFi → SOCKS4 Proxy，屏幕显示 IP 和端口，按 Esc 退。电脑/手机用：`curl -x socks4://<esp32_ip>:1080 http://example.com`；proxychains 在配置里写 `socks4 <esp32_ip> 1080` 再 `proxychains <命令>`。发命令的设备和 ESP32 要在同一网络。

**TelNet / SSH**：连 TelNet / SSH 服务器执行远程命令。官方各只有一句话，更深入用法官方未详述。

**DPWO-ESP32**：搜某些路由器运营商的默认凭据 / searches for default credentials for some router operators（官方给了项目链接）。

**嗅探器 / Sniffer**：用原始监控模式把 `.pcap` 存到 SD 卡，也可只存 EAPOL/握手包 / only EAPOL/HandShakes，还能停止向之前探测到的信标猛发取消认证包。

**信道分析仪 / Channel Analyzer**：混杂模式下在 1-11 信道跳，估算每个信道多忙，画柱状图显示负载百分比、峰值保持和信号表 / bar per channel with load percentage, peak hold and signal meter。上下键改每信道停留时间（150-1000ms），久一点更准、短一点扫得快。

**干扰检测 / Jam Detect**：监视每个信道的取消认证/解除关联帧速率，超过阈值报警（别人对你做干扰/取消认证攻击的表现）。上下键改阈值（每秒 5-250 个），默认 10。

**扫描主机 / Scan Hosts**：按子网掩码对当前网络做 ARP 扫描（相当于 arp -a），列出所有在线主机，再选主机做指定端口的 TCP 扫描（20/21/22/23/25/80/137/139/443/3389/8080/8443/9090 等）。选中目标后可：

- 主机信息 / Host Info：发现开放端口。
- SSH 连接 / SSH Connect：尝试用 SSH 连进主机。
- 站点取消认证 / Station Deauth：朝这台设备刷取消认证帧。
- ARP 欺骗 / ARP Spoofing：给主机和网关发假 ARP 响应造成通信中断，是利用二层漏洞做中间人攻击的第一步。
- ARP 投毒 / ARP Poisoning：用随机 MAC 给所有主机和网关发假 ARP 响应，可能让全网混乱、所有设备找不到网关。
- DHCP 耗尽 / DHCP Starvation：用随机 MAC 的 DHCP 发现包淹没网络耗尽地址池，让新客户端拿不到租约。
- MAC 泛洪 / MAC Flooding：用随机源 MAC 的帧填满交换机 MAC 表。

需先连 WiFi。带攻击字样的仅限自有或授权设备，国内对他人使用违法。

**Wireguard**：把 WireGuard `.conf` 文件放 SD 卡根目录、命名 `wg.conf`，就能用 Cardputer 连 WireGuard 隧道。不会生成 .conf 的看官方 WireGuard 快速上手。

**Responder**：知名基础设施渗透工具 Responder，Bruce 这里做的是它的 LLMNR 投毒 / LLMNR Poisoning 功能（官方致谢贡献者 7h30th3r0n3）。仅限自有或授权设备，国内对他人使用违法。

**Brucegotchi**：多合一玩意，同时干几件事——Pwngrid 轰炸 / Pwngrid spam、在不同信道对附近 WiFi 做取消认证、收集并保存握手包（EAPOL）。仅限自有或授权设备，国内对他人使用违法。

**WiFi 密码恢复 / WiFi Pass Recovery**：用字典恢复 WiFi 密码——拿一个抓到的握手包，用字典里的密码逐个试，试对就显示（暴力破解）。用法：WiFi → Wifi Password Recovery → 选字典 / wordlist → 选握手包 / handshake capture（.pcap/.cap）→ 等它试 → 找到了就显示。注意：必须是有效抓到的握手包；字典放 `/wordlists`，握手包放 `/BrucePCAP`；随时按 SEL 停；字典要你自己手动放进去。仅限自有或授权设备，国内对他人使用违法。

### 3.5 WiFi → Config（配置）

**改 MAC / Change MAC**：显示当前 MAC 是默认还是自定义，可：恢复默认 MAC / Default MAC（清掉自定义回硬件地址）、设置 MAC / Set MAC（按 XX:YY:ZZ:AA:BB:CC 输入）、随机 MAC / Random MAC（生成一个）。自定义 MAC 存进 bruce.conf。

**添加恶意 WiFi / Add Evil Wifi**：把某 SSID 加进列表，开 Evil Portal 时能直接选。
**删除恶意 WiFi / Remove Evil Wifi**：移除之前加的 SSID。

**SSH/Telnet 日志 / SSH/Telnet Log**：开关 SSH 和 Telnet 会话记录。开了且有 SD 卡，每次会话写到 `/Bruce/Terminal/` 下，命名 `<协议>-<主机>_<n>.log`，头部记协议、主机、用户、端口。

**恶意 WiFi 设置 / Evil Wifi Settings**：

- 设置网关 IP / Set Gateway IP：选 Evil Portal 网关地址——`172.0.0.1`、`192.168.4.1` 或自定义。
- 密码模式 / Password Mode：抓到的密码写日志时记多少——`Save 'password'`（完整）、`Save 'p******d'`（首尾字符）、`Save '*hidden*'`（不记）、`Save length`（只记长度）。
- 重命名 /creds / Rename /creds：改列出所抓凭据的端点，默认 `/creds`。
- 允许 /creds 访问 / Allow /creds access：允许/禁止通过门户读凭据列表。
- 重命名 /ssid / Rename /ssid：改设置门户 SSID 的端点，默认 `/ssid`。
- 允许 /ssid 访问 / Allow /ssid access：允许/禁止通过门户改 SSID。
- 显示端点 / Display endpoints：门户运行时是否在设备屏幕显示这些端点。

**隐藏网络 / Hidden Networks**：开关网络扫描是否包含隐藏 SSID。

来源 / Source：features/wifi（官方该页顶部带 `_TODO` 标签：Properly document each menu feature，即官方承认逐项说明尚未写完；本手册已按原文逐项整理）。
---

## 四、BLE 蓝牙 / BLE (Bluetooth Low Energy)

入口 / Entry：主菜单 → BLE。官方定位：和 BLE（低功耗蓝牙）相关的功能 / features relating to BLE。ADV/S3 用板载 BLE，本章可操作。

![BLE 主菜单 BLE Main Menu](bruce_manual_img/ble-main-menu.png)

![BLE 功能 BLE](bruce_manual_img/ble.png)

**断开 BLE / Disconnect BLE**：BLE 当前激活时用来断开，官方说无需多解释。

**媒体命令 / Media Commands**：控制手机多媒体功能（基本所有安卓机都能用 / works with mostly all Android devices）：截图 / take screenshots、播放/暂停音乐 / play-pause music、停止播放 / stop playback 等。仅限自有或授权设备，国内对他人使用违法。

**BLE 扫描 / BLE Scan**：扫描附近 BLE 设备 / scan for nearby BLE devices。

**BadBLE**：模拟键盘向已配对设备投放 DuckyScript 脚本 / simulate a keyboard to deploy DuckyScripts to paired devices。注意：设备必须事先配对才能用 / must be previously paired；断开 BLE 后要重启设备才能再用。仅限自有或授权设备，国内对他人使用违法。

**BLE 轰炸功能 / BLE Spam Features**：

- iOS 轰炸 / iOS Spams：AirPods Pro 和 Apple TV 弹窗轰炸 / popup spam；旧版 SourApple（iOS 崩溃利用 / iOS crash exploit）；旧版 AppleJuice（iOS 配对轰炸 / pairing spam）。
- Windows 轰炸 / Windows Spam：SwiftPair 配对通知，支持自定义名字 / custom name support。
- 安卓轰炸 / Android Spam：Google FastPair 配对通知 / pairing notifications。
- 三星轰炸 / Samsung Spam：Galaxy Watch / Galaxy Buds 配对通知。
- 全部轰炸 / Spam All：按顺序轮流跑所有协议（安卓→三星→Windows→AppleTV→AirPods→SourApple→AppleJuice）。
- 自定义轰炸 / Custom Spam：用 HID 服务广播任意设备名 / advertise any device name with HID service。
- iBeacon：模拟苹果 iBeacon/AirTag，可用 Beacon Locator 这类 App 追踪，还能估算距离 / estimation of the distance。

以上 BLE Spam 全部：仅限自有或授权设备，国内对他人使用违法。

> **易错点纠正 / Common mistake —— BLE Spam 配置页字段归属**：真机 BLE Spam 配置页上的 `RANDOM / ALL>CONFIG`、`Add Mac`、`Gap ms`、`TX Power`、`MAC Rand` 这几项**属于 BLE Spam（蓝牙轰炸）配置，不是 WiFi 的配置**，别在 WiFi 章里找它们。含义：RANDOM / ALL>CONFIG = 随机 / 全部依配置选择攻击目标；Add Mac = 添加目标蓝牙 MAC 地址；Gap ms = 广播间隔（毫秒）；TX Power = 发射功率；MAC Rand = MAC 地址随机化。这 5 个字段来自真机 BLE Spam 配置页，**官方 wiki 正文未逐项列出**（wiki 只列了上面的 Spam 协议清单），此处标注为"官方未详述"的界面字段，按真机界面翻译，不臆造额外行为。

**BLE 套件 / BLE Suite**：官方说这是一个全面的 BLE 安全测试平台 / comprehensive BLE security testing platform，提供侦察、协议利用、后期利用能力 / reconnaissance, protocol exploitation, and post-exploitation。成功率取决于目标设备固件和补丁级别，现代/已打补丁设备能抵抗大部分攻击。

- 你能做什么 / What You Can Do —— 侦察 / Reconnaissance：快速漏洞扫描 / Quick Vulnerability Scan（测 HFP 的 CVE-2025-36911 和 FastPair 漏洞）、深度设备画像 / Deep Device Profiling（完整服务枚举+特征分析）。
- 攻击套件 / Attack Suites：FastPair 套件（内存破坏、状态混淆、加密溢出、弹窗轰炸）、HFP 套件（CVE-2025-36911 测试、建立连接、完整攻击链、HID 支点 / HID pivoting）、音频套件 / Audio Suite（AVRCP 劫持、音频栈崩溃、电话注入）、HID 套件（按键注入、DuckyScript、针对特定系统的利用）。
- 高级攻击 / Advanced Attacks：内存破坏 / Memory Corruption、DoS（连接泛洪、广播轰炸、协议模糊测试）、载荷投放 / Payload Delivery（DuckyScript 注入、PIN 暴力破解、认证绕过）。
- 链式攻击 / Chain Attacks：通用攻击链 / Universal Attack Chain（按探测到的服务自动尝试 HFP → HID → FastPair）。
- 智能功能 / Smart Features：扫描时自动识别 HFP/FastPair 服务、上下文感知攻击建议 / context-aware attack suggestions、无缝支点链 / seamless pivot chains（HFP → HID）、按 RSSI 排序设备。
- 用法 / Usage：① 主菜单进 BLE Suite → ② 选攻击类型 → ③ 扫附近 BLE 设备 → ④ 选目标 → ⑤ 执行。结果显示在屏幕上，有 SD 卡会记录 / logged to SD。
- 仅限自有或授权设备，国内对他人使用违法。

来源 / Source：features/ble（官方该页带 `_TODO` 标签：Formatting / Go through each menu item）。

---

## 五、RF 射频 / RF (Sub-GHz)

入口 / Entry：主菜单 → RF。官方：用 CC1101 模块可以做很多 RF 功能——监听射频信号、回放保存的信号、看频谱 / listening for RF signals, playing back saved signals and viewing the spectrum。

![RF 主菜单 RF Main Menu](bruce_manual_img/rf-main-menu.png)

![RF 功能 RF](bruce_manual_img/rf.png)

**模块要求 / Module**：要 CC1101 模块才能用，有些设备内置。**你的 ADV 已配 CC1101 帽（cs=5 / io0=15），本章大部分能用；S3 需外接 CC1101 模块。** 官方支持：M5Stack RF433R / RF433T（固定 433MHz、只 ASK/OOK、好接）、CC1101 SPI 模块（多频率多调制、接线复杂）；非官方 FS1000A 发射+XY-MK-5V 接收（固定 433MHz、只 ASK/OOK）。HC-11、HC-12、LoRa 模块不支持 / Unsupported。默认引脚 Tx=GROVE_SDA、Rx=GROVE_SCL。有些模块距离差，改天线能改善。

![RF 引脚 RF Pins](bruce_manual_img/rf-stick-pins.png)

**扫描并复制 / Scan/Copy**：扫描并复制 ASK/OOK 调制的 RF 信号，从默认频率 433MHz 开始（M5 RF433R 和 FS1000A 常用）。子项：

- 模式 / Mode：解码 / Decode（用 RCSwitch 解码器尝试解码）、RAW（显示 RCSwitch 库拿到的原始信号）。
- 过滤 / Filter：代码 / Code（解码模式下只显示解码信号，噪声环境更可靠）、全部 / All（解码和 RAW 都抓）。
- 回放 / Replay：发送 Bruce 最近抓到的信号。
- 保存 / Save：把信号存成 `.sub` 文件到 `./BruceRF` 目录（LittleFS 或 SD 卡）。
- 仅 CC1101 菜单 / CC1101 only menu：范围 / Range（选扫描频率或一个范围侦测频率）、阈值 / Threshold（扫描灵敏度，-60 更严格更精确、-80 更宽泛误差大）。

**录制原始信号 / Record Raw**：用 ESP32 RMT 驱动录 RAW 信号并显示，检测到最小输入信号就开始录。用 CC1101 可选录制频率。这里能保存和回放信号。

**自定义 SubGhz / Custom SubGhz（兼容性有限 / limited compatibility）**：发送 `.sub` 文件里的信号（Bruce 存在 BruceRF 的或从网上下的），支持 Keeloq 解码 / Supports Decode of Keeloq。

**频谱类 / Spectrum family**：

- 频谱 / Spectrum：检测到 RF 频率就显示波形信号。
- RSSI 频谱 / RSSI Spectrum：在移动图表上显示 RSSI 频谱。
- 方波频谱 / SquareWave Spectrum：检测到信号时按信号时序显示方波。
- 瀑布图 / Spectogram：指定频率范围的水印频谱 / waterfall spectrogram。

**监听 / Listen**：官方写了 TODO，官方未详述。

**Bruceforce**：官方写了 TODO，官方未详述（从名字看是 RF 暴力破解方向，但官方没写内容，不编）。

**间歇干扰器 / Jammer Intermittent**：在输出上启动 PWM 信号干扰，不损坏发射器；用收音机听该频率能听到"weeeoooooiiiiiioooooeeee"的声音。仅限自有或授权设备，国内对他人使用违法。

**全开干扰器 / Jammer Full**：在输出上启动完整方波信号，干扰 433MHz 附近（用 CC1101 时是 Config 里设的 RF 频率）的射频频谱。仅限自有或授权设备，国内对他人使用违法。

**配置 / Config**：

- RF TX 引脚和 RF RX 引脚 / RF TX Pin and RF RX Pin：用 M5Stack、FS1000A 等单引脚模块时在这选引脚。
- RF 模块 / RF Module：M5 RF433T/R（含非官方模块）；CC1101——StickCPlus 1.1/2 会给你两个选项：CC1101 (legacy)（总线上只用 CC1101）、CC1101 (Shared SPI)（和 SD 卡共享 SPI 总线，但要加一个晶体管）。

**像 Flipper 一样回放载荷 / Replay Payloads Like Flipper**：Bruce 能发送类似 Flipper Zero Subghz 数据库里的原始格式 / raw formats。

**发送 `.sub` 文件的 4 种方法 / Methods to Transmit .sub Files**：① RF 菜单里的自定义 SubGhz App / Custom SubGhz App；② Files 菜单里的 SDCard/LittleFS 文件管理器；③ WebUI 点播放图标 / clicking the play icon；④ 串口命令 / Serial Command，如 `subghz tx_from_file OpenGate.sub`。

来源 / Source：features/rf + external-modules/cc1101。
---

## 六、RFID / NFC

入口 / Entry：主菜单 → RFID。官方：用内置、外接 RFID 模块、Chameleon Ultra 或 PN532 来读/写/复制/模拟 / read/write/copy/emulate。ADV/S3 都没内置 RFID，需外接模块。

![RFID 主菜单 RFID Main Menu](bruce_manual_img/rfid-main-menu.png)

![RFID 功能 RFID](bruce_manual_img/rfid.png)

**先懂名词 / Overview**：

- RFID（射频识别 / Radio Frequency Identification）：用电磁场自动识别和追踪贴在物体上的标签 / uses electromagnetic fields to automatically identify and track tags。常用于库存管理、门禁、交通系统。
- NFC（近场通信 / Near Field Communication）：RFID 的子集，距离更近（几厘米），适合非接触支付、设备间数据共享、智能门禁。

**标签三类型 / Types of Tags**：

- 可写标签 / Writable RFID Tags：能改数据，但通常不能写 Block 0（那里放厂商数据或唯一标识）。
- 可克隆标签 / Clonable RFID Tags：克隆=复制标签信息，有安全风险（未授权访问或欺诈），常需要写 Block 0，得用支持的可克隆卡。
- 可模拟标签 / Emulatable RFID Tags：用 ST25R3916 几乎能模拟所有标签/协议/标准；用 PN532 目前只能模拟 NDEF 和 ISO/IEC 1443-4 标签。

**常见卡类型 / Common Types**：

- MIFARE Classic 1k/4k：13.56MHz，1KB/4KB，门禁/交通/会员常用，官方给了可克隆版链接。
- NTAG 系列 / NTAG Series（NTAG213/215）：13.56MHz，手机可读的 NDEF 记录。
- EM4100 和 T5557：125kHz，低频门禁、工牌、钥匙扣、资产追踪。

**支持的模块 / Supported Modules**：

- 13.56MHz：M5Stack RFID2 模块；MFRC-522（走 I2C，配置里选 `M5 RFID2`）；PN532（I2C / SPI / BLE）；ST25R3916（SPI 或 I2C）。
- 125kHz：RDM6300。

**功能 / Features**：

- 13.56MHz：读 / Read、写 / Write、克隆 / Clone、模拟 / Emulate、写 NDEF 记录 / Write NDEF Records（仅 NFC 标签）、擦除 / Erase、存文件 / Save file、读文件 / Load file——官方都打了勾。
- 125kHz：读 / Read、存文件 / Save file——官方打了勾（这一页到此结束，其余官方未详述）。

仅限自有或授权设备，国内对他人使用违法（门禁卡尤其别乱克隆）。来源 / Source：features/rfid。

---

## 七、红外 IR (Infrared)

入口 / Entry：主菜单 → IR。官方：各种红外功能，包括 TV-B-Gone、收发红外命令 / TV-B-Gone, sending and receiving IR commands。**你的 ADV/S3 都有内置红外发射，本章直接用。**

![IR 主菜单 IR Main Menu](bruce_manual_img/ir-main-menu.png)

![IR 功能 IR](bruce_manual_img/ir.png)

**支持的模块 / Supported Modules**：

- 内置 / Built-In：多数设备内置红外发射器 / Infrared Emitter；M5Stack Mini 红外收发单元（更好接）。
- 非官方 / Unofficial：KY-005（发射）、KY-022（接收）——这些 KY 模块在 3.3V 板上可能要改才能有理想距离；Elecrow Arduino 红外模块（3.3V 直接好用）；树莓派红外帽（3.3V 设计，未测试但应该能用）；LOLIN D1 IR Shield（要焊接）；DIY 板。
- 不支持 / Unsupported：YT-IRTM（串口连接、只支持 NEC 协议）；Flirc 和其他 USB/USB-C 接口的红外收发器。

默认引脚 / Default Pinouts：TX = 内置 LED / Built-in LED，RX = GROVE_SCL。官方还在"求"不同红外模块的距离对比数据 / Wanted: comparative analysis of range performance。

**功能 / Features**：

- TV-B-Gone：发红外信号关掉各种屏幕 / sends infrared signals to turn off various screens（就是"关掉全世界电视"的玩法）。
- 自定义红外 / Custom IR：发 LittleFS 或 SD 卡文件里的自定义红外码。
- 红外读取 / IR Read：读取并解码进来的红外信号 / read and decode incoming IR signals。

**像 Flipper 一样回放 `.ir` 文件**：`.ir` 文件官方在 firmware 仓库 sd_files/infrared 目录，Flipper-IRDB 仓库也有很多。发送的 4 种方法：① IR 菜单里的自定义红外 App / Custom IR App（单条选命令）；② Files 菜单的文件管理器（发全部命令）；③ WebUI 点播放图标（发全部）；④ 串口命令如 `ir tx_from_file AC_LG_SX122CL_off.ir`（发全部）。

来源 / Source：features/ir。

---

## 八、NRF24 2.4G

入口 / Entry：主菜单 → NRF24。官方：用 NRF24（或 GT24）模块干扰 2.4GHz 信号并查看频谱 / jam 2.4GHz signals and view the spectrum。需要 NRF24 模块，有些设备内置。**你的 ADV/S3 都没内置，要外接 NRF24 模块。**

![NRF24 主菜单 NRF24 Main Menu](bruce_manual_img/nrf24-main-menu.png)

![NRF24 功能 NRF24](bruce_manual_img/nrf24.png)

**模块选型 / Modules**：NRF24（2.4GHz 低功耗收发，用于短距无线通信、扫频和干扰）；GT24（用外置天线时要拆掉圈出的元件以获得最佳性能，官方有图）；GT24 Mini（想用外置天线时这个可能更好）。官方按设备给了接线图（StickC、StickS3、Cardputer、Cardputer Adv 都有 CC1101/NRF24 接线图）。

![GT24](bruce_manual_img/gt24.png)

![GT24 外置天线 GT24 External Antenna](bruce_manual_img/gt24-external-antenna.png)

![GT24 Mini](bruce_manual_img/gt24-mini.png)

**干扰功能**：仅限自有或授权设备，国内对他人使用违法。这一页功能正文官方写得很少（主要是模块和接线），具体 NRF24 有哪些干扰子菜单**官方未详述**——wiki 该页只有"用 NRF24 扫频和干扰"这一句，没有展开菜单。别指望从这里查到每个子选项。

来源 / Source：features/nrf24 + external-modules/nrf24（后者官方 Configuration 一节是空的）。
---

## 九、FM 收音/发射 / FM Transmitter

入口 / Entry：主菜单 → FM。官方：用 Si4713 模块在 76-108MHz 发射音频 / transmit audio on 76-108 MHz。**你的两块设备都要外接 Si4713 模块。**

![FM 主菜单 FM Main Menu](bruce_manual_img/fm-main-menu.png)

![FM 功能 FM](bruce_manual_img/fm.png)

**支持的模块 / Supported Modules**：Si4713，官方确认能用的有 Adafruit Si4713、CJMCU-4713。

**音频输入 / Audio Input**：目前音频通过 3.5mm（P3）线传输，需要一个外部设备（比如手机）通过 P3 线把音频送进 FM 发射器——例子就是手机用 P3-P3 线连到发射器放音乐 / an external device connected to the P3 cable sends audio。

**接线 / Wiring**：Si4713 的 RST 接 ATTENTION，SCL 接 Grove G33（M5StickC）/ Grove G1（Cardputer），SDA 接 G32 / G2，GND 接 GND，VIN 接 5V。注意：要先开机，再用一根线碰 RST 脚并快速点一下 GND 来激活复位（或用按钮/电阻）。

![FM Grove 接线 FM Grove](bruce_manual_img/fm-grove.png)

![FM Si4713 模块 FM Si4713 Module](bruce_manual_img/fm-si4713-module.png)

**功能 / Features**：

- 标准广播 / Broadcast Standard：把 Si4713 的声音发到选定频率——先选十位（80/90/100MHz），再选个位（81/82/83/84MHz），最后选小数（81.1/81.2/81.3MHz）。开始广播后可退出菜单干别的，广播在后台运行 / runs in the background。有自动模式 / Auto mode available。
- 保留频段广播 / Broadcast Reserved：和标准广播一样，但在保留频段 76-87.5MHz。官方标 Danger：视国家而定可能违法，仅供教育目的 / could be illegal depending on your country, educational purpose only。有自动模式。仅限自有或授权设备，国内对他人使用违法。
- 停止广播 / Broadcast Stop：停止广播。
- FM 频谱 / FM Spectrum：官方标"Work in progress（进行中）"，显示给定频率的噪声频谱，有自动模式。
- 劫持 TA / Hijack TA：官方标 Danger + 进行中——劫持交通广播电台让周围车的收音机自动开机并设定频率 / hijack a traffic announcement radio station to automatically start and set frequency of cars around；目前广播能工作、TA 标志已设，但汽车收音机自动开机和切换还不管用，频率固定在交通信息台 107.7MHz。仅限自有或授权设备，国内对他人使用违法。
- 自动模式 / Auto Mode：Si4713 监听所有频率，选噪声最小的那个（即空闲电台）/ select the one with minimum noise level。

来源 / Source：features/fm（官方带 `_TODO` 标签：Check 'work in progress' sections）。

---

## 十、GPS

入口 / Entry：主菜单 → GPS。需要 GPS 模块，有些设备内置，也能外接 UART 口。**你的两块设备都要外接 GPS 模块。**

![GPS 主菜单 GPS Main Menu](bruce_manual_img/gps-main-menu.png)

![GPS 功能 GPS](bruce_manual_img/gps.png)

**Wardriving（驾驶扫描）**：连了 GPS 模块就能用 Bruce 做 wardriving，生成能上传到 WiGLE 的 .csv。WiGLE（Wireless Geographic Logging Engine）是全球收集并绘制 WiFi 和蜂窝网络数据的在线平台。

- WiGLE 能干什么 / How to Use WiGLE：网络测绘 / Network Mapping（找并绘制特定区域的 WiFi，用于 wardriving 或安全研究）、覆盖分析 / Coverage Analysis（查公共场所 WiFi 覆盖）、安全 / Security（识别不安全或配置错误的网络）、研究 / Research（分析网络模式和安全）。
- 怎么开始 / How to Begin：① 在 WiGLE.net 注册账号；② 加入名为"Bruce"的小组 / Join the group "Bruce"（搜 Bruce 选 Join）。
- 怎么上传——从 Bruce 设备 / Via Bruce Device：① 到 WiGLE Account 页选 API Token，复制"Encoded for use"里的整串（别分享）；② 把 token 粘到 SD 卡根目录 bruce.conf 的 `wigleBasicToken` 行；③ 菜单 Others > SD Card > BruceWardriving > 时间戳_wardriving.csv；④ 选"WiGLE Upload"；⑤ 选你的 WiFi；⑥ 等文件发完，出现进度条和"已上传"提示。
- 怎么上传——从 WiGLE 网站 / Via WiGLE Website：① 从设备的 `BruceWardriving` 文件夹拷出 .csv；② 到 WiGLE Uploads 上传，队列长时可能要几小时处理。
- 官方提示 / Tip：WiGLE 的"Statistics: Manufacturer > SSID/Manufacturer"页能看到全球最常用的 WiFi 名字，可以给 Evil Portal 提供灵感。

**GPS 追踪器 / GPS Tracker**：坐标一变化就记录设备 GPS 坐标 / log the GPS coordinates whenever they change，生成的 .csv 可以用地图网站/软件提取并画出轨迹。

来源 / Source：features/gps（官方连接词有拼写错误 "iwll"，不影响理解）。

---

## 十一、时钟 Clock

入口 / Entry：主菜单 → Clock。官方很短：连上 WiFi 同步后，在屏幕上显示当前时间 / shows the clock with the current time if synced over WiFi。时间格式和同步设置在 Config 菜单里改（见配置章）。官方未详述更多。ADV/S3 都能用。

![时钟主菜单 Clock Main Menu](bruce_manual_img/clock-main-menu.png)

![时钟 Clock](bruce_manual_img/clock.png)

来源 / Source：features/clock。

---

## 十二、连接 Connect

入口 / Entry：主菜单 → Connect。官方：Bruce 设备之间通过 WiFi 通信 / communication between Bruce devices over WiFi。

![连接主菜单 Connect Main Menu](bruce_manual_img/connect-main-menu.png)

![连接 Connect](bruce_manual_img/connect.png)

**发送/接收文件 / Send/Receive File**：两台 Bruce 之间通过 WiFi 传文件。一台设为"接收 / Receive"模式，另一台发文件。**这是给 ADV 传文件的实用途径（WebUI 在 ADV 上起不来时）。**

**发送/接收命令 / Send/Receive Command**：两台 Bruce 之间通过 WiFi 收发串口命令。一台设为接收，另一台发命令（串口命令详见"串口"章）。

来源 / Source：features/connect。

---

## 十三、文件管理 Files

入口 / Entry：主菜单 → Files。官方列了四个子项：SD、LittleFS、WebUI、大容量存储 / Mass Storage，正文只详述了后两个。

![文件主菜单 Files Main Menu](bruce_manual_img/files-main-menu.png)

![文件 Files](bruce_manual_img/files.png)

**SD**：建文件夹或重命名、复制（也可复制到 LittleFS）、删除文件 / Create Folders or Rename, Copy (to LittleFS also) and Delete files。

**LittleFS**：删除、复制、重命名或读取 LittleFS 里的文件 / Delete, Copy, Rename or Read files。

**WebUI**：能管理文件/文件夹、看设备屏幕、执行串口命令、运行 IR/RF/BadUSB 这类载荷。**但你的 ADV 无 PSRAM + WiFi + SD 内存不足，WebUI 基本起不来，传文件改用 Connect 或串口。** WebUI 详见"控制方式"章。

**大容量存储 / Mass Storage**：把设备模拟成 USB 存储设备，通过 USB 访问 SD 卡或 LittleFS 里的文件 / emulate a USB storage device and access files via USB。

来源 / Source：features/files。
---

## 十四、配置 Config

入口 / Entry：主菜单 → Config。官方：这一菜单包含很多设置，有的跟设备有关，有的跟功能有关 / many settings, some relating to the device and some relating to features。

![配置主菜单 Config Main Menu](bruce_manual_img/config-main-menu.png)

![配置 Config](bruce_manual_img/config.png)

### 显示与 UI / Display & UI

- 亮度 / Brightness：100% / 75% / 50% / 25% / 1%。
- 变暗时间 / Dim Time：10 秒 / 20 秒 / 30 秒 / 60 秒 / 禁用 / Disabled。
- 方向 / Orientation：默认 / Default、横屏 180° / Landscape (180°)、竖屏 +90° / Portrait (+90°)、竖屏 -90° / Portrait (-90°)。
- UI 颜色 / UI Color：内置配色方案 / a range of built-in colour schemes；自定义颜色 / Custom color——选 RGB565 的主色 / Primary、次色 / Secondary、背景 / Background；反色 / Invert color。
- UI 主题 / UI Theme：从 SD 卡加载 / SD Card、从 LittleFS 加载 / LittleFS、恢复默认 / Default。

### LED 配置 / LED Config

- LED 颜色 / LED Color：内置颜色 / built-in colours；自定义 RGB / custom colour。
- LED 效果 / LED Effect：纯色常亮 / Solid Color、呼吸 / Breathe（平滑淡入淡出）、色彩循环 / Color Cycle、色轮 / Color Wheel、追逐 / Chase、带尾迹追逐 / Chase Tail；速度配置 / Config - Speed（1 慢到 10 快，可同步编码器 / Sync To Encoder）；方向配置 / Config - Direction（顺时针 / Clockwise、逆时针 / Anti-Clockwise）。
- LED 亮度 / LED Brightness：关 / Off、10%、25%、50%、75%、100%。
- LED 闪烁开关 / LED Blink On/Off：某些通知是否闪 LED。

### 音频配置 / Audio Config

- 声音开关 / Sound On/Off。
- 音量 / Volume。

### 系统配置 / System Config

- 瞬时启动 / InstaBoot On/Off：跳过开机画面和启动声音 / skipping the splash screen and startup sound。
- 开机连 WiFi / WiFi Startup On/Off：存了凭据就开机自动连已知网络 / automatic WiFi connection on startup。
- 启动应用 / Startup App：开机启动哪个——无 / None、Brucegotchi、时钟 / Clock、自定义 SubGHz / Custom SubGHz、GPS 追踪器 / GPS Tracker、JS 解释器 / JS Interpreter、大容量存储 / Mass Storage、PN532 BLE、PN532 UART、嗅探器 / Sniffer、Wardriving、WebUI。
- 隐藏/显示应用 / Hide/Show Apps：选主菜单里显示哪些应用。
- 时钟 / Clock：NTP 设时区 / Via NTP Set Timezone（连 WiFi 时同步）、手动设时间 / Set Time Manually、夏令时开关 / Daylight Savings On/Off、12/24 小时制 / 12/24 Hour Format。
- 高级 / Advanced：
  - 切换 BLE API / Toggle BLE API：打开 BLE API（iOS 配套 App 需要，默认关）。
  - 网络凭据 / Network creds：配 AP 模式 SSID 和密码——WiFi AP 凭据 / WiFi AP Creds（SSID、密码 / Password）。
  - BadUSB/BLE：键盘布局 / Keyboard Layout、按键间隔毫秒 / Key Delay (ms)、是否显示输出 / Show Output。
  - 恢复出厂设置 / Factory Reset：重置设备到出厂设置，所有配置数据会被重置 / all configuration data will be reset。**代价：清空所有配置。**

### 电源 / Power

- 深度睡眠 / Deep Sleep：进深度睡眠省电 / conserve battery。
- 睡眠 / Sleep。
- 重启 / Restart。
- 关机 / Power Off。

### 安装应用商店 / Install App Store

没装时能装，需连 WiFi / must be connected to WiFi。装好后从 `JS Interpreter -> Tools` 找到应用商店。

### 开发者模式 / Dev Mode

给开发者和高级用户的特殊菜单，配硬件接口、切串口模式。**激活方法：在主菜单滚动 5 次 / scroll through the main menu 5 times。** 里面：

- I2C 查找 / I2C Finder：扫描并显示已连接的 I2C 设备地址。
- 各模块引脚 / Pins：CC1101 引脚、NRF24 引脚、LoRa 引脚、W5500 引脚、SD 卡引脚、I2C 引脚、UART 引脚、GPS 引脚（显示/编辑 / display/edit）。
- 串口 USB / Serial USB：切到 USB 串口。
- 串口 UART / Serial UART：切到 UART 串口。
- 禁用开发模式 / Disable DevMode：关闭并隐藏这个菜单。

### 关于 / About

显示设备信息：固件版本 / Firmware Version、内存 / Memory、网络 / Network、存储 / Storage、屏幕 / Screen、GPIO、电池 / Battery。

来源 / Source：features/config。

---

## bruce.conf 配置文件 / Configuration File

这是让设置在重启之间、以及用 Launcher 切换固件时保持不变的文件 / persist settings between boots and when swapping firmware。LittleFS 或 SD 卡（如有）上没有 bruce.conf 时会自动创建一个。官方在文件里 TODO 了一条：别把密码明文存着（Don't store pwd in cleartext :P）——即当前密码确实是明文存的，这是官方承认的现状。

官方默认配置 / Default bruce.conf（关键字段中文注释，保持原文）：

```json
{
  "priColor": "a80f",              // 主色
  "secColor": "880f",              // 次色
  "bgColor": "0",                  // 背景色
  "dimmerSet": 10,                 // 变暗时间
  "bright": 100,                   // 亮度
  "tmz": 0,                        // 时区
  "soundEnabled": 1,               // 声音开关
  "soundVolume": 100,              // 音量
  "wifiAtStartup": 0,              // 开机连 WiFi
  "instantBoot": 0,                // 瞬时启动
  "ledBright": 50,                 // LED 亮度
  "ledColor": "960064",            // LED 颜色
  "evilWifiNames": [],             // 恶意 WiFi 名字列表
  "evilWifiEndpoints": {           // 恶意门户端点
    "getCredsEndpoint": "/creds",
    "setSsidEndpoint": "/ssid",
    "showEndpoints": true,
    "allowSetSsid": true,
    "allowGetCreds": true
  },
  "evilWifiPasswordMode": 0,       // 恶意门户密码记录模式
  "wifi": {},                      // 已保存的 WiFi
  "mifareKeys": [],                // MIFARE 密钥
  "startupApp": "",                // 启动应用
  "wigleBasicToken": "",           // WiGLE 上传 token
  "devMode": 0,                    // 开发模式
  "qrCodes": [                     // 二维码
    {"menuName": "Bruce AP", "content": "WIFI:T:WPA;S:BruceNet;P:brucenet;;"}
  ]
}
```

注意两点：

1. `webUI`（账号 admin / 密码 bruce）、`wifiAp`（SSID BruceNet / 密码 brucenet）、`wifiMAC` 等字段也在配置里。
2. WiGLE 上传用的 token 就写在这里的 `wigleBasicToken` 行（见 GPS 章）。

来源 / Source：configuration/bruce.conf。
---

## 十五、其他 Others

入口 / Entry：主菜单 → Others。官方：不属于其他菜单的功能都在这 / features that do not fit into other menus。

![其他主菜单 Others Main Menu](bruce_manual_img/others-main-menu.png)

![其他 Others](bruce_manual_img/others.png)

- 二维码 / QRCodes：显示 Bruce AP 或任意字符串的二维码 / display QR codes for the Bruce AP or any given string。可在 bruce.conf 里添加。
- Megladon：官方原话"变成 Bruce，吃掉海里所有的鱼！/ Become Bruce and eat all the fish in the ocean!"——一个游戏（致敬《大白鲨》主题）。玩法官方未详述。
- 麦克风频谱 / Mic Spectrum：显示设备麦克风拾取到的音频频谱。
- 麦克风录音 / Mic Record：录设备麦克风的声音，存成 `.wav` 文件。
- BadUSB：支持 DuckyScript 载荷。用法：写好载荷上传（可用 WebUI）→ 选 BadUSB 菜单项 → 浏览到文件 → 连上设备就开始播放脚本。其他触发方式：Others 菜单里的 SD/LittleFS 文件管理器（选 .txt）、WebUI 点播放图标、串口命令 `badusb run_from_file HelloWorld.txt`。StickC/Core/Core2 上用 BadUSB 需要 CH9329（官方给了接线图）。**你的 ADV/S3 都是 ESP32-S3，支持 BadUSB。** 仅限自有或授权设备，国内对他人使用违法（插到别人电脑上执行脚本属入侵行为）。
- USB 键盘 / USB Keyboard：把 Bruce 当 USB 键盘连到另一台设备用。
- 点击器 / Clicker：USB 鼠标自动点击，可调点击间隔 / control the delay between clicks，通常用来在一些点击游戏里作弊。
- iButton：读写复制 iButton 信息，官方给了接线图。

![iButton 接线 iButton Wiring](bruce_manual_img/others-ibutton.png)

- 定时器 / Timer：设时分秒倒计时，时间到响铃并关闭 / countdown sound is played and the timer closes。

来源 / Source：features/others。

---

## 十六、JS 解释器 / JS Interpreter

入口 / Entry：主菜单 → JS Interpreter。官方：让你用 JavaScript 写应用或游戏 / create apps or games using JavaScript。ADV/S3 可用。

![JS 解释器主菜单 JS Interpreter Main Menu](bruce_manual_img/js-interpreter-main-menu.png)

![JS 解释器 JS Interpreter](bruce_manual_img/js-interpreter.png)

- 示例脚本 / Example Scripts：官方在 firmware 仓库 sd_files/interpreter 目录给了现成的。
- 上传脚本 / Uploading Your Scripts to Device：把脚本放进 `/BruceJS` 文件夹，就会出现在 JS Interpreter 菜单里；用 WebUI 上传。注意：只能传 `.js` 文件 / only JavaScript (.js) files can be uploaded；如果有 TypeScript（`.ts`），要先编译成 `.js`。
- 写脚本 / Creating Scripts：更多文档官方指向 interpreter 页（core 模块 console/device/dialog/display/globals/keyboard/math/notification/runtime/storage，hardware 模块 audio/badusb/gpio/i2c/ir/mic/rfid/serial/subghz/wifi 等）。这一页本身没展开，官方未详述细节。
- ProtoPirate：见下章。

来源 / Source：features/js-interpreter。

---

## 十七、ProtoPirate（RF 协议引擎/应用）

入口 / Entry：完整固件里直接在 **RF → ProtoPirate**，不需要 JS 文件。官方特别注明：这一页记录的是 firmware PR #2979 里**提议的实现，不是已发布的稳定版 / proposed implementation, not a shipped stable release**。它和 Scan/copy 共用 Bruce beta 的原生 RF 协议引擎。默认可模拟 / emulation available by default，发送需要明确确认 / sending requires explicit confirmation。

- 两个前端 / Two frontends：原生 App 存到 `/BruceRF/ProtoPirate/`；可选的 `ProtoPirate.js`（复制到 `/BruceJS/ProtoPirate.js` 用 JS 解释器打开）存到 SD 的 `/subghz/ProtoPirate/`，需要匹配固件（老 RX1 二进制不够）。两者读文件前都检查 256KiB 输入上限。LITE 版不含此功能 / excluded from LITE builds。
- 协议库 / Shared beta protocol collection：合并目录有 92 个条目（66 beta + 26 ProtoPirate），其中 83 个是源文件头不是 83 个协议；编解码器只实现一份，由共享服务分发。全 PSRAM 版允许 8192 个 RMT 符号做更长抓包，抓包列表有 200kB 上限。10 个 beta 回调是占位符，正确列为仅接收 / receive-only（SecPlus_v2、Somfy_Telis/Keytis、CAME_Atomo、Nice_Flor_S 和 5 个 TPMS 条目）。Fiat V2、Ford V3、Scher-Khan 在锁定的上游源码里没有编码器。
- 已实现 / Implemented：实时抓包（4 个标准 AM/FM 预设）、选频/跳频、解码保存的 RAW 和 .sub 文件、有限历史、文件浏览、保存、时序分析、整流 RAW 回放 / whole-stream RAW replay、协议模拟（按钮/计数器编辑、每次明确发送后计数器自动前进）。26 个解码模块、23 个编码模块。抓包保留有符号时序、多行 RAW 和截断元数据；截断抓包和已知校验失败不作为有效模拟输入。
- 当前限制 / Current limits：不是完整的 Flipper 功能对齐，也不是生产认证版。设备加密密钥库加载、暴力破解恢复、型号数据库、远程分析器、F4/本田专用射频预设都没移植；加密帧可能解不出。
- 验证状态 / Validation：软件层过了很多测试（ASan/UBSan 下的原生 API 检查、Chrysler 解码检查、JS 前端 mock 场景等），有报告者用自己运行原版 ProtoPirate 的 Flipper 收到了这个 Bruce 构建发出的信号（仅针对测过的那个信号，不代表车真的接受了命令）。构建环境没有硬件测试条件，官方列了一堆上板验证清单（冷启动、SD 读写、CC1101 收/放/模拟、NRF24 通信、EMV 读卡、各模块反复切换）。

**对你的意义**：这是 beta/提议功能，别当稳定工具用；你 ADV 的 1.17-zh 中文包大概率不含这个新的原生 ProtoPirate，能用的话也是老的 JS 版。仅限自有或授权设备，国内对他人使用违法。

来源 / Source：features/protopirate。

---

## 十八、LoRa

入口 / Entry：主菜单 → LoRa。官方：Bruce 设备之间做简单聊天 / simple chat function between Bruce LoRa enabled devices。**需要 LoRa 模块（SX1276 或 SX1262）。** 只能和同样是 Bruce 的设备通信，不能和 Meshtastic、Meshcore 等其他 LoRa 实现互通 / you can only communicate with other Bruce devices。你的两块设备都没内置 LoRa，要外接。

![LoRa 主菜单 LoRa Main Menu](bruce_manual_img/lora-main-menu.png)

![LoRa](bruce_manual_img/lora.png)

来源 / Source：features/lora。

---

## 十九、以太网 Ethernet

入口 / Entry：主菜单 → Ethernet。官方：Bruce 支持 W5500 以太网 SPI 卡，做一些二层和三层攻击 / perform some Layer 2 and Layer 3 attacks。**需要 W5500 模块。**

![以太网主菜单 Ethernet Main Menu](bruce_manual_img/ethernet-main-menu.png)

![以太网 Ethernet](bruce_manual_img/ethernet.png)

- 扫描主机 / Scan Hosts：对网络做 ARP 扫描，还能用主机信息功能扫单台主机的所有端口 / scan all ports of a single host using the Host Info feature。
- SSH 连接 / SSH Connect：尝试用 SSH 连进主机。
- ARP 欺骗 / ARP Spoofing：给主机和网关发假 ARP 响应造成通信中断，是利用二层漏洞做中间人攻击的第一步。
- ARP 投毒 / ARP Poisoning：用随机 MAC 给所有主机和网关发假 ARP 响应，可能让全网混乱、所有设备找不到网关 / cause CAOS in the network。

带攻击字样的仅限自有或授权设备，国内对他人使用违法。

来源 / Source：features/ethernet。
---

## 二十、串口 / Serial

Bruce 接受串口命令输入 / accepts command inputs via serial。支持的命令清单：ir、subghz、music_player、say、led、power、clock、screen、color、tone、gpio、i2c、storage、settings、factory_reset、badusb、js、crypto、uptime、date、free、info、webui、loader。多数兼容 Flipper Zero CLI。

**怎么发命令 / How to Send Commands**：网页终端（Spacehunh Serial Terminal、ESPConnect）、Arduino IDE 串口监视器 / Putty、bash（如 `echo "say My name is Bruce" | busybox microcom -s 115200 /dev/ttyACM0 -t 1000`）、Python 脚本、手机 App（SerialManager、Serial USB Terminal）、WebUI 的 Serial Cmd 按钮、curl（`curl -XPOST "http://bruce.local/cm" -d "cmnd=say My name is Bruce"`）。串口参数：115200 波特率、8 数据位、1 停止位、无校验、无流控 / Speed 115200, 8 data bits, 1 stop bit, no parity, no Flow Control。

**命令参考 / Reference**（官方标注 TODO: incomplete，按原文逐条翻译）：

| 完整命令 / Full command | 参数 / Arguments | 说明 / Description | 别名 / Alias |
|---|---|---|---|
| `ir rx` | `<超时秒数>`（默认 10s） | 读红外信号并打印 dump / Read an IR signal and print dump | |
| `ir rx raw` | `<超时秒数>`（默认 10s） | RAW 模式读红外并打印 | |
| `ir tx` | `<协议> <地址> <解码值>` | 发自定义解码红外信号 | |
| `ir tx_from_file` | `<ir 文件路径>` | 发存好的红外信号 | |
| `subghz rx` | `<超时秒数>`（默认 10s） | 读 RF 信号并打印 | `rf rx` |
| `subghz rx raw` | `<超时秒数>`（默认 10s） | RAW 模式读 RF | `rf rx raw` |
| `subghz tx` | `<解码值> <频率> <te> <count>` | 发自定义解码 RF 信号 | `rf tx` |
| `subghz tx_from_file` | `<sub 文件路径>` | 发存好的 RF 信号 | |
| `music_player` | `<音频文件路径>` | 播放音频（需喇叭）| `play` |
| `tone` | `<频率> <时长>` | 播单个方波音（需喇叭）| `beep` |
| `say` | `<文本>` | 文字转语音（需喇叭）| |
| `led` | `<r/g/b> <0-255>` | 改 UI 主色 | |
| `power` | `<off/reboot/sleep>` | 电源管理 | |
| `clock` | | 显示时钟 UI | |
| `gpio mode` | `<引脚号> <0/1>` | 设 GPIO 模式（0 输入、1 输出）| |
| `gpio set` | `<引脚号> <0/1>` | 直接控制 GPIO（0 关、1 开）| |
| `i2c scan` | | 扫 I2C 总线上的模块并列出 | |
| `storage` | `<list/remove/mkdir/rename/read/write/copy/md5/crc32> <路径>` | 文件管理，路径相对根目录，默认 SD 卡 | `ls, dir, md, ren, cat, type, cp, md5, crc32` |
| `settings` | | 查看所有当前设置 | `set` |
| `settings` | `<名称>` | 查看单个设置值 | `set` |
| `settings` | `<名称> <新值>` | 修改单个设置值 | `set` |
| `factory_reset` | | 把 bruce.conf 恢复默认 | |

**例子 / Examples**（官方原文）：文字转语音 `say My name is Bruce`；关 LG 电视（NEC 解码码）`ir tx NEC 04000000 08000000`；发文件里的红外 `ir tx_from_file AC_LG_SX122CL_off.ir`；发 RF `subghz tx_from_file plug1_on.sub`；发自定义 RF `subghz tx 445533 433920000 174 10`；执行 BadUSB `badusb run_from_file HelloWorld.txt`；设引脚输出 `gpio mode 2 0`；设引脚值 `gpio set 2 0`；读引脚 `gpio read 2`；读文件 `storage read BruceRF/bruce_0.sub`；列根目录 `storage list /`；删文件 `storage remove BruceRF/bruce_0.sub`；扫 I2C `i2c`；看设置 `settings`；改模块设置 `settings RfModule 1`；恢复默认 `factory_reset`。

注意：文件名只在 LittleFS 上区分大小写，且不能含空格/转义符 / Filenames are case-sensitive on LittleFS only and cannot contain spaces/escape chars。

来源 / Source：controlling-device/serial。

---

## 二十一、WebUI

启动 / Start WebUI：主菜单 → Files → WebUI，选"我的网络 / My Network"（用当前 WiFi 或提示连接）或"AP 模式 / AP Mode"（设备自建 WiFi 让你连）。然后浏览器打开 `http://bruce.local` 或屏幕显示的 IP。默认账号 / username `admin`、密码 / password `bruce`（可在 WebUI 设置里改）。

![WebUI](bruce_manual_img/webui.png)

**功能 / Features**：

- 用导航器 / Navigator 看设备屏幕。
- 管理 LittleFS 和 SD 卡的文件/文件夹——顶栏按钮：上传文件 / Upload file、上传文件夹 / Upload folder、新建文件 / Add file、新建文件夹 / Add folder；文件操作按钮：在设备上运行 / Run file、下载 / Download、重命名 / Rename、删除 / Delete。
- 用编辑器 / Editor 编辑文本文件。
- 在设备上运行 .ir / .sub / .js 这类文件 / run certain files。
- 执行串口命令 / Execute serial commands。

**导航器 / Navigator**：右侧按钮——导航 / Navigation、确认 / Enter/Select、长按 / Long Press、返回 / Back/Escape、上一个/下一个 / Previous/Next。也可用键盘：方向键导航、Backspace 返回、Enter 确认、M 长按、PageUp/PageDown 翻页、Escape 关闭导航器、R 刷新屏幕。

![WebUI 导航器 WebUI Navigator](bruce_manual_img/webui-navigator.png)

**编辑器 / Editor**：点文本文件就加载编辑器。快捷键像 VS Code：CTRL+S 保存 / Save、ALT+ENTER 在设备上运行 / Run、CTRL+/ 注释切换 / comments、TAB/SHIFT+TAB 增减缩进 / indenting。

![WebUI 编辑器 WebUI Editor](bruce_manual_img/webui-editor.png)

**串口命令 / Serial Commands**：顶栏 `Serial Cmd` 按钮发命令到设备。

**设置 / Settings**：改 WebUI 账号密码 / Change WebUI Credentials、导航遮罩开关 / Navigating Overlay、重启 / Reboot。

![WebUI 设置 WebUI Settings](bruce_manual_img/webui-settings.png)

**开机自启 / Automatically Starting WebUI**：① Config → Startup WiFi → Enable（开机激活 WiFi）；② Config → Startup App → WebUI（设 WebUI 为启动应用）。

> **再提醒一次**：你的 ADV 因无 PSRAM + WiFi + SD 内存不足，WebUI 基本起不来，别在这上面耗时间，传文件改用 Connect 或串口。

来源 / Source：controlling-device/webui。

---

## 二十二、无头模式 / Headless Mode

没屏幕没按键也能用设备 / use a device without a screen and buttons。设置 / Setup：① 串口连上设备 → ② 发 `wifi add 网络名 密码`（连 WiFi）→ ③ 发 `webui`（启动 WebUI）→ ④ 发 `info` 看分配到的 IP → ⑤ 浏览器用这个 IP 连 WebUI。然后可用 WebUI 导航器开启"开机连 WiFi / WiFi at Startup"（Config → Startup WiFi）和"开机起 WebUI / WebUI at Startup"（Config → Startup App → WebUI）。

来源 / Source：controlling-device/headless-mode。
---

## 二十三、外接模块 / External Modules

已在前文功能章详细讲的三个模块，这里做索引和补充。

**CC1101（Sub-GHz 射频收发）**：低功耗 sub-1GHz 收发模块，是 RF 章（第五章）_scan/copy、频谱、干扰_的硬件基础。你在 Bruce 里要：关机接好模块 → 开机 → **RF → Config → RF Module → 选 "CC1101 on SPI"**。若报 "CC1101 not found" 就关机复查接线。可设自定义频率（支持 300-348MHz、387-464MHz、779-928MHz 三个子段），设空或非法会回到默认 433.92MHz；这个设置只影响_接收和干扰_，从 .sub 文件发射永远用文件里写的频率。

![CC1101 模块 CC1101 Module](bruce_manual_img/cc1101.png)

**接法要点 / Wiring**：官方按设备给了接线图（StickC、StickS3、Cardputer、Cardputer Adv 都有）。**你的 Cardputer ADV 用 CC1101 帽，cs=5 / io0=15**。StickC Plus2/1 的引脚是 GDO0=25、SS=26、MOSI=32、SCK=0、MISO=33。Cardputer 需要 microSD sniffer 和焊接，GDO0 接 Grove SDA(2)、CSN 接 Grove SCL(1)。

**NRF24（2.4GHz）**：见第八章。官方还提到 GT24、GT24 Mini 替代型号。

**SD 卡模块 / SD Card Module**：给没有内置读卡器的设备加 SD 卡支持，官方给了 StickC、StickS3 的接线图。

![SD 卡模块 SD Card Module](bruce_manual_img/sd-card-module.png)

来源 / Source：external-modules/cc1101、external-modules/nrf24、external-modules/sd-card-module。

---

## 二十四、配套 App / Companion Apps

两个独立项目、独立发布 / separate projects with separate releases：

- **Bruce App**（桌面 + 安卓 / desktop and Android）：刷固件、跑串口命令、实时镜像设备屏幕 / flash firmware, run serial commands, mirror the device screen live。
- **Bruce Remote for iOS**（iPhone）：走 BLE 连接，屏幕镜像 + 方向键驱动真实固件菜单，还有 IR/Sub-GHz/NFC 抓放、文件管理、离线抓包库和社区应用商店。

| 平台 / Platform | 文件名 / File | 来源 / Source |
|---|---|---|
| Linux (x86-64) | `BruceApp-linux-x86-64-latest.zip` | Bruce App releases |
| Windows | `BruceApp-windows-latest.zip` | Bruce App releases |
| macOS | `BruceApp-macos-latest.zip` | Bruce App releases |
| Android | `signed-bruce-app-release.apk` | Bruce App releases |
| iOS / iPadOS | `Bruce-app-ios.ipa` | Bruce Remote releases |

两个 App 都在准备上 Apple App Store、Google Play、F-Droid，在那之前用 GitHub release 下载。

安装要点 / Installing：Linux 解压 app-image，刷固件需 `pip install esptool`，串口要把用户加进 dialout/uucp 组；Windows 解压装 .exe（SmartScreen 警告选 More info → Run anyway），装 CP210x/CH340 驱动；macOS 装 .dmg（未公证，需右键 Open 或清 quarantine 标记）；Android 装 apk（允许安装未知来源，USB 连接需 OTG）；iOS 用 Sideloadly/AltStore（免费 Apple ID，7 天过期）或 Xcode（付费账号一年），**需 iOS 17+ 且设备开 BLE API（Config → Advanced → Toggle BLE API，默认关）**。Bruce Remote 不能刷固件（iOS 没有 Web Serial/USB serial，固件也没 OTA 路径）。

连接 / Connecting：Bruce App 走 USB 串口刷机和命令，屏幕镜像要在设备上开 WebUI、连 Bruce WiFi AP、填 bruce.local 或 IP 后 Start Mirror。Bruce Remote 只走 BLE，开 BLE API 后点 Connect，设备广播名是 `Bruce`。

来源 / Source：companion-apps。

---

## 二十五、安装 / How to Install

5 种方式 / 5 methods，最简单的是官方网页刷机器 / Web Flasher（https://bruce.computer/flasher）：

1. **官方网页刷机器 / Official Web Flasher**：最简单 / the easiest way。
2. **Bruce App**：桌面或安卓刷机。
3. **Launcher**：刷一次 Launcher 后能 OTA 更新 Bruce 和很多其他固件 / over-the-air updates。
4. **M5Burner**：M5Stack 官方工具，设备类别里搜 Bruce 点 Burn（官方构建由 owner 上传、带照片）。
5. **手动刷机 / Manual Flashing**：从 Web Flasher 下 bin，用 esptool `esptool.py --port /dev/ttyACM0 write_flash 0x00000 Bruce_device_version.bin`；备用网页刷机器有 ESPWebTool、ESPConnect。

> 你两块设备已经是 Bruce 中文版（ADV 1.17-zh / S3 1.16.1-cn），本章只在需要重刷或升级时用。

来源 / Source：how-to-install。

---

## 二十六、常见问题 / FAQ

**怎么传文件到 SD/LittleFS 或从里面传出 / transfer files**：用 WebUI（官方 FAQ 写的，但你 ADV 起不来 WebUI，改用 Connect 或串口 + 大容量存储）。

**默认密码 / Default passwords**：AP 模式 WiFi 密码 `brucenet`；WebUI 账号 `admin` 密码 `bruce`（WebUI 设置里可改）。

**红外/RF 收发不灵 / not working**：

- 红外要发射和接收之间有视线 / line-of-sight，实体物会挡，阳光也会干扰。
- RF 全向传播、不需要视线，但金属物体会挡。
- 把收发两端靠近（<10cm），便宜模块距离差或噪声大。
- 非官方模块核对引脚（设置里可改）。
- 查模块发射时是否在动：红外可用手机摄像头看 LED 闪不闪；用万用表/示波器查数据脚；用另一台设备对比（RF 用 rtl_433，红外用 Tasmota 或 Broadlink RM4 Pro）。
- 多数 RF 模块只支持 433MHz + ASK/OOK，确认你的 .sub 文件兼容。
- 查串口日志的错误，有些信号解不出来 / fail to decode。
- 就算解出来了，设备可能用滚动码 / rolling codes 防重放。

**我的设备少了某功能 / Feature X missing**：看 Bruce 官网底部的兼容设备表，例如 BadUSB 只在 ESP32-S3 设备上可用（你两块都是 S3，OK）。

**板子不支持 / board not supported**：要自己移植 Bruce，看官方 Porting to Devices 文档。

**SD 卡能放什么文件**：官方 firmware 仓库 sd_files 目录有示例（Evil Portals、NFC、Infrared）。外部资源：RF .sub 文件（FlipperZero-Subghz-DB）、红外 .ir 文件（Flipper-IRDB）。

**怎么自定义 Bruce / customize**：文件系统根目录放 `boot.jpg` 或 `boot.gif` 当开机图，`boot.wav` 当开机音；也能用 LittleFS/SD 管理器直接在设备上渲染图片。

来源 / Source：faq。

---

## 二十七、你的两块设备怎么用 / Device usability matrix

| 功能 / Feature | Cardputer ADV（1.17-zh） | M5StickS3（1.16.1-cn） |
|---|---|---|
| WiFi 全部功能 | 板载可用 | 板载可用 |
| BLE 全部功能 | 板载可用 | 板载可用（BLE API 需在 Config→Advanced 打开）|
| IR 红外 | 内置发射，可用 | 内置，可用 |
| BadUSB | S3 芯片，可用 | S3 芯片，可用 |
| RF（需 CC1101） | 已配帽 cs=5/io0=15，可用 | 需外接 CC1101 |
| NRF24 2.4G 干扰 | 需外接 NRF24 | 需外接 NRF24 |
| RFID/NFC | 需外接 PN532/ST25R3916 | 需外接 |
| GPS | 需外接 GPS | 需外接 |
| FM 发射 | 需外接 Si4713 | 需外接 Si4713 |
| LoRa 聊天 | 需外接 SX1276/SX1262 | 需外接 |
| 以太网攻击 | 需外接 W5500 | 需外接 W5500 |
| WebUI | **内存不足基本起不来**，改用 Connect/串口 | 可用 |
| 串口命令 | 可用 | 可用 |
| 键盘快捷键 | 有（ADV 是 Cardputer）| 无（Stick 无全键盘）|
| ProtoPirate | beta/提议版，中文包大概率不含 | 同左 |

---

## 全篇红线 / Standing legal note（全手册通用，不重复展开）

本手册包含 Deauth、Evil Portal、Karma、Beacon Spam、Jammer、BLE Spam、暴力破解、ARP 欺骗/投毒、BadUSB 等攻击功能的官方原文翻译。**以上全部仅限自有或授权设备，国内对他人使用违法。** 翻译是为了让你看懂设备菜单，不是授权你拿它去动别人的设备。

**文档结束 / End of manual**。内容唯一权威来源：https://wiki.bruce.computer/ 。截图 47 张均为该 wiki 官方图，本地路径 `bruce_manual_img/`。官方未详述处已逐项标注。