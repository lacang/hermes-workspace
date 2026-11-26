---
permalink: vault/03-research/设备/bruce-汉化审计与补全表
title: Bruce汉化审计与补全表
type: note
---

# Bruce 固件汉化审计与补全表

生成时间：2026-11-26　审计对象：Bruce-Cardputer-zh 1.17-zh（当前 ADV 板上版本）　对照：官方 BruceDevices/firmware 源码

## 结论

- 字典原有 **413** 条译文，本次新增 **263** 条真实中文（新字典 **676** 条）；另有 **83** 条技术代号有意保留英文。
- 缺失清单：**17** 个页标题 + **308** 个菜单行/状态 + **22** 条帮助提示，逐条见下表（共 347 行）。
- 新译文用到 543 个汉字，字库 7445 码点 **全覆盖**，不会出现豆腐块。
- 可刷固件：**5,014,576 字节（/opt/data/cache/scratch/bruce_src/zhm/Bruce-Cardputer-zh-main/Bruce-m5stack-cardputer.bin）**；SHA-256：`708159b3d8546a80888c37fc02c4ca5935bcc463b55a19bb5e7277455a09c850`。
- 真机验证：**未做**（本次无串口/刷机链路），不把编译成功当成功能成功。

## 一、审计方法

1. 拉取中文仓库 `sunshinexk/Bruce-Cardputer-zh`（main 分支，1733 文件）与官方 `BruceDevices/firmware` 对照。
2. 翻译机制：`lang/zh_CN.json` 是「英文原文→中文」字典，`tools/gen_zh_lang.py` 生成 `src/core/lang/zh_strings.cpp`；运行时 `bruceTranslate()` 按英文原文精确查表，**查不到就显示英文**——这就是用户看到的「标题只有英文」的根因。
3. 从 535 个源码文件抽取 `loopOptions` 标题参数、`emplace_back/push_back` 菜单标签、`return "..."` 名称，得 UI 字符串全集，与字典做差集。
4. 标题类按用户要求做成「中文 English」对照（如「捕获模式 Capture Mode」）。

## 二、优先级说明

- **P0**：页标题（`loopOptions` 的标题参数），用户明确点名的问题，全部中英对照。
- **P1**：菜单项/按钮/状态行，用户在菜单里逐行看到的文字。
- **P2**：帮助提示文本。
- **P3**：技术代号（卡型号、加密套件、协议名、错误码、单位、头文件名），保留英文是专业判断，避免误译，非漏翻。

## 三、缺失清单与补全表（逐条）

| 优先级 | 类别 | 原文（字典 key） | 建议翻译 | 所在模块 | 位置 |
|---|---|---|---|---|---|
| P0 | 页标题 | `Capture Mode` | 捕获模式 Capture Mode | wifi | sniffer.cpp:1332 |
| P0 | 页标题 | `Channel` | 信道 Channel | wifi | sdr.cpp:701 |
| P0 | 页标题 | `Current: ` | 当前: Current:  | src | settings.cpp:1541 |
| P0 | 页标题 | `Frequency` | 频率 Frequency | wifi | sdr.cpp:1197 |
| P0 | 页标题 | `I2C Devices` | I2C 设备 I2C Devices | wire | i2c_bus.cpp:217 |
| P0 | 页标题 | `NetCut ARP` | ARP 断网 NetCut ARP | wifi | netcut.cpp:874 |
| P0 | 页标题 | `Proceed with Factory Reset?` | 继续恢复出厂设置? Proceed with Factory Reset? | rfid | chameleon.cpp:280 |
| P0 | 页标题 | `RF scan options` | 射频扫描选项 RF scan options | rf | rf_scan.cpp:736 |
| P0 | 页标题 | `RF signal` | 射频信号 RF signal | rf | rf_scan.cpp:677 |
| P0 | 页标题 | `RF threshold` | 射频阈值 RF threshold | rf | rf_scan.cpp:872 |
| P0 | 页标题 | `RX Gain` | 接收增益 RX Gain | wifi | sdr.cpp:1168 |
| P0 | 页标题 | `Sample rate` | 采样率 Sample rate | wifi | sdr.cpp:1152 |
| P0 | 页标题 | `Set Emulation Slot` | 设置模拟槽位 Set Emulation Slot | rfid | chameleon.cpp:248 |
| P0 | 页标题 | `SPI Clock` | SPI 时钟 SPI Clock | wire | spi_bus.cpp:138 |
| P0 | 页标题 | `SUMP Mode` | SUMP 模式 SUMP Mode | wire | sump_server.cpp:262 |
| P0 | 页标题 | `Targets` | 目标 Targets | NRF24 | nrf_mousejack.cpp:927 |
| P0 | 页标题 | `TX Power` | 发射功率 | wifi | sdr.cpp:1143 |
| P1 | 菜单行/状态 | ` - HID Service` |  - HID 服务 | ble | BLE_Suite.cpp:5503 |
| P1 | 菜单行/状态 | ` -Clone tag` |  -克隆标签 | rfid | srix_tool.cpp:145 |
| P1 | 菜单行/状态 | ` -Save dump` |  -保存转储 | rfid | srix_tool.cpp:144 |
| P1 | 菜单行/状态 | ` -Write to tag` |  -写入标签 | rfid | srix_tool.cpp:150 |
| P1 | 菜单行/状态 | ` more` |  更多 | ble | BLE_Suite.cpp:4633 |
| P1 | 菜单行/状态 | `*HIDDEN*` | *隐藏* | wifi | karma_attack.cpp:932 |
| P1 | 菜单行/状态 | `*WILDCARD*` | *通配符* | wifi | karma_attack.cpp:940 |
| P1 | 菜单行/状态 | `+ Add New Custom Name` | + 添加自定义名称 | ble | ble_spam.cpp:1102 |
| P1 | 菜单行/状态 | `--- Actions ---` | --- 操作 --- | wifi | netcut.cpp:855 |
| P1 | 菜单行/状态 | `<< Back` | << 返回 | wifi | netcut.cpp:808 |
| P1 | 菜单行/状态 | `>> Resume <<` | >> 恢复 << | wifi | netcut.cpp:779 |
| P1 | 菜单行/状态 | `>> Save & Start <<` | >> 保存并启动 << | wifi | netcut.cpp:722 |
| P1 | 菜单行/状态 | `ACTIVATED` | 已激活 (ACTIVATED) | rfid | ST25R3916.cpp:38 |
| P1 | 菜单行/状态 | `Address: ` | 地址:  | ble | BLE_Suite.cpp:5339 |
| P1 | 菜单行/状态 | `AddressSpoof` | 地址伪装（AddressSpoof） | ble | BLE_Suite.cpp:1055 |
| P1 | 菜单行/状态 | `Android` | 安卓 | ble | ble_spam.cpp:1086 |
| P1 | 菜单行/状态 | `AndroidJustWorks` | 安卓自动配对（AndroidJustWorks） | ble | BLE_Suite.cpp:1053 |
| P1 | 菜单行/状态 | `AP Mode` | AP 模式 | rfid | PN532KillerTools.cpp:925 |
| P1 | 菜单行/状态 | `Apple` | 苹果 | ble | ble_spam.cpp:1067 |
| P1 | 菜单行/状态 | `AppleSpoof` | 苹果伪装（AppleSpoof） | ble | BLE_Suite.cpp:1045 |
| P1 | 菜单行/状态 | `Attack chain completed` | 攻击链完成 | ble | BLE_Suite.cpp:5280 |
| P1 | 菜单行/状态 | `AVRCP Service Present: ` | 存在 AVRCP 服务:  | ble | BLE_Suite.cpp:2614 |
| P1 | 菜单行/状态 | `BadUSB Run` | 运行 BadUSB | src | sd_functions.cpp:799 |
| P1 | 菜单行/状态 | `Battery: ` | 电量:  | ble | BLE_Suite.cpp:5347 |
| P1 | 菜单行/状态 | `Beacon` | 信标 | ble | ble_spam.cpp:1125 |
| P1 | 菜单行/状态 | `BLE:ON` | BLE:开 | rfid | PN532KillerTools.cpp:476 |
| P1 | 菜单行/状态 | `BootProtocol` | 启动协议（BootProtocol） | ble | BLE_Suite.cpp:1050 |
| P1 | 菜单行/状态 | `Capture exceeds 60 seconds` | 捕获超过 60 秒 | rf | rf_stream.cpp:35 |
| P1 | 菜单行/状态 | `CH` | 信道 | wifi | sdr.cpp:639 |
| P1 | 菜单行/状态 | `CH ` | 信道  | wifi | sdr.cpp:699 |
| P1 | 菜单行/状态 | `Check tag` | 检查标签 | rfid | tag_o_matic.cpp:125 |
| P1 | 菜单行/状态 | `Clear List` | 清空列表 | rf | rf_scan.cpp:728 |
| P1 | 菜单行/状态 | `Clear Recent` | 清除最近记录 | rf | rf_utils.cpp:542 |
| P1 | 菜单行/状态 | `Close menu` | 关闭菜单 | others | ibutton.cpp:324 |
| P1 | 菜单行/状态 | `Connected: ` | 已连接:  | ble | BLE_Suite.cpp:5340 |
| P1 | 菜单行/状态 | `Connection: ` | 连接:  | ble | BLE_Suite.cpp:5398 |
| P1 | 菜单行/状态 | `ConnectionParam` | 连接参数（ConnectionParam） | ble | BLE_Suite.cpp:1047 |
| P1 | 菜单行/状态 | `Copy->LittleFS` | 复制到 LittleFS | src | sd_functions.cpp:736 |
| P1 | 菜单行/状态 | `Copy->SD` | 复制到 SD | src | sd_functions.cpp:738 |
| P1 | 菜单行/状态 | `Counter step` | 计数步长 | rf | rf_send.cpp:116 |
| P1 | 菜单行/状态 | `Custom MHz...` | 自定义 MHz... | wifi | sdr.cpp:1182 |
| P1 | 菜单行/状态 | `Custom UID` | 自定义 UID | rfid | tag_o_matic.cpp:124 |
| P1 | 菜单行/状态 | `Cut All` | 切断全部 | wifi | netcut.cpp:857 |
| P1 | 菜单行/状态 | `DATAEXCHANGE` | 数据交换 (DATAEXCHANGE) | rfid | ST25R3916.cpp:39 |
| P1 | 菜单行/状态 | `DEACTIVATION` | 停用 (DEACTIVATION) | rfid | ST25R3916.cpp:40 |
| P1 | 菜单行/状态 | `Deauth ALL Clients` | 解除认证所有客户端 | wifi | deauther.cpp:1176 |
| P1 | 菜单行/状态 | `Deauth Frames` | 解除认证帧 | wifi | sniffer.cpp:779 |
| P1 | 菜单行/状态 | `Default MAC` | 默认 MAC | core | wifi_mac.cpp:77 |
| P1 | 菜单行/状态 | `Delete` | 删除 | rf | rf_scan.cpp:672 |
| P1 | 菜单行/状态 | `Device appears to be patched` | 设备似乎已修复 | ble | BLE_Suite.cpp:4589 |
| P1 | 菜单行/状态 | `Device Info: ` | 设备信息:  | ble | BLE_Suite.cpp:5348 |
| P1 | 菜单行/状态 | `Device may be vulnerable to` | 设备可能存在以下漏洞 | ble | BLE_Suite.cpp:4586 |
| P1 | 菜单行/状态 | `DEVICE PROFILE REPORT` | 设备分析报告 | ble | BLE_Suite.cpp:5338 |
| P1 | 菜单行/状态 | `Device vulnerable to CVE-2025-36911` | 设备存在 CVE-2025-36911 漏洞 | ble | HFP_Exploit.cpp:94 |
| P1 | 菜单行/状态 | `Disable Auto-Portal` | 禁用自动门户 | wifi | karma_attack.cpp:1969 |
| P1 | 菜单行/状态 | `EAPOL/Handshakes` | EAPOL/握手包 | wifi | sniffer.cpp:780 |
| P1 | 菜单行/状态 | `Emulate Tag` | 模拟标签 | rfid | pn532ble.cpp:82 |
| P1 | 菜单行/状态 | `Emulate tag` | 模拟标签 | rfid | tag_o_matic.cpp:127 |
| P1 | 菜单行/状态 | `Erase tag` | 擦除标签 | rfid | tag_o_matic.cpp:137 |
| P1 | 菜单行/状态 | `ERR: assign pin_a` | 错误：分配引脚A | wire | continuity.cpp:202 |
| P1 | 菜单行/状态 | `ERR: assign TCK/TMS/TDI/TDO first` | 错误：请先分配 TCK/TMS/TDI/TDO | wire | jtag_scan.cpp:63 |
| P1 | 菜单行/状态 | `ERR: bus not started` | 错误：总线未启动 | wire | spi_bus.cpp:77 |
| P1 | 菜单行/状态 | `ERR: bus unavailable` | 错误：总线不可用 | wire | i2c_bus.cpp:76 |
| P1 | 菜单行/状态 | `ERR: capture failed (pins/heap/aborted)` | 错误：捕获失败（引脚/内存/已中止） | wire | logic_analyzer.cpp:537 |
| P1 | 菜单行/状态 | `ERR: need hex byte pairs` | 错误：需要十六进制字节对 | wire | spi_bus.cpp:81 |
| P1 | 菜单行/状态 | `ERR: no ack (addr)` | 错误：无应答（地址） | wire | i2c_bus.cpp:30 |
| P1 | 菜单行/状态 | `ERR: no flash detected` | 错误：未检测到闪存 | wire | spi_bus.cpp:103 |
| P1 | 菜单行/状态 | `ERR: no JTAG target found` | 错误：未找到 JTAG 目标 | wire | jtag_scan.cpp:88 |
| P1 | 菜单行/状态 | `ERR: pins must be distinct` | 错误：引脚必须不同 | wire | continuity.cpp:203 |
| P1 | 菜单行/状态 | `ERR: read failed` | 错误：读取失败 | wire | i2c_bus.cpp:31 |
| P1 | 菜单行/状态 | `ERR: res must divide 80000000 (20000..80000000)` | 错误：分辨率须整除 80000000（20000..80000000） | wire | logic_analyzer.cpp:518 |
| P1 | 菜单行/状态 | `Every 10 Packets` | 每 10 个数据包 | ble | ble_spam.cpp:805 |
| P1 | 菜单行/状态 | `Every 2 Packets` | 每 2 个数据包 | ble | ble_spam.cpp:802 |
| P1 | 菜单行/状态 | `Every 25 Packets` | 每 25 个数据包 | ble | ble_spam.cpp:806 |
| P1 | 菜单行/状态 | `Every 3 Packets` | 每 3 个数据包 | ble | ble_spam.cpp:803 |
| P1 | 菜单行/状态 | `Every 5 Packets` | 每 5 个数据包 | ble | ble_spam.cpp:804 |
| P1 | 菜单行/状态 | `Every 50 Packets` | 每 50 个数据包 | ble | ble_spam.cpp:807 |
| P1 | 菜单行/状态 | `Every Packet` | 每个数据包 | ble | ble_spam.cpp:801 |
| P1 | 菜单行/状态 | `Failed to connect for profiling` | 连接失败，无法分析 | ble | BLE_Suite.cpp:5355 |
| P1 | 菜单行/状态 | `FastPair Attack: ` | FastPair 攻击:  | ble | BLE_Suite.cpp:5276 |
| P1 | 菜单行/状态 | `FastPair Buffer Overflow: ` | FastPair 缓冲区溢出:  | ble | BLE_Suite.cpp:2589 |
| P1 | 菜单行/状态 | `FASTPAIR DEVICES FOUND` | 发现 FastPair 设备 | ble | BLE_Suite.cpp:4626 |
| P1 | 菜单行/状态 | `Filetype: Bruce SubGhz File Version: 1 ` | 文件类型：Bruce SubGhz 文件 版本：1  | rf | rf_utils.cpp:19 |
| P1 | 菜单行/状态 | `Filter = All` | 过滤 = 全部 | rf | rf_scan.cpp:713 |
| P1 | 菜单行/状态 | `Filter = Code` | 过滤 = 编码 | rf | rf_scan.cpp:708 |
| P1 | 菜单行/状态 | `Found: ` | 发现:  | ble | BLE_Suite.cpp:5399 |
| P1 | 菜单行/状态 | `Freq: ` | 频率:  | wifi | sdr.cpp:1261 |
| P1 | 菜单行/状态 | `Full Sniff` | 完整嗅探 | wifi | sniffer.cpp:778 |
| P1 | 菜单行/状态 | `Gain: ` | 增益:  | wifi | sdr.cpp:1263 |
| P1 | 菜单行/状态 | `GET failed` | GET 请求失败 | src | net_utils.cpp:28 |
| P1 | 菜单行/状态 | `Google Login` | Google 登录 | wifi | karma_attack.cpp:1811 |
| P1 | 菜单行/状态 | `HF` | 高频 (HF) | rfid | chameleon.cpp:532 |
| P1 | 菜单行/状态 | `HFP access achieved` | 已获取 HFP 访问权限 | ble | HFP_Exploit.cpp:95 |
| P1 | 菜单行/状态 | `HFP ATTACK CHAIN SUCCESS` | HFP 攻击链成功 | ble | HFP_Exploit.cpp:90 |
| P1 | 菜单行/状态 | `HFP Attack: ` | HFP 攻击:  | ble | BLE_Suite.cpp:5262 |
| P1 | 菜单行/状态 | `HFP VULNERABILITY TEST` | HFP 漏洞测试 | ble | BLE_Suite.cpp:4580 |
| P1 | 菜单行/状态 | `HFP-based attacks` | 基于 HFP 的攻击 | ble | BLE_Suite.cpp:4587 |
| P1 | 菜单行/状态 | `HFP: Not detected` | HFP: 未检测到 | ble | BLE_Suite.cpp:5302 |
| P1 | 菜单行/状态 | `HID Injection: ` | HID 注入:  | ble | BLE_Suite.cpp:5268 |
| P1 | 菜单行/状态 | `HID Service Present: ` | 存在 HID 服务:  | ble | BLE_Suite.cpp:2613 |
| P1 | 菜单行/状态 | `HID SERVICES FOUND:` | 发现 HID 服务: | ble | BLE_Suite.cpp:5523 |
| P1 | 菜单行/状态 | `HID VULNERABILITY TEST` | HID 漏洞测试 | ble | BLE_Suite.cpp:4706 |
| P1 | 菜单行/状态 | `HID Vulnerable: ` | HID 存在漏洞:  | ble | BLE_Suite.cpp:4709 |
| P1 | 菜单行/状态 | `Hidden SSID` | 隐藏 SSID | core | wifi_common.cpp:257 |
| P1 | 菜单行/状态 | `HIGH` | 高 | ble | ble_spam.cpp:791 |
| P1 | 菜单行/状态 | `IDLE` | 空闲 (IDLE) | rfid | ST25R3916.cpp:30 |
| P1 | 菜单行/状态 | `Info` | 信息 | wifi | netcut.cpp:794 |
| P1 | 菜单行/状态 | `Invalid combined pulse` | 无效组合脉冲 | rf | rf_stream.cpp:38 |
| P1 | 菜单行/状态 | `Invalid pulse` | 无效脉冲 | rf | rf_stream.cpp:33 |
| P1 | 菜单行/状态 | `LF` | 低频 (LF) | rfid | chameleon.cpp:324 |
| P1 | 菜单行/状态 | `LISTEN_TECHDETECT` | 监听技术检测 (LISTEN_TECHDETECT) | rfid | ST25R3916.cpp:37 |
| P1 | 菜单行/状态 | `LittleFS faces` | LittleFS 表情 | pwnagotchi | spam.cpp:266 |
| P1 | 菜单行/状态 | `Load Dump` | 加载转储 | rfid | pn532ble.cpp:88 |
| P1 | 菜单行/状态 | `Load dump` | 加载转储 | rfid | srix_tool.cpp:148 |
| P1 | 菜单行/状态 | `Load from file` | 从文件加载 | others | ibutton.cpp:317 |
| P1 | 菜单行/状态 | `Lock` | 锁定 | rf | rf_protopirate.cpp:111 |
| P1 | 菜单行/状态 | `LOW` | 低 | ble | ble_spam.cpp:793 |
| P1 | 菜单行/状态 | `Main menu` | 主菜单 | others | ibutton.cpp:325 |
| P1 | 菜单行/状态 | `Manual entry` | 手动输入 | rfid | tag_o_matic.cpp:641 |
| P1 | 菜单行/状态 | `MAX` | 最高 | ble | ble_spam.cpp:790 |
| P1 | 菜单行/状态 | `Max ` | 最大  | wifi | sdr.cpp:1166 |
| P1 | 菜单行/状态 | `MEDIUM` | 中 | ble | ble_spam.cpp:792 |
| P1 | 菜单行/状态 | `Mode = Decode` | 模式 = 解码 | rf | rf_scan.cpp:703 |
| P1 | 菜单行/状态 | `Mode = RAW` | 模式 = RAW | rf | rf_scan.cpp:698 |
| P1 | 菜单行/状态 | `My Network` | 我的网络 | rfid | PN532KillerTools.cpp:915 |
| P1 | 菜单行/状态 | `NO_INTERNET_ACCESS` | 无网络访问（NO_INTERNET_ACCESS） | src | net_utils.cpp:18 |
| P1 | 菜单行/状态 | `Noise Jam` | 噪声干扰 | wifi | sdr.cpp:1225 |
| P1 | 菜单行/状态 | `NONE` | 无 (NONE) | src/wifi | ap_info.cpp:30 |
| P1 | 菜单行/状态 | `NOTINIT` | 未初始化 (NOTINIT) | rfid | ST25R3916.cpp:29 |
| P1 | 菜单行/状态 | `Now pivot to other attacks...` | 现在转向其他攻击... | ble | HFP_Exploit.cpp:97 |
| P1 | 菜单行/状态 | `Offline: ` | 离线:  | wifi | netcut.cpp:700 |
| P1 | 菜单行/状态 | `OK ` | 正常  | wire | spi_bus.cpp:122 |
| P1 | 菜单行/状态 | `OK 0x` | 正常 0x | wire | i2c_bus.cpp:32 |
| P1 | 菜单行/状态 | `OK HELD (probe driven by another device; results invalid)` | 正常 保持（探头由其他设备驱动，结果无效） | wire | continuity.cpp:208 |
| P1 | 菜单行/状态 | `OK OPEN` | 正常 开路 | wire | continuity.cpp:209 |
| P1 | 菜单行/状态 | `Online: ` | 在线:  | wifi | netcut.cpp:711 |
| P1 | 菜单行/状态 | `Only EAPOL/HS` | 仅 EAPOL/HS | wifi | sniffer.cpp:1326 |
| P1 | 菜单行/状态 | `OPEN` | 开放 (OPEN) | gps/wifi | ap_info.cpp:14 |
| P1 | 菜单行/状态 | `Option ` | 选项  | bjs_interpreter | menu_js.cpp:43 |
| P1 | 菜单行/状态 | `Play IQ` | 播放 IQ | wifi | sdr.cpp:1246 |
| P1 | 菜单行/状态 | `PN532 Info` | PN532 信息 | rfid | srix_tool.cpp:152 |
| P1 | 菜单行/状态 | `PN532 limitation: only IDm/PMm identity is emulated, ` | PN532 限制: 仅模拟 IDm/PMm 身份,  | rfid | PN532.cpp:842 |
| P1 | 菜单行/状态 | `PN532 limitation: only the NDEF content is emulated (as a ` | PN532 限制: 仅模拟 NDEF 内容 (作为  | rfid | PN532.cpp:846 |
| P1 | 菜单行/状态 | `POLL_ACTIVATION` | 轮询激活 (POLL_ACTIVATION) | rfid | ST25R3916.cpp:36 |
| P1 | 菜单行/状态 | `POLL_COLAVOIDANCE` | 轮询防冲突 (POLL_COLAVOIDANCE) | rfid | ST25R3916.cpp:34 |
| P1 | 菜单行/状态 | `POLL_SELECT` | 轮询选择 (POLL_SELECT) | rfid | ST25R3916.cpp:35 |
| P1 | 菜单行/状态 | `POLL_TECHDETECT` | 轮询技术检测 (POLL_TECHDETECT) | rfid | ST25R3916.cpp:33 |
| P1 | 菜单行/状态 | `Preconnection` | 预连接（Preconnection） | ble | BLE_Suite.cpp:1054 |
| P1 | 菜单行/状态 | `Protocol engine is busy` | 协议引擎忙 | rf | rf_stream.cpp:42 |
| P1 | 菜单行/状态 | `QR code` | 二维码 | src | sd_functions.cpp:851 |
| P1 | 菜单行/状态 | `QUICK VULNERABILITY TEST` | 快速漏洞测试 | ble | BLE_Suite.cpp:5310 |
| P1 | 菜单行/状态 | `Random / All` | 随机 / 全部 | ble | ble_spam.cpp:1066 |
| P1 | 菜单行/状态 | `Random Device Spam` | 随机设备广播 | ble | ble_spam.cpp:1113 |
| P1 | 菜单行/状态 | `Range` | 范围 | rf | rf_scan.cpp:694 |
| P1 | 菜单行/状态 | `Rate: ` | 速率:  | wifi | sdr.cpp:1264 |
| P1 | 菜单行/状态 | `RAW capture exceeds pulse limit` | RAW 捕获超过脉冲限制 | rf | rf_stream.cpp:31 |
| P1 | 菜单行/状态 | `Re-Scan` | 重新扫描 | wifi | netcut.cpp:871 |
| P1 | 菜单行/状态 | `Read EM4100` | 读取 EM4100 | rfid | pn532ble.cpp:117 |
| P1 | 菜单行/状态 | `Read ISO15693` | 读取 ISO15693 | rfid | pn532ble.cpp:116 |
| P1 | 菜单行/状态 | `Read Tag` | 读取标签 | rfid | pn532ble.cpp:81 |
| P1 | 菜单行/状态 | `Read UID` | 读取 UID | rfid | srix_tool.cpp:147 |
| P1 | 菜单行/状态 | `Record IQ` | 录制 IQ | wifi | sdr.cpp:1238 |
| P1 | 菜单行/状态 | `Reload Templates` | 重新加载模板 | wifi | karma_attack.cpp:1978 |
| P1 | 菜单行/状态 | `Repeat` | 重复 | rf | rf_send.cpp:119 |
| P1 | 菜单行/状态 | `Replay` | 重放 | rf | rf_scan.cpp:666 |
| P1 | 菜单行/状态 | `Replay as RAW` | 以 RAW 重放 | rf | rf_scan.cpp:668 |
| P1 | 菜单行/状态 | `Reset buffer` | 重置缓冲区 | others | ibutton.cpp:320 |
| P1 | 菜单行/状态 | `Resume All` | 恢复全部 | wifi | netcut.cpp:864 |
| P1 | 菜单行/状态 | `Router Update` | 路由器更新 | wifi | karma_attack.cpp:1812 |
| P1 | 菜单行/状态 | `Run in background` | 后台运行 | core | webInterface.cpp:784 |
| P1 | 菜单行/状态 | `Samsung` | 三星 | ble | ble_spam.cpp:1109 |
| P1 | 菜单行/状态 | `Save = Auto` | 保存 = 自动 | rf | rf_scan.cpp:718 |
| P1 | 菜单行/状态 | `Save = Manual` | 保存 = 手动 | rf | rf_scan.cpp:723 |
| P1 | 菜单行/状态 | `Save as RAW` | 另存为 RAW | rf | rf_scan.cpp:671 |
| P1 | 菜单行/状态 | `Save Dump` | 保存转储 | rfid | pn532ble.cpp:85 |
| P1 | 菜单行/状态 | `Save file` | 保存文件 | rfid | tag_o_matic.cpp:128 |
| P1 | 菜单行/状态 | `Save ISO15693 dump` | 保存 ISO15693 转储 | rfid | pn532ble.cpp:172 |
| P1 | 菜单行/状态 | `Save MFC dump` | 保存 MFC 转储 | rfid | pn532ble.cpp:148 |
| P1 | 菜单行/状态 | `Save MFU dump` | 保存 MFU 转储 | rfid | pn532ble.cpp:160 |
| P1 | 菜单行/状态 | `Save Signal` | 保存信号 | rf | rf_scan.cpp:669 |
| P1 | 菜单行/状态 | `Save to file` | 保存到文件 | others | ibutton.cpp:314 |
| P1 | 菜单行/状态 | `Scan EM4100` | 扫描 EM4100 | rfid | pn532ble.cpp:101 |
| P1 | 菜单行/状态 | `Scan ISO15693` | 扫描 ISO15693 | rfid | pn532ble.cpp:100 |
| P1 | 菜单行/状态 | `Scan Options` | 扫描选项 | rf | rf_scan.cpp:673 |
| P1 | 菜单行/状态 | `Scan Tag` | 扫描标签 | rfid | pn532ble.cpp:80 |
| P1 | 菜单行/状态 | `SecurityBypass` | 安全绕过（SecurityBypass） | ble | BLE_Suite.cpp:1046 |
| P1 | 菜单行/状态 | `SELECT AUDIO DEVICE` | 选择音频设备 | ble | BLE_Suite.cpp:4878 |
| P1 | 菜单行/状态 | `SELECT DOS TARGET` | 选择 DoS 攻击目标 | ble | BLE_Suite.cpp:4881 |
| P1 | 菜单行/状态 | `SELECT FASTPAIR DEVICE` | 选择 FastPair 设备 | ble | BLE_Suite.cpp:4876 |
| P1 | 菜单行/状态 | `SELECT HFP DEVICE` | 选择 HFP 设备 | ble | BLE_Suite.cpp:4877 |
| P1 | 菜单行/状态 | `SELECT HID DEVICE` | 选择 HID 设备 | ble | BLE_Suite.cpp:4879 |
| P1 | 菜单行/状态 | `SELECT PAYLOAD TARGET` | 选择载荷目标 | ble | BLE_Suite.cpp:4882 |
| P1 | 菜单行/状态 | `SELECT TARGET` | 选择目标 | ble | BLE_Suite.cpp:4874 |
| P1 | 菜单行/状态 | `SELECT TARGET FOR MEMORY TESTS` | 选择内存测试目标 | ble | BLE_Suite.cpp:4880 |
| P1 | 菜单行/状态 | `SELECT TARGET TO PROFILE` | 选择要分析的目标 | ble | BLE_Suite.cpp:4875 |
| P1 | 菜单行/状态 | `SELECT TEST TARGET` | 选择测试目标 | ble | BLE_Suite.cpp:4883 |
| P1 | 菜单行/状态 | `SELECT UNIVERSAL TARGET` | 选择通用目标 | ble | BLE_Suite.cpp:4884 |
| P1 | 菜单行/状态 | `ServiceHijack` | 服务劫持（ServiceHijack） | ble | BLE_Suite.cpp:1064 |
| P1 | 菜单行/状态 | `Services found: ` | 发现服务:  | ble | BLE_Suite.cpp:5343 |
| P1 | 菜单行/状态 | `Set MAC` | 设置 MAC | core | wifi_mac.cpp:83 |
| P1 | 菜单行/状态 | `Setup pin` | 设置引脚 | others | ibutton.cpp:323 |
| P1 | 菜单行/状态 | `Signal Info` | 信号信息 | rf | rf_scan.cpp:664 |
| P1 | 菜单行/状态 | `Sniff Deauth` | 嗅探解除认证 | wifi | sniffer.cpp:1329 |
| P1 | 菜单行/状态 | `START_DISCOVERY` | 开始发现 (START_DISCOVERY) | rfid | ST25R3916.cpp:31 |
| P1 | 菜单行/状态 | `StateConfusion` | 状态混淆（StateConfusion） | ble | BLE_Suite.cpp:1051 |
| P1 | 菜单行/状态 | `Status: HFP CONNECTION ESTABLISHED` | 状态: HFP 连接已建立 | ble | HFP_Exploit.cpp:92 |
| P1 | 菜单行/状态 | `Sweep Jam` | 扫频干扰 | wifi | sdr.cpp:1233 |
| P1 | 菜单行/状态 | `Target: ` | 目标:  | ble | HFP_Exploit.cpp:91 |
| P1 | 菜单行/状态 | `TCP:ON` | TCP:开 | rfid | PN532KillerTools.cpp:489 |
| P1 | 菜单行/状态 | `Terminal` | 终端 | wifi | clients.cpp:100 |
| P1 | 菜单行/状态 | `Test completed` | 测试完成 | ble | BLE_Suite.cpp:5314 |
| P1 | 菜单行/状态 | `Threshold` | 阈值 | rf | rf_scan.cpp:696 |
| P1 | 菜单行/状态 | `Toggle VIP` | 切换 VIP | wifi | netcut.cpp:789 |
| P1 | 菜单行/状态 | `Tone Jam` | 音调干扰 | wifi | sdr.cpp:1229 |
| P1 | 菜单行/状态 | `Total: ` | 总计:  | ble | BLE_Suite.cpp:4627 |
| P1 | 菜单行/状态 | `Troll All` | 全部恶作剧 | wifi | netcut.cpp:862 |
| P1 | 菜单行/状态 | `Troll Mode` | 恶作剧模式 | wifi | netcut.cpp:773 |
| P1 | 菜单行/状态 | `Troll Timing` | 恶作剧计时 | wifi | netcut.cpp:869 |
| P1 | 菜单行/状态 | `Try HFP-based attacks first!` | 优先尝试基于 HFP 的攻击! | ble | BLE_Suite.cpp:5319 |
| P1 | 菜单行/状态 | `TX Power` | 发射功率 | wifi | sdr.cpp:1262 |
| P1 | 菜单行/状态 | `UDP:ON` | UDP:开 | rfid | PN532KillerTools.cpp:480 |
| P1 | 菜单行/状态 | `Unknown` | 未知 | ble/rf/wifi | ble_sniffer.cpp:47 |
| P1 | 菜单行/状态 | `UNKNOWN` | 未知 (UNKNOWN) | gps/rfid/src/wifi | ST25R3916.cpp:41 |
| P1 | 菜单行/状态 | `unknown` | 未知 | wifi | clients.cpp:106 |
| P1 | 菜单行/状态 | `Unlock` | 解锁 | rf | rf_protopirate.cpp:112 |
| P1 | 菜单行/状态 | `USB HID Type` | USB HID 键入 | src | sd_functions.cpp:806 |
| P1 | 菜单行/状态 | `VULNERABILITY SCAN REPORT` | 漏洞扫描报告 | ble | BLE_Suite.cpp:2587 |
| P1 | 菜单行/状态 | `WAKEUP_MODE` | 唤醒模式 (WAKEUP_MODE) | rfid | ST25R3916.cpp:32 |
| P1 | 菜单行/状态 | `WiFi channel` | WiFi 信道 | wifi | sdr.cpp:1178 |
| P1 | 菜单行/状态 | `WindowsBypass` | Windows 绕过（WindowsBypass） | ble | BLE_Suite.cpp:1049 |
| P1 | 菜单行/状态 | `WRITABLE CHARACTERISTICS:` | 可写特征: | ble | BLE_Suite.cpp:5397 |
| P1 | 菜单行/状态 | `Writable chars: ` | 可写特征:  | ble | BLE_Suite.cpp:5353 |
| P1 | 菜单行/状态 | `Write Access Available: ` | 可写访问可用:  | ble | BLE_Suite.cpp:2615 |
| P1 | 菜单行/状态 | `Write Dump` | 写入转储 | rfid | pn532ble.cpp:84 |
| P1 | 菜单行/状态 | `Write ISO15693` | 写入 ISO15693 | rfid | pn532ble.cpp:137 |
| P1 | 菜单行/状态 | `Write MFC` | 写入 MFC | rfid | pn532ble.cpp:129 |
| P1 | 菜单行/状态 | `Write MFU` | 写入 MFU | rfid | pn532ble.cpp:133 |
| P1 | 菜单行/状态 | `Write to key` | 写入按键 | others | ibutton.cpp:313 |
| P2 | 帮助提示 | `  ESC cancel` |   ESC 取消 | ble | BLE_Suite.cpp:5841 |
| P2 | 帮助提示 | `  PREV ` |   上一项  | ble | BLE_Suite.cpp:5840 |
| P2 | 帮助提示 | `any key to continue` | 按任意键继续 | ble | BLE_Suite.cpp:5836 |
| P2 | 帮助提示 | `AP mode` | AP 模式 | core | webInterface.cpp:104 |
| P2 | 帮助提示 | `Helping Pwnagotchis be sane since 2024` | 自 2024 年起帮助 Pwnagotchi 保持理智 | pwnagotchi | mood.cpp:62 |
| P2 | 帮助提示 | `my Network` | 我的网络 | core | webInterface.cpp:103 |
| P2 | 帮助提示 | `SEL ` | 选择  | ble | BLE_Suite.cpp:5837 |
| P2 | 帮助提示 | `WebUi screen` | WebUi 屏幕 | core | webInterface.cpp:96 |
| P2 | 帮助提示 | `~Type 'help' for available commands` | ~输入 'help' 查看可用命令 | reverseShell | reverseShell.cpp:186 |
| P3 | 帮助提示 | `decoders/manchester_helpers.h` | 技术代号，保留英文 | rf | rf_stream_internal.h:4 |
| P3 | 帮助提示 | `EthernetHelper.h` | 技术代号，保留英文 | ethernet | EthernetHelper.cpp:9 |
| P3 | 帮助提示 | `help,?,halp` | 技术代号，保留英文 | core | util_commands.cpp:427 |
| P3 | 帮助提示 | `helpers.h` | 技术代号，保留英文 | core | crypto_commands.cpp:4 |
| P3 | 帮助提示 | `helpers_js.h` | 技术代号，保留英文 | bjs_interpreter | helpers_js.cpp:2 |
| P3 | 帮助提示 | `manchester_helpers.h` | 技术代号，保留英文 | rf | rf_decoder_power_smart.cpp:6 |
| P3 | 帮助提示 | `MF Ultralight EV1 (UL11)` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1573 |
| P3 | 帮助提示 | `MF Ultralight EV1 (UL21)` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1574 |
| P3 | 帮助提示 | `modules/ethernet/EthernetHelper.h` | 技术代号，保留英文 | core | EthernetMenu.cpp:8 |
| P3 | 帮助提示 | `NTAG213` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1565 |
| P3 | 帮助提示 | `NTAG215` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1566 |
| P3 | 帮助提示 | `NTAG216` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1567 |
| P3 | 帮助提示 | `rf_decoder_tpms_helpers.h` | 技术代号，保留英文 | rf | rf_decoder_citroen_tpms.cpp:3 |
| P3 | 菜单行/状态 | ` MHz` | 技术代号，保留英文 | rf/wire | spi_bus.cpp:135 |
| P3 | 菜单行/状态 | `+10 dBm` | 技术代号，保留英文 | wifi | sdr.cpp:1141 |
| P3 | 菜单行/状态 | `+13 dBm` | 技术代号，保留英文 | wifi | sdr.cpp:1140 |
| P3 | 菜单行/状态 | `+17 dBm` | 技术代号，保留英文 | wifi | sdr.cpp:1139 |
| P3 | 菜单行/状态 | `+19.5 dBm` | 技术代号，保留英文 | wifi | sdr.cpp:1138 |
| P3 | 菜单行/状态 | `+4 dBm` | 技术代号，保留英文 | wifi | sdr.cpp:1142 |
| P3 | 菜单行/状态 | `/BruceRFID/` | 技术代号，保留英文 | rfid | tag_o_matic.cpp:837 |
| P3 | 菜单行/状态 | `16 MS/s` | 技术代号，保留英文 | wifi | sdr.cpp:250 |
| P3 | 菜单行/状态 | `40 MS/s` | 技术代号，保留英文 | wifi | sdr.cpp:251 |
| P3 | 菜单行/状态 | `80 MS/s` | 技术代号，保留英文 | wifi | sdr.cpp:252 |
| P3 | 菜单行/状态 | `AA:BB:CC:DD:EE:FF` | 技术代号，保留英文 | ble | BLE_Suite.cpp:2247 |
| P3 | 菜单行/状态 | `AES_CMAC128` | 技术代号，保留英文 | wifi | ap_info.cpp:36 |
| P3 | 菜单行/状态 | `AES_GMAC128` | 技术代号，保留英文 | wifi | ap_info.cpp:40 |
| P3 | 菜单行/状态 | `AES_GMAC256` | 技术代号，保留英文 | wifi | ap_info.cpp:41 |
| P3 | 菜单行/状态 | `AVRCP: ` | 技术代号，保留英文 | ble | BLE_Suite.cpp:5345 |
| P3 | 菜单行/状态 | `CCMP` | 技术代号，保留英文 | wifi | ap_info.cpp:34 |
| P3 | 菜单行/状态 | `CRC32` | 技术代号，保留英文 | src | sd_functions.cpp:855 |
| P3 | 菜单行/状态 | `CVE-2025-36911: ` | 技术代号，保留英文 | ble | BLE_Suite.cpp:4583 |
| P3 | 菜单行/状态 | `EXT ` | 技术代号，保留英文 | src | bus_HAL.cpp:461 |
| P3 | 菜单行/状态 | `FastPair: ` | 技术代号，保留英文 | ble | BLE_Suite.cpp:5307 |
| P3 | 菜单行/状态 | `GCMP` | 技术代号，保留英文 | wifi | ap_info.cpp:38 |
| P3 | 菜单行/状态 | `GCMP256` | 技术代号，保留英文 | wifi | ap_info.cpp:39 |
| P3 | 菜单行/状态 | `GUI r DELAY 500 STRING calc DELAY 300 ENTER` | 技术代号，保留英文 | ble | BLE_Suite.cpp:3258 |
| P3 | 菜单行/状态 | `GUI r DELAY 500 STRING cmd DELAY 300 ENTER` | 技术代号，保留英文 | ble | BLE_Suite.cpp:3260 |
| P3 | 菜单行/状态 | `HFP (CVE-2025-36911): ` | 技术代号，保留英文 | ble | BLE_Suite.cpp:5300 |
| P3 | 菜单行/状态 | `HID: ` | 技术代号，保留英文 | ble | BLE_Suite.cpp:5346 |
| P3 | 菜单行/状态 | `HT20` | 技术代号，保留英文 | wifi | ap_info.cpp:67 |
| P3 | 菜单行/状态 | `HT40+` | 技术代号，保留英文 | wifi | ap_info.cpp:68 |
| P3 | 菜单行/状态 | `HT40-` | 技术代号，保留英文 | wifi | ap_info.cpp:69 |
| P3 | 菜单行/状态 | `ISO 14443-4` | 技术代号，保留英文 | rfid | ST25R3916.cpp:357 |
| P3 | 菜单行/状态 | `ISO 14443A` | 技术代号，保留英文 | rfid | ST25R3916.cpp:358 |
| P3 | 菜单行/状态 | `LG` | 技术代号，保留英文 | NRF24 | nrf_mousejack.cpp:569 |
| P3 | 菜单行/状态 | `MD5` | 技术代号，保留英文 | src | sd_functions.cpp:859 |
| P3 | 菜单行/状态 | `MF Ultralight EV1` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1575 |
| P3 | 菜单行/状态 | `MF Ultralight EV1 (UL11)` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1573 |
| P3 | 菜单行/状态 | `MF Ultralight EV1 (UL21)` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1574 |
| P3 | 菜单行/状态 | `MIFARE Classic 1K` | 技术代号，保留英文 | rfid | ST25R3916.cpp:353 |
| P3 | 菜单行/状态 | `MIFARE Classic 4K` | 技术代号，保留英文 | rfid | ST25R3916.cpp:354 |
| P3 | 菜单行/状态 | `MIFARE Mini` | 技术代号，保留英文 | rfid | ST25R3916.cpp:355 |
| P3 | 菜单行/状态 | `MIFARE Ultralight` | 技术代号，保留英文 | rfid | ST25R3916.cpp:356 |
| P3 | 菜单行/状态 | `MS` | 技术代号，保留英文 | NRF24 | nrf_mousejack.cpp:567 |
| P3 | 菜单行/状态 | `MS*` | 技术代号，保留英文 | NRF24 | nrf_mousejack.cpp:568 |
| P3 | 菜单行/状态 | `NTAG213` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1565 |
| P3 | 菜单行/状态 | `NTAG215` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1566 |
| P3 | 菜单行/状态 | `NTAG216` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1567 |
| P3 | 菜单行/状态 | `NTAG21x` | 技术代号，保留英文 | rfid | ST25R3916.cpp:1568 |
| P3 | 菜单行/状态 | `PIX` | 技术代号，保留英文 | others | qrcode_menu.cpp:75 |
| P3 | 菜单行/状态 | `RC6` | 技术代号，保留英文 | ir | ir_read.cpp:66 |
| P3 | 菜单行/状态 | `s ` | 技术代号，保留英文 | wifi | wifite.cpp:39 |
| P3 | 菜单行/状态 | `Samsung32` | 技术代号，保留英文 | ir | ir_read.cpp:67 |
| P3 | 菜单行/状态 | `SIRC` | 技术代号，保留英文 | ir | ir_read.cpp:71 |
| P3 | 菜单行/状态 | `SIRC15` | 技术代号，保留英文 | ir | ir_read.cpp:70 |
| P3 | 菜单行/状态 | `SIRC20` | 技术代号，保留英文 | ir | ir_read.cpp:69 |
| P3 | 菜单行/状态 | `SMS4` | 技术代号，保留英文 | wifi | ap_info.cpp:37 |
| P3 | 菜单行/状态 | `SYS ` | 技术代号，保留英文 | src | bus_HAL.cpp:458 |
| P3 | 菜单行/状态 | `Telnet` | 技术代号，保留英文 | wifi | clients.cpp:99 |
| P3 | 菜单行/状态 | `TKIP` | 技术代号，保留英文 | wifi | ap_info.cpp:33 |
| P3 | 菜单行/状态 | `TKIP_CCMP` | 技术代号，保留英文 | wifi | ap_info.cpp:35 |
| P3 | 菜单行/状态 | `WAPI_PSK` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:22 |
| P3 | 菜单行/状态 | `WEP` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:15 |
| P3 | 菜单行/状态 | `WEP104` | 技术代号，保留英文 | wifi | ap_info.cpp:32 |
| P3 | 菜单行/状态 | `WEP40` | 技术代号，保留英文 | wifi | ap_info.cpp:31 |
| P3 | 菜单行/状态 | `Windows` | 技术代号，保留英文 | ble | ble_spam.cpp:1103 |
| P3 | 菜单行/状态 | `WPA2_ENTERPRISE` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:19 |
| P3 | 菜单行/状态 | `WPA2_PSK` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:17 |
| P3 | 菜单行/状态 | `WPA2_WPA3_PSK` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:21 |
| P3 | 菜单行/状态 | `WPA3_ENT_192` | 技术代号，保留英文 | wifi | ap_info.cpp:23 |
| P3 | 菜单行/状态 | `WPA3_PSK` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:20 |
| P3 | 菜单行/状态 | `WPA_PSK` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:16 |
| P3 | 菜单行/状态 | `WPA_WPA2_PSK` | 技术代号，保留英文 | gps/wifi | ap_info.cpp:18 |
## 四、编译与校验证据

- **编译**：PlatformIO `pio run -e m5stack-cardputer`，`SUCCESS`，10 分 30 秒，1419 个编译单元，无 error。编译前从 ghfast 镜像补齐了 7 个 git 子模块（depth-1 clone 未拉取导致首次编译失败）。
- **整包**：编译后由 `merge-bin` 自动合并（0x0 bootloader + 0x8000 partitions + 0x10000 app），5,014,576 字节，可直接写 0x0。
- **magic 校验**：`d[0]==0xE9`（bootloader OK）、`d[0x10000]==0xE9`（app OK）。
- **分区表**：factory @0x10000 大小 4992KB，spiffs 3072KB，nvs 24KB，coredump 64KB。
- **中文串落盘校验**：263 条新增译文的 UTF-8 字节逐一在固件二进制中搜索，**命中 263/263，未命中 0**；标题类 `捕获模式 Capture Mode`、`发射功率`、`I2C 设备 I2C Devices`、`ARP 断网 NetCut ARP` 均确认在包内。这是「编译进去了」的字节级证据，不是推测。
- **字库**：新增译文用到 543 个汉字，原 7445 码点字库全覆盖，无豆腐块风险。
- **翻译补丁**：`Bruce汉化翻译补丁-新增263条.json`（可上报上游）、`lang/zh_CN.json`（676 条）。
- **源码溯源**：工作基线是 `sunshinexk/Bruce-Cardputer-zh` main 分支的 zip 快照（ghfast 镜像下载，1733 文件，版本 1.17-zh），非 git clone，**无 commit hash 可取**；以来源 URL + 版本串 + 整包 SHA-256 作为可追溯标识。上游收录时以实际合并的 commit 为准。

## 五、风险与边界

- **未做真机验证**：无串口/刷机链路，屏幕上实际渲染效果、排版是否溢出未验证。
- 保留英文的 83 条是技术代号（WPA2_PSK、NTAG213、CCMP、ERR 类错误码中的代号等），刻意不译；若用户要求「一个英文都不留」，需二次确认是否把代号也译成中文（有误导风险）。
- 编译产物适用于 Cardputer/ADV 的 `m5stack-cardputer` 环境；刷机前仍需按台账核对板卡标识。
- 上游同步：本补丁可直接作为 PR 提交 `sunshinexk/Bruce-Cardputer-zh` 的 `lang/zh_CN.json`。

## 六、技术代号中文化增强（2026-11-26，用户要求"芯片型号/单位也尽量配中文"）

在上版基础上，把 83 条技术代号（审计表 P3，对应 78 个唯一 key）逐条复核，能配中文且不损害识别的都配上，做成"中文在前、代号在后"的对照形式。重编新包 `Bruce-汉化增强-v1.17-zh-full.bin` 并刷入真机。

- **配中文 66 条**（唯一 key；审计表 83 行里 5 个 key 重复出现，去重后 78＝66 配＋12 保留），分四类：
  - 单位（10）：MHz→兆赫 MHz、dBm→分贝毫瓦 dBm、MS/s→兆样本每秒 MS/s、日志 `s `→` 秒 ` 等。
  - 协议/模式名（22）：AP 类总线 `SYS `/`EXT `→系统/扩展总线、HT20/40±→高吞吐20/40MHz、RC6/SIRC/Samsung32→红外协议 X、AES/WPA/WEP/TKIP/CCMP→加密协议 X、ISO14443→近场通信标准、Telnet→远程终端、AVRCP→蓝牙音频遥控协议、HFP→免提协议、HID→人机接口、FastPair→快速配对、MS/MS*/LG/Windows/PIX 等也配了中文类别说明。
  - 芯片型号/专有名词（34）：`NTAG213`→NFC卡 NTAG213、`MIFARE Classic 1K`→NFC卡 MIFARE Classic 1K、`AES_CMAC128`→加密认证算法 AES_CMAC128、`CVE-2025-36911`→漏洞编号 CVE-2025-36911 等——型号/算法名本身是产品标识，硬翻成生造中文反而认不出，故保留代号、在同一条里加中文类别。
- **保留原样 12 条**（唯一 key），理由逐条见脚本决策表 `zh_enhance_decisions.json` 的 `keep` 字段：7 个是 C/C++ 头文件名/路径（`helpers.h`、`EthernetHelper.h`、`decoders/manchester_helpers.h` 等，改了认不出源码位置）；`help,?,halp` 是 CLI 命令别名表（翻译会破坏命令识别）；2 条 `GUI r DELAY 500 ...` 是 HID 注入脚本样例/Ducky Script（改字即无法执行）；`AA:BB:CC:DD:EE:FF` 是 MAC 地址占位示例；`/BruceRFID/` 是文件系统路径——这些都属"改了损害识别/功能"，按原则保留。
- **字库**：新增译文用到 92 个非 ASCII 字符，原 7445 码点字库全覆盖，缺失 0，无需重生成字库。
- **字典**：`lang/zh_CN.json` 676→742 条（净增 66），`tools/gen_zh_lang.py` 重生成 `zh_strings.cpp`（ZH_STRINGS_COUNT=742）。
- **字节级校验**：66 条新增译文逐条在新包搜 UTF-8 字节，**命中 66/66，旧包对照 0/66**（证明都是本次新增）；SIRC/SIRC15/SIRC20 等因互为子串出现多次命中，属正常。
- **源码 hygiene**：本次构建前发现源码 `main.cpp` 残留 `[VERIFY-WEBUI]` 强制 WebUI 自启两行测试私改，已回退（备份 `/opt/data/cache/scratch/main.cpp.before_zh_enhance`）；新包全包 grep 未检出 `VERIFY-WEBUI` 字面串。只改语言字典 + 回退该测试私改，未动任何功能逻辑。
- **新包**：`Bruce-汉化增强-v1.17-zh-full.bin`，5,016,304 字节，MD5 `4658fdea0d79e3a1e86b49851d246620`，SHA256 `c8f549c887dbdc307628b275f18ebb5a61de23689a6fb8a8fa6fad860f4ef28d`（本地/Mac 两端 md5 一致）；编译 `pio run -e m5stack-cardputer` SUCCESS（195.8 秒）。

## 七、BLE Spam CONFIG 页与 RF 射频页漏译补全（2026-11-26，用户实机截图核对）

用户 11-26 发两张昨天拍的实机截图，这两页仍有一批英文。机制前提：`bruceLookup` 是 `strcmp` 整串精确匹配，只去尾部空格/换行、不切词；截图肉眼词与源码绘制串不完全一致（如截图写 `Waiting for pulse`，源码实为 `Waiting for a pulse`）。故按源码真实绘制串设主 key，截图词另配兼容 key 双保险。

- **源码定位**：`ble_spam.cpp` 动态标签函数（`bleSpamMacRandLabel` 等）逐分支 return 值 + CONFIG 页渲染段、`rf_listen.cpp` 的 `Waiting for a pulse`、`rf_scan.cpp` 状态行。绘制层静态串共抽 132 条，逐条比对字典后定 38 条决策（35 全新 key + 3 覆盖旧值），另 9 条判为保留类不动。
- **用户点名 8 条全部补上**：`Waiting for pulse`→等待脉冲 Waiting for pulse、`Radio Frequency`→射频 Radio Frequency（旧译成 `RF`，等于没配）、`GAP`→间隔 GAP、`CONFIG`→配置 CONFIG、`MAC Rand`→MAC随机 MAC Rand、`C Start`→开始 C Start、`Click Select`→点击选择 Click Select、`ESC=Back`→返回 ESC=Back。源码精确命中的是 `Waiting for a pulse`、` > Config`、`[ Start ]`、`Click=Select  ESC=Back` 等，兼容 key 已一并配入。
- **覆盖旧值 3 条**：`Radio Frequency` (RF)→射频 Radio Frequency、`iBeacon`→苹果信标 iBeacon、`ProtoPirate`→协议盗版 ProtoPirate。旧值等于没配中文或英文残留，本次改正。
- **保留未动（用户明确不用动）**：TX Power→发射功率 TX Power、MAX→最高、Every Packet→每个数据包、Random MAC→随机MAC —— 上轮已配，本次抽样确认未回退。
- **动态拼接串如实保留**：`rf_scan.cpp` 的 `Scanning: `+变量名、`Freq: `+数值等是前缀+变量运行时拼接，整串查表无法命中，补前缀无效，不补字典。
- **字库覆盖**：新增译文非 ASCII 字符全部落在原 7445 码点内，无豆腐块，无需重生成字库。
- **字典**：`lang/zh_CN.json` 742→777 条（净增 35，覆盖 3），`tools/gen_zh_lang.py` 重生成 `zh_strings.cpp`（ZH_STRINGS_COUNT=777）。只改语言字典，未动功能逻辑。
- **字节级校验**：38 条译文逐条在新包搜 UTF-8 字节，命中 38/38，旧包对照 0/38。
- **新包**：`Bruce-汉化增强-v1.17-zh-full2.bin`，5,017,392 字节，MD5 `447f6a0de6bb6c5cb89f5b79f35d2e62`，SHA256 `65739d1898ffdeeffa713902716f4c6ff5c5d2bc525e69344aec948336518a1d`；`pio run -e m5stack-cardputer` SUCCESS（213.74 秒）。刷机与回读证据见 `/opt/data/cron/output/f49ae573feda/真机报告.md`。
- **真机**：已刷入 ADV（MAC b8:1f:3f:70:c4:68），Hash of data verified、rc=0、`--after hard_reset` 正常启动；回读前 64 字节与本地包逐字节一致。详见真机报告与刷机台账。