---
permalink: vault/03-research/设备/bruce-全固件逐条汉化对照表
title: Bruce全固件逐条汉化对照表
type: note
---

# Bruce 全固件逐条汉化对照表

> 生成方式：扫描 src/ 全部 .cpp/.h 的显示层字符串（菜单项、状态行、按钮、提示、标题、错误、帮助、动态标签返回值），逐条对照 lang/zh_CN.json 判定。
> 判定为「已译」的写入字典，value 采用「中文 原文」对照格式；「保留」的不写入字典（运行时显示英文原样）。

- 审计总数：705 条
- 已译：444 条
- 保留：261 条

|编号|原文|译文（中文在前英文在后）|来源|判定|
|---|---|---|---|---|
|0000|`Press SEL to stop`|按 SEL 停止 Press SEL to stop|src/modules/others/mic.cpp:810|已译|
|0001|`Total SSIDs: `|SSID 总数 Total SSIDs: |src/modules/wifi/karma_attack.cpp:2999|已译|
|0002|`Confirm now`|立即确认 Confirm now|src/modules/others/u2f.cpp:610|已译|
|0003|`Progress: `|进度 Progress: |src/modules/wifi/karma_attack.cpp:3005|已译|
|0004|`ESC: Back`|ESC：返回 ESC: Back|src/modules/ble/BLE_Suite.cpp:5589|已译|
|0005|`Sel: Back`|选择键：返回 Sel: Back|src/modules/wifi/karma_attack.cpp:3007|已译|
|0006|`undefined`|（保留原样）|src/modules/bjs_interpreter/helpers_js.cpp:390|保留：脚本引擎内部值/错误信息，非界面文案|
|0007|`Delay: `|延迟 Delay: |src/modules/others/clicker.cpp:295|已译|
|0008|`null`|（保留原样）|src/modules/bjs_interpreter/helpers_js.cpp:394|保留：脚本引擎内部值/错误信息，非界面文案|
|0009|`ms`|毫秒 ms|src/modules/others/clicker.cpp:171|已译|
|0010|`s`|秒 s|src/modules/others/mic.cpp:596|已译|
|0011|`x`|（保留原样）|src/modules/others/mic.cpp:605|保留：单字符代号/单位，无独立中文语义|
|0012|`NAV: ^v \| EDIT: Sel \| REC: Start`|导航：上下｜编辑：选择｜录音：开始 NAV: ^v \| EDIT: Sel \| REC: Start|src/modules/others/mic.cpp:643|已译|
|0013|`NAV: ^v \| EDIT: Sel \| START: Sel`|导航：上下｜编辑：选择｜启动：选择 NAV: ^v \| EDIT: Sel \| START: Sel|src/modules/others/clicker.cpp:264|已译|
|0014|`Press center when prompted`|提示时按中心键 Press center when prompted|src/modules/others/u2f.cpp:1735|已译|
|0015|`Looking for frequency...`|正在搜索频率 Looking for frequency...|src/modules/rf/record.cpp:44|已译|
|0016|`OK: Restart \| ESC: Exit`|OK：重启｜ESC：退出 OK: Restart \| ESC: Exit|src/modules/others/clicker.cpp:838|已译|
|0017|`Script output disabled`|脚本输出已禁用 Script output disabled|src/modules/badusb_ble/ducky_typer.cpp:893|已译|
|0018|`Frames:               `|帧数 Frames:               |src/modules/wifi/wifi_atks.cpp:382|已译|
|0019|`Waiting for signal...`|等待信号 Waiting for signal...|src/modules/rf/record.cpp:51|已译|
|0020|`Press center button`|按中心键 Press center button|src/modules/others/u2f.cpp:613|已译|
|0021|`Not yet implemented`|尚未实现 Not yet implemented|src/modules/others/clicker.cpp:899|已译|
|0022|`Recording finished.`|录制完成 Recording finished.|src/modules/rf/record.cpp:55|已译|
|0023|`AUDIO CONTROL TEST`|音频控制测试 AUDIO CONTROL TEST|src/modules/ble/BLE_Suite.cpp:5554|已译|
|0024|`Cached: streaming`|已缓存：串流 Cached: streaming|src/modules/wifi/karma_attack.cpp:3002|已译|
|0025|`LoRa not init!`|LoRa 未初始化 LoRa not init!|src/modules/lora/LoRaRF.cpp:269|已译|
|0026|`KARMA PAUSED`|KARMA 已暂停 KARMA PAUSED|src/modules/wifi/karma_attack.cpp:2443|已译|
|0027|`Broadcasts: `|广播数 Broadcasts: |src/modules/wifi/karma_attack.cpp:3198|已译|
|0028|`Port: 18889`|端口：18889 Port: 18889|src/modules/rfid/PN532KillerTools.cpp:889|已译|
|0029|`TX errors: `|发送错误 TX errors: |src/modules/others/u2f.cpp:1750|已译|
|0030|`unavailable`|不可用 unavailable|src/modules/rf/rf_protopirate.cpp:297|已译|
|0031|`Recording: `|正在录制 Recording: |src/modules/rf/record.cpp:61|已译|
|0032|`Responses: `|响应数 Responses: |src/modules/wifi/karma_attack.cpp:3201|已译|
|0033|`Duration: `|时长 Duration: |src/modules/others/mic.cpp:922|已译|
|0034|`Waiting...`|等待中 Waiting...|src/modules/others/u2f.cpp:1744|已译|
|0035|`ms \| Btn: `|毫秒｜按钮 ms \| Btn: |src/modules/others/clicker.cpp:297|已译|
|0036|`Emitting: `|发射中 Emitting: |src/modules/rf/emit.cpp:23|已译|
|0037|`[ESC] Exit`|[ESC] 退出 [ESC] Exit|src/modules/ir/ir_jammer.cpp:471|已译|
|0038|` Tuning: `|调谐  Tuning: |src/modules/fm/fm.cpp:265|已译|
|0039|`Run Time:`|运行时间 Run Time:|src/modules/badusb_ble/ducky_typer.cpp:879|已译|
|0040|`Stealth:`|隐蔽 Stealth:|src/modules/others/mic.cpp:610|已译|
|0041|`Clicks: `|点击数 Clicks: |src/modules/others/clicker.cpp:396|已译|
|0042|`Button: `|按钮 Button: |src/modules/others/clicker.cpp:405|已译|
|0043|`BLE Mode`|BLE 模式 BLE Mode|src/modules/others/clicker.cpp:895|已译|
|0044|`Script: `|脚本 Script: |src/modules/badusb_ble/ducky_typer.cpp:1363|已译|
|0045|`Status: `|状态 Status: |src/modules/wifi/karma_attack.cpp:3205|已译|
|0046|`Domain: `|域名 Domain: |src/modules/wifi/responder.cpp:214|已译|
|0047|`Client: `|客户端 Client: |src/modules/wifi/responder.cpp:221|已译|
|0048|`Button:`|按钮 Button:|src/modules/others/clicker.cpp:178|已译|
|0049|`Clicks:`|点击数 Clicks:|src/modules/others/clicker.cpp:193|已译|
|0050|` clicks`|次点击  clicks|src/modules/others/clicker.cpp:305|已译|
|0051|`Jams : `|干扰数 Jams : |src/modules/ir/ir_jammer.cpp:237|已译|
|0052|`Slot: `|槽位 Slot: |src/modules/rfid/PN532KillerTools.cpp:689|已译|
|0053|`File: `|文件 File: |src/modules/others/mic.cpp:904|已译|
|0054|`Size: `|大小 Size: |src/modules/others/mic.cpp:912|已译|
|0055|`Delay:`|延迟 Delay:|src/modules/others/clicker.cpp:159|已译|
|0056|`NTLM: `|NTLM： NTLM: |src/modules/wifi/responder.cpp:200|已译|
|0057|`User: `|用户 User: |src/modules/wifi/responder.cpp:207|已译|
|0058|`BRUCE `|（保留原样）|src/core/display.cpp:1322|保留：技术代号或判断不准，保留原样避免生硬中文|
|0059|`Time:`|时间 Time:|src/modules/others/mic.cpp:580|已译|
|0060|`Gain:`|增益 Gain:|src/modules/others/mic.cpp:602|已译|
|0061|` TX: `|发送  TX: |src/modules/others/u2f.cpp:1748|已译|
|0062|`IP:  `|IP 地址 IP:  |src/core/wifi/webInterface.cpp:299|已译|
|0063|`Usr: `|用户 Usr: |src/core/wifi/webInterface.cpp:303|已译|
|0064|`Pwd: `|密码 Pwd: |src/core/wifi/webInterface.cpp:307|已译|
|0065|`TCP:`|TCP： TCP:|src/modules/rfid/PN532KillerTools.cpp:887|已译|
|0066|`RX: `|接收 RX: |src/modules/others/u2f.cpp:1747|已译|
|0067|`none`|无 none|src/core/i2c_finder.cpp:36|已译|
|0068|` KB`|（保留原样）|src/modules/others/mic.cpp:916|保留：单字符代号/单位，无独立中文语义|
|0069|`ON`|开 ON|src/modules/others/mic.cpp:612|已译|
|0070|`Capture buffer filled; waveform may be incomplete.`|捕获缓冲已满，波形可能不完整 Capture buffer filled; waveform may be incomplete.|src/modules/rf/rf_protopirate.cpp:474|已译|
|0071|`UTC-6 (Mexico City, Chicago, Tegucigalpa)`|UTC-6（墨西哥城、芝加哥、特古西加尔巴） UTC-6 (Mexico City, Chicago, Tegucigalpa)|src/core/settings.cpp:907|已译|
|0072|`UTC-8 (Los Angeles, Vancouver, Tijuana)`|UTC-8（洛杉矶、温哥华、蒂华纳） UTC-8 (Los Angeles, Vancouver, Tijuana)|src/core/settings.cpp:905|已译|
|0073|`UTC-3 (Brasilia, Sao Paulo, Montevideo)`|UTC-3（巴西利亚、圣保罗、蒙得维的亚） UTC-3 (Brasilia, Sao Paulo, Montevideo)|src/core/settings.cpp:910|已译|
|0074|`UTC+10 (Sydney, Melbourne, Vladivostok)`|UTC+10（悉尼、墨尔本、符拉迪沃斯托克） UTC+10 (Sydney, Melbourne, Vladivostok)|src/core/settings.cpp:931|已译|
|0075|`element is expected to be {key: value}`|（保留原样）|src/modules/bjs_interpreter/dialog_js.cpp:156|保留：代码/HTML/URI 片段，非界面文案|
|0076|`UTC-12 (Baker Island, Howland Island)`|UTC-12（贝克岛、豪兰岛） UTC-12 (Baker Island, Howland Island)|src/core/settings.cpp:900|已译|
|0077|`a92ee202-5501-4e6b-90fb-79a8c1f2e5a8`|（保留原样）|src/modules/ble/BLE_Suite.cpp:1125|保留：BLE UUID/协议标识，无中文语义|
|0078|`b4b40101-b4b4-4a8f-9deb-bc87b8e0a8f5`|（保留原样）|src/modules/ble/BLE_Suite.cpp:1498|保留：BLE UUID/协议标识，无中文语义|
|0079|`b4b40201-b4b4-4a8f-9deb-bc87b8e0a8f5`|（保留原样）|src/modules/ble/BLE_Suite.cpp:1543|保留：BLE UUID/协议标识，无中文语义|
|0080|`00002a43-0000-1000-8000-00805f9b34fb`|（保留原样）|src/modules/ble/BLE_Suite.cpp:1588|保留：BLE UUID/协议标识，无中文语义|
|0081|`UTC+5 (Islamabad, Karachi, Tashkent)`|UTC+5（伊斯兰堡、卡拉奇、塔什干） UTC+5 (Islamabad, Karachi, Tashkent)|src/core/settings.cpp:921|已译|
|0082|`UTC+5.5 (New Delhi, Mumbai, Colombo)`|UTC+5.5（新德里、孟买、科伦坡） UTC+5.5 (New Delhi, Mumbai, Colombo)|src/core/settings.cpp:922|已译|
|0083|`UTC-2 (South Georgia, Mid-Atlantic)`|UTC-2（南乔治亚、中大西洋） UTC-2 (South Georgia, Mid-Atlantic)|src/core/settings.cpp:911|已译|
|0084|`UTC+2 (Cairo, Athens, Johannesburg)`|UTC+2（开罗、雅典、约翰内斯堡） UTC+2 (Cairo, Athens, Johannesburg)|src/core/settings.cpp:916|已译|
|0085|`FuriHalSubGhzPreset2FSKDev238Async`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:27|保留：射频调制/协议预设代号|
|0086|`FuriHalSubGhzPreset2FSKDev476Async`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:28|保留：射频调制/协议预设代号|
|0087|`FuriHalSubGhzPresetMSK99_97KbAsync`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:29|保留：射频调制/协议预设代号|
|0088|`FuriHalSubGhzPresetGFSK9_99KbAsync`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:30|保留：射频调制/协议预设代号|
|0089|`UTC+12 (Auckland, Fiji, Kamchatka)`|UTC+12（奥克兰、斐济、堪察加） UTC+12 (Auckland, Fiji, Kamchatka)|src/core/settings.cpp:934|已译|
|0090|`UTC-7 (Denver, Phoenix, Edmonton)`|UTC-7（丹佛、凤凰城、埃德蒙顿） UTC-7 (Denver, Phoenix, Edmonton)|src/core/settings.cpp:906|已译|
|0091|`UTC-4 (Caracas, Santiago, La Paz)`|UTC-4（加拉加斯、圣地亚哥、拉巴斯） UTC-4 (Caracas, Santiago, La Paz)|src/core/settings.cpp:909|已译|
|0092|`UTC+11 (Solomon Islands, Nouméa)`|UTC+11（所罗门群岛、努美阿） UTC+11 (Solomon Islands, Nouméa)|src/core/settings.cpp:933|已译|
|0093|`UTC-5 (New York, Toronto, Lima)`|UTC-5（纽约、多伦多、利马） UTC-5 (New York, Toronto, Lima)|src/core/settings.cpp:908|已译|
|0094|`UTC+3 (Moscow, Riyadh, Nairobi)`|UTC+3（莫斯科、利雅得、内罗毕） UTC+3 (Moscow, Riyadh, Nairobi)|src/core/settings.cpp:917|已译|
|0095|`UTC+6.5 (Yangon, Cocos Islands)`|UTC+6.5（仰光、科科斯群岛） UTC+6.5 (Yangon, Cocos Islands)|src/core/settings.cpp:925|已译|
|0096|`UTC+7 (Bangkok, Jakarta, Hanoi)`|UTC+7（曼谷、雅加达、河内） UTC+7 (Bangkok, Jakarta, Hanoi)|src/core/settings.cpp:926|已译|
|0097|`UTC+13 (Tonga, Phoenix Islands)`|UTC+13（汤加、凤凰群岛） UTC+13 (Tonga, Phoenix Islands)|src/core/settings.cpp:936|已译|
|0098|`Press OK to check device type.`|按 OK 检查设备类型 Press OK to check device type.|src/modules/rfid/PN532KillerTools.cpp:89|已译|
|0099|`FuriHalSubGhzPresetOok270Async`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:25|保留：射频调制/协议预设代号|
|0100|`FuriHalSubGhzPresetOok650Async`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:26|保留：射频调制/协议预设代号|
|0101|`WHISPERPAIR EXPLOIT SUCCESS!`|WHISPERPAIR 漏洞利用成功 WHISPERPAIR EXPLOIT SUCCESS!|src/modules/ble/BLE_Suite.cpp:1343|已译|
|0102|`Max duty cycle continuous TX`|最大占空比连续发送 Max duty cycle continuous TX|src/modules/rf/rf_jammer.cpp:56|已译|
|0103|`FASTPAIR VULNERABILITY TEST`|FASTPAIR 漏洞测试 FASTPAIR VULNERABILITY TEST|src/modules/ble/BLE_Suite.cpp:3460|已译|
|0104|`Broadcast (Advertise SSIDs)`|广播（通告 SSID） Broadcast (Advertise SSIDs)|src/modules/wifi/karma_attack.cpp:2830|已译|
|0105|`UTC-9.5 (Marquesas Islands)`|UTC-9.5（马克萨斯群岛） UTC-9.5 (Marquesas Islands)|src/core/settings.cpp:904|已译|
|0106|`UTC+1 (Berlin, Paris, Rome)`|UTC+1（柏林、巴黎、罗马） UTC+1 (Berlin, Paris, Rome)|src/core/settings.cpp:915|已译|
|0107|`UTC+4 (Dubai, Baku, Muscat)`|UTC+4（迪拜、巴库、马斯喀特） UTC+4 (Dubai, Baku, Muscat)|src/core/settings.cpp:919|已译|
|0108|`UTC+6 (Dhaka, Almaty, Omsk)`|UTC+6（达卡、阿拉木图、鄂木斯克） UTC+6 (Dhaka, Almaty, Omsk)|src/core/settings.cpp:924|已译|
|0109|`UTC+10.5 (Lord Howe Island)`|UTC+10.5（豪勋爵岛） UTC+10.5 (Lord Howe Island)|src/core/settings.cpp:932|已译|
|0110|`UTC+12.75 (Chatham Islands)`|UTC+12.75（查塔姆群岛） UTC+12.75 (Chatham Islands)|src/core/settings.cpp:935|已译|
|0111|`Y-modem transfer complete: `|Y-modem 传输完成 Y-modem transfer complete: |src/core/serial_commands/storage_commands.cpp:364|已译|
|0112|`FastPair Memory Corruption`|FastPair 内存损坏 FastPair Memory Corruption|src/modules/ble/BLE_Suite.cpp:5127|已译|
|0113|`UTC-10 (Honolulu, Papeete)`|UTC-10（檀香山、帕皮提） UTC-10 (Honolulu, Papeete)|src/core/settings.cpp:902|已译|
|0114|`UTC-9 (Anchorage, Gambell)`|UTC-9（安克雷奇、甘贝尔） UTC-9 (Anchorage, Gambell)|src/core/settings.cpp:903|已译|
|0115|`UTC-1 (Azores, Cape Verde)`|UTC-1（亚速尔群岛、佛得角） UTC-1 (Azores, Cape Verde)|src/core/settings.cpp:912|已译|
|0116|`UTC+9.5 (Adelaide, Darwin)`|UTC+9.5（阿德莱德、达尔文） UTC+9.5 (Adelaide, Darwin)|src/core/settings.cpp:930|已译|
|0117|`AirPods Pro 2nd Gen USB-C`|（保留原样）|src/modules/ble/ble_spam.cpp:718|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0118|`PIN BRUTE FORCE SUCCESS!`|PIN 码暴力破解成功 PIN BRUTE FORCE SUCCESS!|src/modules/ble/BLE_Suite.cpp:2861|已译|
|0119|`Quick Vulnerability Test`|快速漏洞测试 Quick Vulnerability Test|src/modules/ble/BLE_Suite.cpp:4946|已译|
|0120|`Test Vulnerability (CVE)`|测试漏洞（CVE） Test Vulnerability (CVE)|src/modules/ble/BLE_Suite.cpp:5030|已译|
|0121|`UTC-11 (Niue, Pago Pago)`|UTC-11（纽埃、帕果帕果） UTC-11 (Niue, Pago Pago)|src/core/settings.cpp:901|已译|
|0122|`Initializing USB HID...`|正在初始化 USB HID Initializing USB HID...|src/modules/others/clicker.cpp:442|已译|
|0123|`Station Deauth (Single)`|站点取消认证（单个） Station Deauth (Single)|src/modules/wifi/wifi_atks.cpp:930|已译|
|0124|`Active Broadcast Attack`|主动广播攻击 Active Broadcast Attack|src/modules/wifi/karma_attack.cpp:3132|已译|
|0125|`Beats Powerbeats Pro 2`|（保留原样）|src/modules/ble/ble_spam.cpp:722|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0126|`Test HID Vulnerability`|测试 HID 漏洞 Test HID Vulnerability|src/modules/ble/BLE_Suite.cpp:5087|已译|
|0127|`UNIVERSAL ATTACK CHAIN`|通用攻击链 UNIVERSAL ATTACK CHAIN|src/modules/ble/BLE_Suite.cpp:5250|已译|
|0128|`Pairwise key expansion`|成对密钥扩展 Pairwise key expansion|src/modules/wifi/wifi_recover.cpp:760|已译|
|0129|`DuckyScript Injection`|DuckyScript 注入 DuckyScript Injection|src/modules/ble/BLE_Suite.cpp:5208|已译|
|0130|`Continuity: Pin<->Pin`|连续性：引脚<->引脚 Continuity: Pin<->Pin|src/modules/wire/continuity.cpp:190|已译|
|0131|`Queue capture started`|队列捕获已开始 Queue capture started|src/modules/badusb_ble/ducky_typer.cpp:1198|已译|
|0132|`Capture decode failed`|捕获解码失败 Capture decode failed|src/modules/rf/rf_protopirate.cpp:461|已译|
|0133|`Passive (Listen only)`|被动（仅监听） Passive (Listen only)|src/modules/wifi/karma_attack.cpp:2822|已译|
|0134|`... and more devices`|以及更多设备 ... and more devices|src/modules/ble/ble_common.cpp:229|已译|
|0135|`Continuity: Pin->GND`|连续性：引脚->地 Continuity: Pin->GND|src/modules/wire/continuity.cpp:191|已译|
|0136|`0014BR.GOV.BCB.PIX01`|（保留原样）|src/modules/others/qrcode_menu.cpp:57|保留：技术代号或判断不准，保留原样避免生硬中文|
|0137|`Quick Remote Setup  `|快速远程设置 Quick Remote Setup  |src/modules/ir/ir_read.cpp:132|已译|
|0138|`UTC+5.75 (Kathmandu)`|UTC+5.75（加德满都） UTC+5.75 (Kathmandu)|src/core/settings.cpp:923|已译|
|0139|`Fail to load qrCodes`|加载二维码失败 Fail to load qrCodes|src/core/config.cpp:437|已译|
|0140|`AirPods Pro 2nd Gen`|（保留原样）|src/modules/ble/ble_spam.cpp:717|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0141|`Apple TV Connecting`|（保留原样）|src/modules/ble/ble_spam.cpp:753|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0142|`Apple TV Audio Sync`|（保留原样）|src/modules/ble/ble_spam.cpp:754|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0143|`WHISPERPAIR EXPLOIT`|WHISPERPAIR 漏洞利用 WHISPERPAIR EXPLOIT|src/modules/ble/BLE_Suite.cpp:1355|已译|
|0144|`AVRCP Media Control`|AVRCP 媒体控制 AVRCP Media Control|src/modules/ble/BLE_Suite.cpp:5048|已译|
|0145|`AUDIO PLAYER (BETA)`|音频播放器（测试版） AUDIO PLAYER (BETA)|src/modules/others/audio_player.cpp:310|已译|
|0146|`View decoded fields`|查看解码字段 View decoded fields|src/modules/rf/rf_protopirate.cpp:426|已译|
|0147|`Unrecognized signal`|无法识别的信号 Unrecognized signal|src/modules/rf/rf_protopirate.cpp:467|已译|
|0148|`Deauth+Clone+Verify`|取消认证+克隆+验证 Deauth+Clone+Verify|src/modules/wifi/wifi_atks.cpp:657|已译|
|0149|`UTC+14 (Kiritimati)`|UTC+14（基里蒂马蒂） UTC+14 (Kiritimati)|src/core/settings.cpp:937|已译|
|0150|`Type you HEX value:`|输入十六进制值 Type you HEX value:|src/core/mykeyboard.h:9|已译|
|0151|`Insert your number:`|输入数字 Insert your number:|src/core/mykeyboard.h:12|已译|
|0152|`ESPNOW send success`|ESPNOW 发送成功 ESPNOW send success|src/core/connect/esp_connection.cpp:204|已译|
|0153|`Beats Studio Buds+`|（保留原样）|src/modules/ble/ble_spam.cpp:739|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0154|`Setup New Apple TV`|（保留原样）|src/modules/ble/ble_spam.cpp:755|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0155|`Generic Swift Pair`|（保留原样）|src/modules/ble/ble_spam.cpp:766|保留：技术代号或判断不准，保留原样避免生硬中文|
|0156|`NeverGonnaGiveYoUp`|（保留原样）|src/modules/ble/ble_spam.cpp:776|保留：技术代号或判断不准，保留原样避免生硬中文|
|0157|`Test AVRCP Service`|测试 AVRCP 服务 Test AVRCP Service|src/modules/ble/BLE_Suite.cpp:5538|已译|
|0158|`Cannot open file: `|无法打开文件 Cannot open file: |src/modules/ble/BLE_Suite.cpp:3208|已译|
|0159|`Deauth All Clients`|取消所有客户端认证 Deauth All Clients|src/modules/wifi/wifi_atks.cpp:931|已译|
|0160|`Deauth Target List`|取消目标列表认证 Deauth Target List|src/modules/wifi/wifi_atks.cpp:932|已译|
|0161|`Default (BruceNet)`|默认（BruceNet） Default (BruceNet)|src/core/settings.cpp:1352|已译|
|0162|`Default (brucenet)`|默认（brucenet） Default (brucenet)|src/core/settings.cpp:1377|已译|
|0163|`Type your message:`|输入消息 Type your message:|src/core/mykeyboard.h:6|已译|
|0164|`Config - Direction`|配置 - 方向 Config - Direction|src/core/led_control.cpp:631|已译|
|0165|`Ninebot Generic 1`|（保留原样）|src/modules/ble/ble_ninebot.cpp:54|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0166|`Ninebot Generic 2`|（保留原样）|src/modules/ble/ble_ninebot.cpp:55|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0167|`Ninebot Generic 3`|（保留原样）|src/modules/ble/ble_ninebot.cpp:56|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0168|`AirPods Max USB-C`|（保留原样）|src/modules/ble/ble_spam.cpp:721|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0169|`Beats Studio Buds`|（保留原样）|src/modules/ble/ble_spam.cpp:734|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0170|`BLE JAMMER ACTIVE`|BLE 干扰器已激活 BLE JAMMER ACTIVE|src/modules/ble/BLE_Suite.cpp:2501|已译|
|0171|`Write Access Test`|写权限测试 Write Access Test|src/modules/ble/BLE_Suite.cpp:5226|已译|
|0172|`Cannot find radio`|找不到射频模块 Cannot find radio|src/modules/fm/fm.cpp:223|已译|
|0173|`Scan freq set to `|扫描频率设为 Scan freq set to |src/modules/rf/rf_utils.cpp:625|已译|
|0174|`Capture Handshake`|捕获握手 Capture Handshake|src/modules/wifi/wifi_atks.cpp:653|已译|
|0175|`AZERTY (Français)`|AZERTY（法语） AZERTY (Français)|src/core/mykeyboard.cpp:1387|已译|
|0176|`Always allow peer`|始终允许对端 Always allow peer|src/core/connect/serial_commands.cpp:104|已译|
|0177|`Beats Studio Pro`|（保留原样）|src/modules/ble/ble_spam.cpp:737|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0178|`TV Color Balance`|（保留原样）|src/modules/ble/ble_spam.cpp:751|保留：技术代号或判断不准，保留原样避免生硬中文|
|0179|`Apple Vision Pro`|（保留原样）|src/modules/ble/ble_spam.cpp:752|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0180|`HomeKit Apple TV`|（保留原样）|src/modules/ble/ble_spam.cpp:757|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0181|`Chamberlain 9bit`|（保留原样）|src/modules/rf/rf_bruteforce.h:24|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0182|`Select from Scan`|从扫描结果选择 Select from Scan|src/modules/wifi/deauther.cpp:886|已译|
|0183|`Load Custom File`|加载自定义文件 Load Custom File|src/modules/wifi/karma_attack.cpp:1882|已译|
|0184|`Previous Channel`|上一信道 Previous Channel|src/modules/wifi/karma_attack.cpp:2870|已译|
|0185|`UTC+0.5 (Tehran)`|UTC+0.5（德黑兰） UTC+0.5 (Tehran)|src/core/settings.cpp:914|已译|
|0186|`UTC+3.5 (Tehran)`|UTC+3.5（德黑兰） UTC+3.5 (Tehran)|src/core/settings.cpp:918|已译|
|0187|`UTC+8.75 (Eucla)`|UTC+8.75（尤克拉） UTC+8.75 (Eucla)|src/core/settings.cpp:928|已译|
|0188|`5  (+ 1 initial)`|5（+1 初始） 5  (+ 1 initial)|src/core/settings.cpp:1164|已译|
|0189|`10 (+ 1 initial)`|10（+1 初始） 10 (+ 1 initial)|src/core/settings.cpp:1165|已译|
|0190|`QWERTY (English)`|QWERTY（英语） QWERTY (English)|src/core/mykeyboard.cpp:1382|已译|
|0191|`QWERTZ (Deutsch)`|QWERTZ（德语） QWERTZ (Deutsch)|src/core/mykeyboard.cpp:1392|已译|
|0192|`AirPods 2nd Gen`|（保留原样）|src/modules/ble/ble_spam.cpp:729|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0193|`AirPods 3rd Gen`|（保留原样）|src/modules/ble/ble_spam.cpp:730|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0194|`Beats Solo Buds`|（保留原样）|src/modules/ble/ble_spam.cpp:741|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0195|`Setup New Phone`|（保留原样）|src/modules/ble/ble_spam.cpp:749|保留：技术代号或判断不准，保留原样避免生硬中文|
|0196|`Transfer Number`|（保留原样）|src/modules/ble/ble_spam.cpp:750|保留：技术代号或判断不准，保留原样避免生硬中文|
|0197|`Pixel Fast Pair`|（保留原样）|src/modules/ble/ble_spam.cpp:763|保留：技术代号或判断不准，保留原样避免生硬中文|
|0198|`Start Waterfall`|启动瀑布图 Start Waterfall|src/modules/rf/rf_waterfall.cpp:25|已译|
|0199|`2FSKDev238Async`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:11|保留：射频调制/协议预设代号|
|0200|`2FSKDev476Async`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:12|保留：射频调制/协议预设代号|
|0201|`MSK99_97KbAsync`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:13|保留：射频调制/协议预设代号|
|0202|`GFSK9_99KbAsync`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:14|保留：射频调制/协议预设代号|
|0203|`Enhanced Deauth`|增强型取消认证 Enhanced Deauth|src/modules/wifi/wifi_atks.cpp:263|已译|
|0204|`Spamming Random`|泛洪-随机 Spamming Random|src/modules/wifi/wifi_atks.cpp:848|已译|
|0205|`Spamming Single`|泛洪-单个 Spamming Single|src/modules/wifi/wifi_atks.cpp:854|已译|
|0206|`Spamming Custom`|泛洪-自定义 Spamming Custom|src/modules/wifi/wifi_atks.cpp:858|已译|
|0207|`Channel Control`|信道控制 Channel Control|src/modules/wifi/karma_attack.cpp:2856|已译|
|0208|`Attack Settings`|攻击设置 Attack Settings|src/modules/wifi/karma_attack.cpp:2903|已译|
|0209|`Select Template`|选择模板 Select Template|src/modules/wifi/karma_attack.cpp:3082|已译|
|0210|`Attack Strategy`|攻击策略 Attack Strategy|src/modules/wifi/karma_attack.cpp:3084|已译|
|0211|`Active Portal: `|活动门户 Active Portal: |src/modules/wifi/karma_attack.cpp:2500|已译|
|0212|`Landscape (180)`|横屏（180） Landscape (180)|src/core/settings.cpp:71|已译|
|0213|`UTC+4.5 (Kabul)`|UTC+4.5（喀布尔） UTC+4.5 (Kabul)|src/core/settings.cpp:920|已译|
|0214|`Rainbow Breathe`|彩虹呼吸 Rainbow Breathe|src/core/led_control.cpp:601|已译|
|0215|`Sync To Encoder`|同步到编码器 Sync To Encoder|src/core/led_control.cpp:684|已译|
|0216|`Write success!`|写入成功 Write success!|src/modules/ble/ble_ninebot.cpp:68|已译|
|0217|`Powerbeats Pro`|（保留原样）|src/modules/ble/ble_spam.cpp:732|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0218|`Beats Solo Pro`|（保留原样）|src/modules/ble/ble_spam.cpp:733|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0219|`Beats Studio 3`|（保留原样）|src/modules/ble/ble_spam.cpp:736|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0220|`Powerbeats Fit`|（保留原样）|src/modules/ble/ble_spam.cpp:742|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0221|`Apple TV Setup`|（保留原样）|src/modules/ble/ble_spam.cpp:748|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0222|`Setup New iPad`|（保留原样）|src/modules/ble/ble_spam.cpp:759|保留：技术代号或判断不准，保留原样避免生硬中文|
|0223|`Start Terminal`|启动终端 Start Terminal|src/modules/wire/uart_terminal.cpp:270|已译|
|0224|`Scan ISO14443A`|扫描 ISO14443A Scan ISO14443A|src/modules/rfid/pn532ble.cpp:96|已译|
|0225|`via UART port.`|通过 UART 端口 via UART port.|src/modules/rfid/PN532KillerTools.cpp:88|已译|
|0226|`CTRL-ALT-SHIFT`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:182|保留：键盘键名/组合键，行业通用代号|
|0227|`CTRL-SHIFT-GUI`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:185|保留：键盘键名/组合键，行业通用代号|
|0228|`Receive signal`|接收信号 Receive signal|src/modules/rf/rf_protopirate.cpp:687|已译|
|0229|`Record another`|再录一条 Record another|src/modules/rf/record.cpp:376|已译|
|0230|`Intertechno_V3`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:95|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0231|`Select Channel`|选择信道 Select Channel|src/modules/wifi/deauther.cpp:887|已译|
|0232|`Spamming Funny`|泛洪-搞笑 Spamming Funny|src/modules/wifi/wifi_atks.cpp:838|已译|
|0233|`Spamming Ricky`|泛洪-瑞奇 Spamming Ricky|src/modules/wifi/wifi_atks.cpp:843|已译|
|0234|`Enhanced Stats`|增强统计 Enhanced Stats|src/modules/wifi/karma_attack.cpp:2772|已译|
|0235|`Rotate MAC Now`|立即轮换 MAC Rotate MAC Now|src/modules/wifi/karma_attack.cpp:2810|已译|
|0236|`Stop Broadcast`|停止广播 Stop Broadcast|src/modules/wifi/karma_attack.cpp:3136|已译|
|0237|`Reset Counters`|重置计数器 Reset Counters|src/modules/wifi/sniffer.cpp:1337|已译|
|0238|`Portrait (+90)`|竖屏（+90） Portrait (+90)|src/core/settings.cpp:73|已译|
|0239|`Portrait (-90)`|竖屏（-90） Portrait (-90)|src/core/settings.cpp:74|已译|
|0240|`Config - Speed`|配置 - 速度 Config - Speed|src/core/led_control.cpp:623|已译|
|0241|`Anti-Clockwise`|逆时针 Anti-Clockwise|src/core/led_control.cpp:710|已译|
|0242|`:root{--color:`|（保留原样）|src/core/wifi/webInterface.cpp:360|保留：代码/HTML/URI 片段，非界面文案|
|0243|`Connecting...`|连接中 Connecting...|src/modules/ble/ble_ninebot.cpp:149|已译|
|0244|`AirPods 4 ANC`|（保留原样）|src/modules/ble/ble_spam.cpp:719|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0245|`Hermes AirTag`|（保留原样）|src/modules/ble/ble_spam.cpp:727|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0246|`Beats Fit Pro`|（保留原样）|src/modules/ble/ble_spam.cpp:738|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0247|`HomePod Setup`|（保留原样）|src/modules/ble/ble_spam.cpp:756|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0248|`Pair Apple TV`|（保留原样）|src/modules/ble/ble_spam.cpp:758|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0249|`Application: `|应用 Application: |src/modules/rfid/emv_reader.cpp:14|已译|
|0250|`Load ISO15693`|加载 ISO15693 Load ISO15693|src/modules/rfid/pn532ble.cpp:191|已译|
|0251|`URI Message: `|URI 消息 URI Message: |src/modules/rfid/pn532ble.cpp:1390|已译|
|0252|`Upload Amiibo`|上传 Amiibo Upload Amiibo|src/modules/rfid/amiibo.cpp:65|已译|
|0253|`Random Manual`|随机-手动 Random Manual|src/modules/rfid/amiibo.cpp:102|已译|
|0254|`ALT-SHIFT-GUI`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:184|保留：键盘键名/组合键，行业通用代号|
|0255|`Default faces`|默认表情 Default faces|src/modules/pwnagotchi/spam.cpp:255|已译|
|0256|`Ansonic 12bit`|（保留原样）|src/modules/rf/rf_bruteforce.h:21|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0257|`Mitsubishi V0`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:85|保留：技术代号或判断不准，保留原样避免生硬中文|
|0258|`Mitsubishi v0`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:86|保留：技术代号或判断不准，保留原样避免生硬中文|
|0259|`Land Rover V0`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:87|保留：技术代号或判断不准，保留原样避免生硬中文|
|0260|`Honeywell_WDB`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:101|保留：技术代号或判断不准，保留原样避免生硬中文|
|0261|`Linear_Delta3`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:103|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0262|`Schrader_TPMS`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:138|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0263|`Wifi menu end`|（保留原样）|src/modules/wifi/wifi_atks.cpp:333|保留：技术代号或判断不准，保留原样避免生硬中文|
|0264|`SSID Database`|SSID 数据库 SSID Database|src/modules/wifi/karma_attack.cpp:2961|已译|
|0265|`Database Info`|数据库信息 Database Info|src/modules/wifi/karma_attack.cpp:2986|已译|
|0266|`View Captures`|查看捕获 View Captures|src/modules/wifi/karma_attack.cpp:3219|已译|
|0267|`Scan networks`|扫描网络 Scan networks|src/modules/wifi/wifite.cpp:237|已译|
|0268|`Inject String`|注入字符串 Inject String|src/modules/NRF24/nrf_mousejack.cpp:900|已译|
|0269|`Midnight Blue`|午夜蓝 Midnight Blue|src/core/settingsColor.h:71|已译|
|0270|`Shocking Pink`|艳粉色 Shocking Pink|src/core/settingsColor.h:74|已译|
|0271|`PN532 I2C G33`|（保留原样）|src/core/settings.cpp:792|保留：技术代号或判断不准，保留原样避免生硬中文|
|0272|`PN532 I2C G36`|（保留原样）|src/core/settings.cpp:795|保留：技术代号或判断不准，保留原样避免生硬中文|
|0273|`CC1101 M5 Cap`|（保留原样）|src/core/settings.cpp:819|保留：技术代号或判断不准，保留原样避免生硬中文|
|0274|`Default MAC (`|默认 MAC（ Default MAC (|src/core/settings.cpp:1508|已译|
|0275|`IR Choose cmd`|红外选择命令 IR Choose cmd|src/core/sd_functions.cpp:750|已译|
|0276|`IR Tx SpamAll`|红外发送-全部泛洪 IR Tx SpamAll|src/core/sd_functions.cpp:754|已译|
|0277|`JS Script Run`|JS 脚本运行 JS Script Run|src/core/sd_functions.cpp:790|已译|
|0278|`Running, Wait`|运行中，请等待 Running, Wait|src/core/display.h:209|已译|
|0279|`-- Page Up --`|-- 上一页 -- -- Page Up --|src/core/display.cpp:1067|已译|
|0280|`Rainbow Chase`|彩虹追逐 Rainbow Chase|src/core/led_control.cpp:594|已译|
|0281|`Beats Solo 3`|（保留原样）|src/modules/ble/ble_spam.cpp:723|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0282|`Powerbeats 3`|（保留原样）|src/modules/ble/ble_spam.cpp:731|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0283|`Beats Solo 4`|（保留原样）|src/modules/ble/ble_spam.cpp:740|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0284|`Set UID Mode`|设置 UID 模式 Set UID Mode|src/modules/rfid/amiibo.cpp:66|已译|
|0285|`Wifi Network`|WiFi 网络 Wifi Network|src/modules/rfid/tag_o_matic.cpp:537|已译|
|0286|`HF Clone UID`|高频克隆 UID HF Clone UID|src/modules/rfid/chameleon.cpp:100|已译|
|0287|`Choose digit`|选择个位 Choose digit|src/modules/fm/fm.cpp:93|已译|
|0288|`IncursioHack`|（保留原样）|src/modules/others/tururururu.cpp:183|保留：技术代号或判断不准，保留原样避免生硬中文|
|0289|`Save&Display`|保存并显示 Save&Display|src/modules/others/qrcode_menu.cpp:86|已译|
|0290|`CTRL-ALT-GUI`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:183|保留：键盘键名/组合键，行业通用代号|
|0291|`Print Screen`|打印屏幕 Print Screen|src/modules/badusb_ble/ducky_typer.cpp:346|已译|
|0292|`Find friends`|查找伙伴 Find friends|src/modules/pwnagotchi/pwnagotchi.cpp:384|已译|
|0293|`Pwngrid spam`|Pwngrid 泛洪 Pwngrid spam|src/modules/pwnagotchi/pwnagotchi.cpp:385|已译|
|0294|`RF Waterfall`|RF 瀑布图 RF Waterfall|src/modules/rf/rf_waterfall.cpp:76|已译|
|0295|`Holtek 12bit`|（保留原样）|src/modules/rf/rf_bruteforce.h:22|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0296|`Linear 10bit`|（保留原样）|src/modules/rf/rf_bruteforce.h:23|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0297|`RF Scan Copy`|RF 扫描复制 RF Scan Copy|src/modules/rf/rf_scan.h:55|已译|
|0298|`Holtek_12bit`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:229|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0299|`Holtec 12bit`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:93|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0300|`Holtek_HT12X`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:94|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0301|`Somfy_Keytis`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:112|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0302|`Renault_TPMS`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:142|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0303|`Citroen_TPMS`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:144|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0304|`Dickert_MAHS`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:167|保留：技术代号或判断不准，保留原样避免生硬中文|
|0305|`Deauth Flood`|取消认证洪水 Deauth Flood|src/modules/wifi/wifi_atks.cpp:262|已译|
|0306|`Clone Portal`|克隆门户 Clone Portal|src/modules/wifi/wifi_atks.cpp:655|已译|
|0307|`Deauth+Clone`|取消认证+克隆 Deauth+Clone|src/modules/wifi/wifi_atks.cpp:656|已译|
|0308|`Custom SSIDs`|自定义 SSID Custom SSIDs|src/modules/wifi/wifi_atks.cpp:856|已译|
|0309|`Next Channel`|下一信道 Next Channel|src/modules/wifi/karma_attack.cpp:2859|已译|
|0310|`Set Interval`|设置间隔 Set Interval|src/modules/wifi/karma_attack.cpp:2887|已译|
|0311|`Portal Creds`|门户凭据 Portal Creds|src/modules/wifi/karma_attack.cpp:3222|已译|
|0312|`Clear Probes`|清除探测 Clear Probes|src/modules/wifi/karma_attack.cpp:3257|已译|
|0313|`Exit Sniffer`|退出嗅探器 Exit Sniffer|src/modules/wifi/sniffer.cpp:1350|已译|
|0314|`Test        `|测试 Test        |src/modules/NRF24/nrf_jammer.cpp:78|已译|
|0315|`WiFi        `|（保留原样）|src/modules/NRF24/nrf_jammer.cpp:79|保留：技术代号或判断不准，保留原样避免生硬中文|
|0316|`BLEch       `|（保留原样）|src/modules/NRF24/nrf_jammer.cpp:80|保留：技术代号或判断不准，保留原样避免生硬中文|
|0317|`BLE Adv Pri `|（保留原样）|src/modules/NRF24/nrf_jammer.cpp:81|保留：技术代号或判断不准，保留原样避免生硬中文|
|0318|`Bluetooth   `|蓝牙 Bluetooth   |src/modules/NRF24/nrf_jammer.cpp:82|已译|
|0319|`USB         `|（保留原样）|src/modules/NRF24/nrf_jammer.cpp:83|保留：技术代号或判断不准，保留原样避免生硬中文|
|0320|`Video Stream`|视频流 Video Stream|src/modules/NRF24/nrf_jammer.cpp:84|已译|
|0321|`RC          `|遥控 RC          |src/modules/NRF24/nrf_jammer.cpp:85|已译|
|0322|`Zigbee      `|（保留原样）|src/modules/NRF24/nrf_jammer.cpp:86|保留：技术代号或判断不准，保留原样避免生硬中文|
|0323|`Full        `|全部 Full        |src/modules/NRF24/nrf_jammer.cpp:87|已译|
|0324|`Set NRF Mode`|设置 NRF 模式 Set NRF Mode|src/modules/NRF24/nrf_mousejack.cpp:938|已译|
|0325|`Scan Devices`|扫描设备 Scan Devices|src/modules/NRF24/nrf_mousejack.cpp:943|已译|
|0326|`View Targets`|查看目标 View Targets|src/modules/NRF24/nrf_mousejack.cpp:951|已译|
|0327|`Wigle Upload`|Wigle 上传 Wigle Upload|src/core/sd_functions.cpp:767|已译|
|0328|`Wigle Up All`|Wigle 全部上传 Wigle Up All|src/core/sd_functions.cpp:772|已译|
|0329|`Decrypt+Type`|解密+输入 Decrypt+Type|src/core/sd_functions.cpp:813|已译|
|0330|`Decrypt+Show`|解密+显示 Decrypt+Show|src/core/sd_functions.cpp:826|已译|
|0331|`regular_menu`|（保留原样）|src/core/utils.cpp:277|保留：内部标识/主题资源名/文件名，非界面文案|
|0332|`Company: 0x`|公司：0x Company: 0x|src/modules/ble/ble_sniffer.cpp:50|已译|
|0333|`AirPods Pro`|（保留原样）|src/modules/ble/ble_spam.cpp:716|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0334|`AirPods Max`|（保留原样）|src/modules/ble/ble_spam.cpp:724|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0335|`Galaxy Buds`|（保留原样）|src/modules/ble/ble_spam.cpp:779|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0336|`Visit Bruce`|访问 Bruce Visit Bruce|src/modules/rfid/pn532ble.cpp:202|已译|
|0337|`Random Auto`|随机-自动 Random Auto|src/modules/rfid/amiibo.cpp:101|已译|
|0338|`PN532Killer`|（保留原样）|src/modules/rfid/PN532KillerTools.h:27|保留：技术代号或判断不准，保留原样避免生硬中文|
|0339|`Saved links`|已保存链接 Saved links|src/modules/rfid/tag_o_matic.cpp:538|已译|
|0340|`scan_result`|（保留原样）|src/modules/rfid/tag_o_matic.cpp:714|保留：内部标识/主题资源名/文件名，非界面文案|
|0341|`Choose tens`|选择十位 Choose tens|src/modules/fm/fm.cpp:127|已译|
|0342|`Please wait`|请稍候 Please wait|src/modules/others/clicker.cpp:447|已译|
|0343|`CTRL-ESCAPE`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:177|保留：技术代号或判断不准，保留原样避免生硬中文|
|0344|`Right Shift`|右换档键 Right Shift|src/modules/badusb_ble/ducky_typer.cpp:318|已译|
|0345|`Right Arrow`|右方向键 Right Arrow|src/modules/badusb_ble/ducky_typer.cpp:328|已译|
|0346|`Scroll Lock`|滚动锁定键 Scroll Lock|src/modules/badusb_ble/ducky_typer.cpp:345|已译|
|0347|`Start Freq.`|起始频率 Start Freq.|src/modules/rf/rf_waterfall.cpp:26|已译|
|0348|`Ook650Async`|（保留原样）|src/modules/rf/rf_protopirate.cpp:159|保留：射频调制/协议预设代号|
|0349|`Frequency: `|频率 Frequency: |src/modules/rf/rf_protopirate.cpp:656|已译|
|0350|`Durations: `|持续时间 Durations: |src/modules/rf/rf_protopirate.cpp:377|已译|
|0351|`300-348 MHz`|300-348 兆赫 300-348 MHz|src/modules/rf/rf_utils.cpp:16|已译|
|0352|`Holtek_HT12`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:43|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0353|`RcSwitch_10`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:56|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0354|`RcSwitch_11`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:57|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0355|`RcSwitch_12`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:58|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0356|`Ook270Async`|（保留原样）|src/modules/rf/protocols/rf_presets.cpp:9|保留：射频调制/协议预设代号|
|0357|`Somfy_Telis`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:110|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0358|`Hormann_HSM`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:114|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0359|`Nice_Flor_S`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:120|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0360|`Nero_Sketch`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:126|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0361|`Toyota_TPMS`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:146|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0362|`Custom Html`|自定义 HTML Custom Html|src/modules/wifi/evil_portal.cpp:80|已译|
|0363|`Custom Wifi`|自定义 WiFi Custom Wifi|src/modules/wifi/evil_portal.cpp:101|已译|
|0364|`Exit Portal`|退出门户 Exit Portal|src/modules/wifi/evil_portal.cpp:328|已译|
|0365|`Target Atks`|目标攻击 Target Atks|src/modules/wifi/wifi_atks.cpp:257|已译|
|0366|`Beacon SPAM`|信标泛洪 Beacon SPAM|src/modules/wifi/wifi_atks.cpp:261|已译|
|0367|`Random SSID`|随机 SSID Random SSID|src/modules/wifi/wifi_atks.cpp:845|已译|
|0368|`Single SSID`|单个 SSID Single SSID|src/modules/wifi/wifi_atks.cpp:851|已译|
|0369|`KARMA SETUP`|KARMA 设置 KARMA SETUP|src/modules/wifi/karma_attack.cpp:1875|已译|
|0370|`Full (Both)`|全部（两者） Full (Both)|src/modules/wifi/karma_attack.cpp:2840|已译|
|0371|`Save Probes`|保存探测 Save Probes|src/modules/wifi/karma_attack.cpp:3247|已译|
|0372|`Troll: OFF=`|恶搞：OFF= Troll: OFF=|src/modules/wifi/netcut.cpp:729|已译|
|0373|`DuckyScript`|（保留原样）|src/modules/NRF24/nrf_mousejack.cpp:901|保留：技术代号或判断不准，保留原样避免生硬中文|
|0374|`Saved pin: `|已保存 PIN： Saved pin: |src/core/settings.cpp:1152|已译|
|0375|`I2S Philips`|I2S 飞利浦格式 I2S Philips|src/core/settings.cpp:1754|已译|
|0376|`interpreter`|解释器 interpreter|src/core/theme.cpp:54|已译|
|0377|`Solid Color`|纯色 Solid Color|src/core/led_control.cpp:550|已译|
|0378|`Color Cycle`|颜色循环 Color Cycle|src/core/led_control.cpp:565|已译|
|0379|`Color Wheel`|色轮 Color Wheel|src/core/led_control.cpp:573|已译|
|0380|`Ninebot F2`|（保留原样）|src/modules/ble/ble_ninebot.cpp:53|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0381|`Beats Flex`|（保留原样）|src/modules/ble/ble_spam.cpp:725|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0382|`Channels: `|通道 Channels: |src/modules/wire/logic_analyzer.cpp:462|已译|
|0383|`Phone Call`|电话 Phone Call|src/modules/rfid/pn532ble.cpp:204|已译|
|0384|`Send Email`|发送邮件 Send Email|src/modules/rfid/pn532ble.cpp:205|已译|
|0385|`CTRL-SHIFT`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:175|保留：键盘键名/组合键，行业通用代号|
|0386|`Right Ctrl`|右 Ctrl Right Ctrl|src/modules/badusb_ble/ducky_typer.cpp:317|已译|
|0387|`Down Arrow`|下方向键 Down Arrow|src/modules/badusb_ble/ducky_typer.cpp:326|已译|
|0388|`Left Arrow`|左方向键 Left Arrow|src/modules/badusb_ble/ducky_typer.cpp:327|已译|
|0389|`Send Queue`|发送队列 Send Queue|src/modules/badusb_ble/ducky_typer.cpp:1201|已译|
|0390|`FRND 0 (0)`|（保留原样）|src/modules/pwnagotchi/ui.cpp:83|保留：电子宠物表情/状态符号|
|0391|`Came 12bit`|（保留原样）|src/modules/rf/rf_bruteforce.h:19|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0392|`Nice 12bit`|（保留原样）|src/modules/rf/rf_bruteforce.h:20|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0393|`FULL POWER`|全功率 FULL POWER|src/modules/rf/rf_jammer.cpp:13|已译|
|0394|`FAAC_RC,XT`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:203|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0395|`NICE_Smilo`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:205|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0396|`Mastercode`|主密码 Mastercode|src/modules/rf/protocols/rf_encoder.cpp:223|已译|
|0397|`Nice_12bit`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:225|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0398|`RcSwitch_1`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:47|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0399|`RcSwitch_2`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:48|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0400|`RcSwitch_3`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:49|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0401|`RcSwitch_4`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:50|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0402|`RcSwitch_5`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:51|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0403|`RcSwitch_6`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:52|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0404|`RcSwitch_7`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:53|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0405|`RcSwitch_8`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:54|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0406|`RcSwitch_9`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:55|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0407|`Phoenix_V2`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:95|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0408|`PowerSmart`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:93|保留：技术代号或判断不准，保留原样避免生硬中文|
|0409|`SecPlus_v1`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:106|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0410|`SecPlus_v2`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:108|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0411|`CAME_Atomo`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:118|保留：技术代号或判断不准，保留原样避免生硬中文|
|0412|`Nero_Radio`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:124|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0413|`Chamb_Code`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:157|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0414|`Marantec24`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:159|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0415|`Revers_RB2`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:169|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0416|`View Creds`|查看凭据 View Creds|src/modules/wifi/evil_portal.cpp:329|已译|
|0417|`Funny SSID`|搞笑 SSID Funny SSID|src/modules/wifi/wifi_atks.cpp:835|已译|
|0418|`Ricky Roll`|瑞奇滚动 Ricky Roll|src/modules/wifi/wifi_atks.cpp:840|已译|
|0419|`Handshakes`|握手包 Handshakes|src/modules/wifi/karma_attack.cpp:3232|已译|
|0420|`Exit Karma`|退出 KARMA Exit Karma|src/modules/wifi/karma_attack.cpp:3293|已译|
|0421|`Restored: `|已恢复 Restored: |src/modules/wifi/netcut.cpp:763|已译|
|0422|`Deauth Now`|立即取消认证 Deauth Now|src/modules/wifi/sniffer.cpp:1336|已译|
|0423|`GPS Read: `|GPS 读取 GPS Read: |src/modules/gps/wardriving.cpp:123|已译|
|0424|`Scan done.`|扫描完成 Scan done.|src/modules/gps/wardriving.cpp:424|已译|
|0425|`Overwrite `|覆盖 Overwrite |src/modules/ir/ir_read.cpp:496|已译|
|0426|`Lime Green`|青柠绿 Lime Green|src/core/settingsColor.h:66|已译|
|0427|`Dark Green`|深绿 Dark Green|src/core/settingsColor.h:68|已译|
|0428|`Light Blue`|浅蓝 Light Blue|src/core/settingsColor.h:69|已译|
|0429|`115200 bps`|（保留原样）|src/core/settings.cpp:1336|保留：波特率数值，无中文语义|
|0430|`Bruce Wiki`|Bruce 维基 Bruce Wiki|src/core/config.h:110|已译|
|0431|`Bruce Site`|Bruce 官网 Bruce Site|src/core/config.h:111|已译|
|0432|`View Image`|查看图片 View Image|src/core/sd_functions.cpp:743|已译|
|0433|`WDG Upload`|WDG 上传 WDG Upload|src/core/sd_functions.cpp:777|已译|
|0434|`WDG Up All`|WDG 全部上传 WDG Up All|src/core/sd_functions.cpp:782|已译|
|0435|`Play Audio`|播放音频 Play Audio|src/core/sd_functions.cpp:840|已译|
|0436|`boot_sound`|（保留原样）|src/core/theme.cpp:60|保留：内部标识/主题资源名/文件名，非界面文案|
|0437|`Chase Tail`|追逐尾迹 Chase Tail|src/core/led_control.cpp:587|已译|
|0438|`Stop WebUI`|停止 WebUI Stop WebUI|src/core/wifi/webInterface.cpp:95|已译|
|0439|`AirPods 4`|（保留原样）|src/modules/ble/ble_spam.cpp:720|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0440|`<no name>`|<无名称> <no name>|src/modules/ble/ble_common.cpp:219|已译|
|0441|`Version: `|版本 Version: |src/modules/rfid/pn532ble.cpp:281|已译|
|0442|`Payload: `|载荷 Payload: |src/modules/rfid/pn532ble.cpp:1380|已译|
|0443|`MFKey32v2`|（保留原样）|src/modules/rfid/PN532KillerTools.cpp:536|保留：技术代号或判断不准，保留原样避免生硬中文|
|0444|`ALT-SHIFT`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:178|保留：键盘键名/组合键，行业通用代号|
|0445|`GUI-SHIFT`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:180|保留：键盘键名/组合键，行业通用代号|
|0446|`GUI-SPACE`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:181|保留：键盘键名/组合键，行业通用代号|
|0447|`Right Alt`|右 Alt Right Alt|src/modules/badusb_ble/ducky_typer.cpp:319|已译|
|0448|`Right GUI`|右 GUI Right GUI|src/modules/badusb_ble/ducky_typer.cpp:320|已译|
|0449|`Page Down`|下一页 Page Down|src/modules/badusb_ble/ducky_typer.cpp:332|已译|
|0450|`Backspace`|退格键 Backspace|src/modules/badusb_ble/ducky_typer.cpp:341|已译|
|0451|`Caps Lock`|大写锁定键 Caps Lock|src/modules/badusb_ble/ducky_typer.cpp:343|已译|
|0452|`End Freq.`|结束频率 End Freq.|src/modules/rf/rf_waterfall.cpp:27|已译|
|0453|`Repeats: `|重复次数 Repeats: |src/modules/rf/rf_bruteforce.cpp:109|已译|
|0454|`Aprimatic`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:204|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0455|`Centurion`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:209|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0456|`MagicXor1`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:258|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0457|`MagicSer1`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:259|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0458|`MagicSer2`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:260|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0459|`MagicSer3`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:261|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0460|`SimpleJCM`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:265|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0461|`PhoenixV2`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:230|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0462|`Princeton`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:32|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0463|`Suzuki V0`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:81|保留：技术代号或判断不准，保留原样避免生硬中文|
|0464|`CAME_Twee`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:116|保留：技术代号或判断不准，保留原样避免生硬中文|
|0465|`Ford_TPMS`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:140|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0466|`Template:`|模板 Template:|src/modules/wifi/karma_attack.cpp:2490|已译|
|0467|`Free Wifi`|免费 WiFi Free Wifi|src/modules/wifi/evil_portal.h:53|已译|
|0468|`Auto test`|自动测试 Auto test|src/modules/wifi/wifite.cpp:114|已译|
|0469|`<unknown>`|（保留原样）|src/modules/bjs_interpreter/ble_js.cpp:39|保留：代码/HTML/URI 片段，非界面文案|
|0470|`Bruce-App`|Bruce 应用 Bruce-App|src/modules/bjs_interpreter/ble_js.cpp:52|已译|
|0471|`Undefined`|未定义 Undefined|src/modules/bjs_interpreter/device_js.cpp:16|已译|
|0472|`LED STRIP`|LED 灯带 LED STRIP|src/modules/ir/ir_read.cpp:120|已译|
|0473|`Dark Gray`|深灰 Dark Gray|src/core/settingsColor.h:62|已译|
|0474|`19200 bps`|（保留原样）|src/core/settings.cpp:1333|保留：波特率数值，无中文语义|
|0475|`38400 bps`|（保留原样）|src/core/settings.cpp:1334|保留：波特率数值，无中文语义|
|0476|`57600 bps`|（保留原样）|src/core/settings.cpp:1335|保留：波特率数值，无中文语义|
|0477|`Little FS`|LittleFS 文件系统 Little FS|src/core/settings.cpp:1829|已译|
|0478|`View File`|查看文件 View File|src/core/sd_functions.cpp:727|已译|
|0479|`File Info`|文件信息 File Info|src/core/sd_functions.cpp:728|已译|
|0480|`Subghz Tx`|SubGHz 发送 Subghz Tx|src/core/sd_functions.cpp:760|已译|
|0481|`{"width":`|（保留原样）|src/core/utils.cpp:281|保留：代码/HTML/URI 片段，非界面文案|
|0482|`Clockwise`|顺时针 Clockwise|src/core/led_control.cpp:703|已译|
|0483|`rfid_dump`|（保留原样）|src/core/serial_commands/rfid_commands.cpp:217|保留：技术代号或判断不准，保留原样避免生硬中文|
|0484|`Broadcast`|广播 Broadcast|src/core/connect/esp_connection.cpp:110|已译|
|0485|`Glitch: `|毛刺 Glitch: |src/modules/wire/logic_analyzer.cpp:485|已译|
|0486|`Save CSV`|保存 CSV Save CSV|src/modules/wire/logic_analyzer.cpp:498|已译|
|0487|`Read MFC`|读取 MFC Read MFC|src/modules/rfid/pn532ble.cpp:111|已译|
|0488|`Read MFU`|读取 MFU Read MFU|src/modules/rfid/pn532ble.cpp:112|已译|
|0489|`Load MFC`|加载 MFC Load MFC|src/modules/rfid/pn532ble.cpp:189|已译|
|0490|`Load MFU`|加载 MFU Load MFU|src/modules/rfid/pn532ble.cpp:190|已译|
|0491|`Open Url`|打开网址 Open Url|src/modules/rfid/pn532ble.cpp:203|已译|
|0492|`Scan UID`|扫描 UID Scan UID|src/modules/rfid/PN532KillerTools.cpp:503|已译|
|0493|`CTRL-ALT`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:174|保留：键盘键名/组合键，行业通用代号|
|0494|`CTRL-GUI`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:176|保留：键盘键名/组合键，行业通用代号|
|0495|`Up Arrow`|上方向键 Up Arrow|src/modules/badusb_ble/ducky_typer.cpp:325|已译|
|0496|`Num Lock`|数字锁定键 Num Lock|src/modules/badusb_ble/ducky_typer.cpp:344|已译|
|0497|`KP Enter`|小键盘回车 KP Enter|src/modules/badusb_ble/ducky_typer.cpp:383|已译|
|0498|`Queued: `|排队中 Queued: |src/modules/badusb_ble/ducky_typer.cpp:474|已译|
|0499|`Peccinin`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:202|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0500|`StarLine`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:75|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0501|`Honda V0`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:82|保留：技术代号或判断不准，保留原样避免生硬中文|
|0502|`Mitsu V0`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:83|保留：技术代号或判断不准，保留原样避免生硬中文|
|0503|`Mitsu v0`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:84|保留：技术代号或判断不准，保留原样避免生硬中文|
|0504|`Nice FLO`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:90|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0505|`Marantec`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:97|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0506|`Doitrand`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:149|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0507|`Magellan`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:151|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0508|`MegaCode`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:171|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0509|`Channel `|信道 Channel |src/modules/wifi/deauther.cpp:863|已译|
|0510|`Set Mode`|设置模式 Set Mode|src/modules/wifi/karma_attack.cpp:2819|已译|
|0511|`New File`|新建文件 New File|src/modules/wifi/sniffer.cpp:1307|已译|
|0512|`Carousel`|轮播 Carousel|src/core/settings.cpp:338|已译|
|0513|`M5 RFID2`|（保留原样）|src/core/settings.cpp:788|保留：技术代号或判断不准，保留原样避免生硬中文|
|0514|`9600 bps`|（保留原样）|src/core/settings.cpp:1332|保留：波特率数值，无中文语义|
|0515|`BruceNet`|（保留原样）|src/core/config.h:74|保留：技术代号或判断不准，保留原样避免生硬中文|
|0516|`Bruce AP`|Bruce 接入点 Bruce AP|src/core/config.h:109|已译|
|0517|`Rickroll`|（保留原样）|src/core/config.h:112|保留：技术代号或判断不准，保留原样避免生硬中文|
|0518|`ethernet`|（保留原样）|src/core/theme.cpp:46|保留：内部标识/主题资源名/文件名，非界面文案|
|0519|`boot_img`|（保留原样）|src/core/theme.cpp:59|保留：内部标识/主题资源名/文件名，非界面文案|
|0520|`Run once`|运行一次 Run once|src/core/connect/serial_commands.cpp:103|已译|
|0521|`AirPods`|（保留原样）|src/modules/ble/ble_spam.cpp:728|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0522|`Beats X`|（保留原样）|src/modules/ble/ble_spam.cpp:735|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0523|`Regular`|常规 Regular|src/modules/ble/BLE_Suite.cpp:5001|已译|
|0524|`Pin A: `|引脚 A Pin A: |src/modules/wire/continuity.cpp:188|已译|
|0525|`Pin B: `|引脚 B Pin B: |src/modules/wire/continuity.cpp:189|已译|
|0526|`Depth: `|深度 Depth: |src/modules/wire/logic_analyzer.cpp:474|已译|
|0527|`Capture`|捕获 Capture|src/modules/wire/logic_analyzer.cpp:496|已译|
|0528|`OK res=`|响应 OK OK res=|src/modules/wire/logic_analyzer.cpp:569|已译|
|0529|`PN532: `|PN532： PN532: |src/modules/rfid/pn532ble.cpp:1432|已译|
|0530|`mailto:`|（保留原样）|src/modules/rfid/tag_o_matic.cpp:573|保留：代码/HTML/URI 片段，非界面文案|
|0531|`MFKey64`|（保留原样）|src/modules/rfid/PN532KillerTools.cpp:541|保留：技术代号或判断不准，保留原样避免生硬中文|
|0532|`Display`|显示 Display|src/modules/others/qrcode_menu.cpp:85|已译|
|0533|`ALT-GUI`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:179|保留：键盘键名/组合键，行业通用代号|
|0534|`Page Up`|上一页 Page Up|src/modules/badusb_ble/ducky_typer.cpp:331|已译|
|0535|`Zzzz...`|（保留原样）|src/modules/pwnagotchi/mood.cpp:40|保留：电子宠物表情/状态符号|
|0536|`rcs.sub`|（保留原样）|src/modules/rf/rf_scan.cpp:1051|保留：内部标识/主题资源名/文件名，非界面文案|
|0537|`raw.sub`|（保留原样）|src/modules/rf/rf_scan.cpp:1063|保留：内部标识/主题资源名/文件名，非界面文案|
|0538|`Fixed [`|固定[ Fixed [|src/modules/rf/rf_utils.cpp:598|已译|
|0539|`Discard`|丢弃 Discard|src/modules/rf/record.cpp:378|已译|
|0540|`Counter`|计数器 Counter|src/modules/rf/protocols/rf_protocol_engine.cpp:137|已译|
|0541|`Pecinin`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:201|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0542|`Monarch`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:207|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0543|`Dea_Mio`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:208|保留：技术代号或判断不准，保留原样避免生硬中文|
|0544|`Ansonic`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:226|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0545|`hormann`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:96|保留：技术代号或判断不准，保留原样避免生硬中文|
|0546|`Elplast`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:135|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0547|`Legrand`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:155|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0548|`Hollarm`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:161|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0549|`SSIDs: `|SSID 列表 SSIDs: |src/modules/wifi/sniffer.cpp:1405|已译|
|0550|`ALERT: `|警报 ALERT: |src/modules/gps/wardriving.cpp:517|已译|
|0551|`Magenta`|品红 Magenta|src/core/settingsColor.h:73|已译|
|0552|`I2S MSB`|I2S MSB 格式 I2S MSB|src/core/settings.cpp:1777|已译|
|0553|`connect`|连接 connect|src/core/theme.cpp:57|已译|
|0554|`Breathe`|呼吸 Breathe|src/core/led_control.cpp:558|已译|
|0555|`AirTag`|（保留原样）|src/modules/ble/ble_spam.cpp:726|保留：BLE 广播载荷设备名，翻译会破坏模拟真实性|
|0556|`Bruce-`|（保留原样）|src/modules/ble/ble_common.cpp:258|保留：技术代号或判断不准，保留原样避免生硬中文|
|0557|`I2C 0x`|（保留原样）|src/modules/wire/i2c_bus.cpp:186|保留：技术代号或判断不准，保留原样避免生硬中文|
|0558|`OK ch=`|通道正常 OK ch=|src/modules/wire/logic_analyzer.cpp:541|已译|
|0559|`Port: `|端口 Port: |src/modules/wire/sump_server.cpp:246|已译|
|0560|`Baud: `|波特率 Baud: |src/modules/wire/sump_server.cpp:248|已译|
|0561|`Resp: `|响应 Resp: |src/modules/rfid/pn532ble.cpp:1216|已译|
|0562|`MFC 1K`|（保留原样）|src/modules/rfid/PN532KillerTools.cpp:557|保留：技术代号或判断不准，保留原样避免生硬中文|
|0563|`Block `|块 Block |src/modules/rfid/ST25R3916.cpp:1686|已译|
|0564|`Pirata`|（保留原样）|src/modules/others/tururururu.cpp:181|保留：技术代号或判断不准，保留原样避免生硬中文|
|0565|`Remove`|移除 Remove|src/modules/others/qrcode_menu.cpp:87|已译|
|0566|`Insert`|插入 Insert|src/modules/badusb_ble/ducky_typer.cpp:333|已译|
|0567|`Escape`|退出键 Escape|src/modules/badusb_ble/ducky_typer.cpp:340|已译|
|0568|`Slide `|滑动 Slide |src/modules/badusb_ble/ducky_typer.cpp:1496|已译|
|0569|`(v__v)`|（保留原样）|src/modules/pwnagotchi/mood.cpp:14|保留：电子宠物表情/状态符号|
|0570|`Serial`|串口 Serial|src/modules/rf/protocols/rf_protocol_engine.cpp:135|已译|
|0571|`Button`|按钮 Button|src/modules/rf/protocols/rf_protocol_engine.cpp:136|已译|
|0572|`Merlin`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:206|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0573|`Simple`|简单 Simple|src/modules/rf/protocols/rf_keeloq.cpp:255|已译|
|0574|`Normal`|普通 Normal|src/modules/rf/protocols/rf_keeloq.cpp:256|已译|
|0575|`Secure`|安全 Secure|src/modules/rf/protocols/rf_keeloq.cpp:257|已译|
|0576|`Erreka`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:263|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0577|`Linear`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:221|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0578|`Clemsa`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:222|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0579|`GateTX`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:227|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0580|`Holtek`|（保留原样）|src/modules/rf/protocols/rf_encoder.cpp:228|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0581|`Kia V3`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:76|保留：技术代号或判断不准，保留原样避免生硬中文|
|0582|`Kia V4`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:77|保留：技术代号或判断不准，保留原样避免生硬中文|
|0583|`Suzuki`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:80|保留：技术代号或判断不准，保留原样避免生硬中文|
|0584|`GangQi`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:165|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0585|`Resume`|恢复 Resume|src/modules/wifi/evil_portal.cpp:342|已译|
|0586|`Deauth`|取消认证 Deauth Deauth|src/modules/wifi/wifi_atks.cpp:651|已译|
|0587|`1000ms`|1000 毫秒 1000ms|src/modules/wifi/karma_attack.cpp:2891|已译|
|0588|`2000ms`|2000 毫秒 2000ms|src/modules/wifi/karma_attack.cpp:2892|已译|
|0589|`3000ms`|3000 毫秒 3000ms|src/modules/wifi/karma_attack.cpp:2893|已译|
|0590|`length`|（保留原样）|src/modules/bjs_interpreter/dialog_js.cpp:137|保留：脚本引擎内部值/错误信息，非界面文案|
|0591|`assert`|（保留原样）|src/modules/bjs_interpreter/globals_js.cpp:315|保留：脚本引擎内部值/错误信息，非界面文案|
|0592|`< Back`|< 返回 < Back|src/modules/bjs_interpreter/interpreter.cpp:326|已译|
|0593|`Orange`|橙色 Orange|src/core/settingsColor.h:64|已译|
|0594|`Yellow`|黄色 Yellow|src/core/settingsColor.h:65|已译|
|0595|`Purple`|紫色 Purple|src/core/settingsColor.h:72|已译|
|0596|`> Back`|> 返回 > Back|src/core/sd_functions.cpp:582|已译|
|0597|`others`|（保留原样）|src/core/theme.cpp:56|保留：内部标识/主题资源名/文件名，非界面文案|
|0598|`config`|（保留原样）|src/core/theme.cpp:58|保留：内部标识/主题资源名/文件名，非界面文案|
|0599|`Reject`|拒绝 Reject|src/core/connect/serial_commands.cpp:102|已译|
|0600|`TCK: `|TCK： TCK: |src/modules/wire/jtag_scan.cpp:124|已译|
|0601|`Pins:`|引脚 Pins:|src/modules/wire/logic_analyzer.cpp:463|已译|
|0602|`Start`|开始 Start|src/modules/wire/sump_server.cpp:259|已译|
|0603|`ATS: `|（保留原样）|src/modules/rfid/ST25R3916.cpp:2026|保留：代码/HTML/URI 片段，非界面文案|
|0604|`UID: `|UID： UID: |src/modules/rfid/srix_tool.cpp:493|已译|
|0605|`GPIO `|（保留原样）|src/modules/others/ibutton.cpp:423|保留：技术代号或判断不准，保留原样避免生硬中文|
|0606|`Shift`|换档键 Shift|src/modules/badusb_ble/ducky_typer.cpp:314|已译|
|0607|`Enter`|回车 Enter|src/modules/badusb_ble/ducky_typer.cpp:338|已译|
|0608|`Space`|空格 Space|src/modules/badusb_ble/ducky_typer.cpp:342|已译|
|0609|`Pause`|暂停键 Pause|src/modules/badusb_ble/ducky_typer.cpp:347|已译|
|0610|`Use: `|使用 Use: |src/modules/rf/rf_protopirate.cpp:268|已译|
|0611|`Rossi`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:200|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0612|`Pujol`|（保留原样）|src/modules/rf/protocols/rf_keeloq.cpp:264|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0613|`Feron`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:131|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0614|`Roger`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:133|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0615|`Dooya`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:153|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0616|`Hay21`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:163|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0617|`500ms`|500 毫秒 500ms|src/modules/wifi/karma_attack.cpp:2890|已译|
|0618|`usr: `|用户 usr: |src/modules/wifi/clients.cpp:621|已译|
|0619|`Found`|已找到 Found|src/modules/gps/wardriving.cpp:175|已译|
|0620|`White`|白色 White|src/core/settingsColor.h:61|已译|
|0621|`RX = `|（保留原样）|src/core/settings.cpp:1610|保留：技术代号或判断不准，保留原样避免生硬中文|
|0622|`BCLK=`|（保留原样）|src/core/settings.cpp:1705|保留：技术代号或判断不准，保留原样避免生硬中文|
|0623|`admin`|管理员 admin|src/core/config.h:72|已译|
|0624|`files`|文件 files|src/core/theme.cpp:51|已译|
|0625|`clock`|时钟 clock|src/core/theme.cpp:55|已译|
|0626|`Chase`|追逐 Chase|src/core/led_control.cpp:580|已译|
|0627|`Disco`|迪斯科 Disco|src/core/led_control.cpp:608|已译|
|0628|`Retry`|重试 Retry|src/core/wifi/wifi_common.cpp:66|已译|
|0629|`GPS (`|GPS（ GPS (|src/core/menu_items/GpsMenu.cpp:19|已译|
|0630|` bps`|比特每秒  bps|src/modules/wire/uart_terminal.cpp:51|已译|
|0631|`Text`|文本 Text|src/modules/rfid/tag_o_matic.cpp:535|已译|
|0632|`tel:`|（保留原样）|src/modules/rfid/tag_o_matic.cpp:572|保留：代码/HTML/URI 片段，非界面文案|
|0633|`pr3y`|（保留原样）|src/modules/others/tururururu.cpp:182|保留：技术代号或判断不准，保留原样避免生硬中文|
|0634|`r3ck`|（保留原样）|src/modules/others/tururururu.cpp:184|保留：技术代号或判断不准，保留原样避免生硬中文|
|0635|`Ctrl`|控制键 Ctrl|src/modules/badusb_ble/ducky_typer.cpp:313|已译|
|0636|`Home`|主页键 Home|src/modules/badusb_ble/ducky_typer.cpp:329|已译|
|0637|`KP *`|小键盘 * KP *|src/modules/badusb_ble/ducky_typer.cpp:380|已译|
|0638|`KP -`|小键盘 - KP -|src/modules/badusb_ble/ducky_typer.cpp:381|已译|
|0639|`KP +`|小键盘 + KP +|src/modules/badusb_ble/ducky_typer.cpp:382|已译|
|0640|`KP 0`|小键盘 0 KP 0|src/modules/badusb_ble/ducky_typer.cpp:384|已译|
|0641|`KP 1`|小键盘 1 KP 1|src/modules/badusb_ble/ducky_typer.cpp:385|已译|
|0642|`KP 2`|小键盘 2 KP 2|src/modules/badusb_ble/ducky_typer.cpp:386|已译|
|0643|`KP 3`|小键盘 3 KP 3|src/modules/badusb_ble/ducky_typer.cpp:387|已译|
|0644|`KP 4`|小键盘 4 KP 4|src/modules/badusb_ble/ducky_typer.cpp:388|已译|
|0645|`KP 5`|小键盘 5 KP 5|src/modules/badusb_ble/ducky_typer.cpp:389|已译|
|0646|`KP 6`|小键盘 6 KP 6|src/modules/badusb_ble/ducky_typer.cpp:390|已译|
|0647|`KP 7`|小键盘 7 KP 7|src/modules/badusb_ble/ducky_typer.cpp:391|已译|
|0648|`KP 8`|小键盘 8 KP 8|src/modules/badusb_ble/ducky_typer.cpp:392|已译|
|0649|`KP 9`|小键盘 9 KP 9|src/modules/badusb_ble/ducky_typer.cpp:393|已译|
|0650|`KP .`|小键盘 . KP .|src/modules/badusb_ble/ducky_typer.cpp:394|已译|
|0651|`Seed`|种子 Seed|src/modules/rf/protocols/rf_protocol_engine.cpp:138|已译|
|0652|`Bett`|（保留原样）|src/modules/rf/protocols/rf_registry_ext.cpp:129|保留：射频协议/遥控型号代号，保留原标识便于识别|
|0653|`AP: `|接入点 AP: AP: |src/modules/wifi/evil_portal.cpp:431|已译|
|0654|`<li>`|（保留原样）|src/modules/wifi/evil_portal.cpp:675|保留：代码/HTML/URI 片段，非界面文案|
|0655|`Grid`|网格 Grid|src/core/settings.cpp:341|已译|
|0656|`Copy`|复制 Copy|src/core/sd_functions.cpp:730|已译|
|0657|`wifi`|（保留原样）|src/core/theme.cpp:44|保留：内部标识/主题资源名/文件名，非界面文案|
|0658|`rfid`|（保留原样）|src/core/theme.cpp:48|保留：内部标识/主题资源名/文件名，非界面文案|
|0659|`lora`|（保留原样）|src/core/theme.cpp:61|保留：内部标识/主题资源名/文件名，非界面文案|
|0660|`wire`|（保留原样）|src/core/theme.cpp:62|保留：内部标识/主题资源名/文件名，非界面文案|
|0661|`Cyan`|青色 Cyan|src/core/led_control.cpp:403|已译|
|0662|`Pink`|粉色 Pink|src/core/led_control.cpp:406|已译|
|0663|`Fire`|火焰 Fire|src/core/led_control.cpp:615|已译|
|0664|`Net`|网络 Net|src/modules/rfid/PN532KillerTools.cpp:400|已译|
|0665|`Alt`|Alt 键 Alt|src/modules/badusb_ble/ducky_typer.cpp:315|已译|
|0666|`End`|End 键 End|src/modules/badusb_ble/ducky_typer.cpp:330|已译|
|0667|`Tab`|Tab 键 Tab|src/modules/badusb_ble/ducky_typer.cpp:339|已译|
|0668|`Fix`|固定 Fix|src/modules/rf/protocols/rf_protocol_engine.cpp:140|已译|
|0669|`Hop`|跳频 Hop|src/modules/rf/protocols/rf_protocol_engine.cpp:141|已译|
|0670|`10s`|10 秒 10s|src/core/settings.cpp:258|已译|
|0671|`20s`|20 秒 20s|src/core/settings.cpp:259|已译|
|0672|`30s`|30 秒 30s|src/core/settings.cpp:260|已译|
|0673|`60s`|60 秒 60s|src/core/settings.cpp:261|已译|
|0674|`ble`|（保留原样）|src/core/theme.cpp:45|保留：内部标识/主题资源名/文件名，非界面文案|
|0675|`gps`|（保留原样）|src/core/theme.cpp:52|保留：内部标识/主题资源名/文件名，非界面文案|
|0676|`nrf`|（保留原样）|src/core/theme.cpp:53|保留：内部标识/主题资源名/文件名，非界面文案|
|0677|`pa:`|（保留原样）|src/core/wifi/webInterface.cpp:129|保留：内部标识/主题资源名/文件名，非界面文案|
|0678|`url`|（保留原样）|src/core/serial_commands/rfid_commands.cpp:154|保留：内部标识/主题资源名/文件名，非界面文案|
|0679|`nec`|（保留原样）|src/core/serial_commands/ir_commands.cpp:175|保留：内部标识/主题资源名/文件名，非界面文案|
|0680|`0x`|（保留原样）|src/modules/wire/i2c_bus.cpp:211|保留：十六进制/协议标识|
|0681|`Ch`|通道 Ch|src/modules/wire/logic_analyzer.cpp:317|已译|
|0682|`UP`|上 UP|src/modules/badusb_ble/ducky_typer.cpp:238|已译|
|0683|`F1`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:252|保留：键盘键名/组合键，行业通用代号|
|0684|`F2`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:253|保留：键盘键名/组合键，行业通用代号|
|0685|`F3`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:254|保留：键盘键名/组合键，行业通用代号|
|0686|`F4`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:255|保留：键盘键名/组合键，行业通用代号|
|0687|`F5`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:256|保留：键盘键名/组合键，行业通用代号|
|0688|`F6`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:257|保留：键盘键名/组合键，行业通用代号|
|0689|`F7`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:258|保留：键盘键名/组合键，行业通用代号|
|0690|`F8`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:259|保留：键盘键名/组合键，行业通用代号|
|0691|`F9`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:260|保留：键盘键名/组合键，行业通用代号|
|0692|`FN`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:277|保留：键盘键名/组合键，行业通用代号|
|0693|`Fn`|（保留原样）|src/modules/badusb_ble/ducky_typer.cpp:321|保留：键盘键名/组合键，行业通用代号|
|0694|`tx`|（保留原样）|src/modules/rf/rf_bruteforce.cpp:51|保留：单字符代号/单位，无独立中文语义|
|0695|`TE`|（保留原样）|src/modules/rf/protocols/rf_protocol_engine.cpp:139|保留：单字符代号/单位，无独立中文语义|
|0696|`VW`|（保留原样）|src/modules/rf/protocols/rf_registry.cpp:88|保留：单字符代号/单位，无独立中文语义|
|0697|`TV`|电视 TV|src/modules/ir/ir_read.cpp:96|已译|
|0698|`AC`|空调 AC|src/modules/ir/ir_read.cpp:102|已译|
|0699|`AM`|上午 AM|src/core/settings.cpp:998|已译|
|0700|`PM`|下午 PM|src/core/settings.cpp:999|已译|
|0701|`rf`|（保留原样）|src/core/theme.cpp:47|保留：内部标识/主题资源名/文件名，非界面文案|
|0702|`fm`|（保留原样）|src/core/theme.cpp:49|保留：内部标识/主题资源名/文件名，非界面文案|
|0703|`ir`|（保留原样）|src/core/theme.cpp:50|保留：内部标识/主题资源名/文件名，非界面文案|
|0704|`B`|（保留原样）|src/core/sd_functions.cpp:931|保留：内部标识/主题资源名/文件名，非界面文案|