---
permalink: vault/09-projects/adv-msp/07-说明书/第四篇-第一套固件-Flipper移植版
title: 第四篇 第一套固件——Flipper 移植版 v2.0.0
type: note
---

# 第四篇 第一套固件——Flipper 移植版 v2.0.0

> **开篇必读的诚实声明**：本篇描述的是 ElicoftZ / Flipper-Zero-meets-M5Stack-Cardputer 项目在 Cardputer-ADV 上的移植固件 v2.0.0（冻结产物 `Dolphin-U219-CardputerADV-ZH-v2.0.0-full-8MB.bin`，SHA256 `10d43b9…b528b7ba`，3,300,368 B）【实测：SHA256 与大小，来源：FACTBASE-固件篇 §0；043 冻结令】。
>
> 但它的验收状态是 **flash=false、functional=false——未刷机、未做真机功能回归**。本篇里所有"点哪里、会看到什么、报什么错"都是从当前源码工作树里读出来的事实，**不是我在真机上按过键的结果**。源码树与冻结二进制的字节级同一性也尚未证实（工作树 git HEAD `728a19e4`，有未提交改动）【尚未确认，GAP-06】。请全程带着这层分寸阅读。
>
> 证据档位沿用全书四档：【已验证】/【源码确认·未实机验证】/【根据官方资料推断】/【尚未确认】。

---

## 第八章 固件介绍与它的设计血统

### 本章要回答的问题

- 这套固件从哪来？它和"Flipper Zero"是什么关系？
- 它在本机上的"身份"是什么——为什么叫移植版？
- 我能不能把它当成官方 Flipper Zero 固件来用？

### 学习目标

读完本章，你能说清这套固件的设计来源、冻结产物身份，以及"源码树 ≠ 冻结二进制 ≠ 真机已验证"这三个层次的区别。

### 8.1 血统：把 Flipper Zero 的体验搬进 Cardputer

Flipper Zero 是一款广受欢迎的便携式多协议无线电工具，拥有成熟的文件管理、场景（scene）式界面与庞大的应用生态【根据官方资料推断，来源：Flipper Devices 官方仓库 https://github.com/flipperdevices/flipperzero-firmware，图像篇 A19】。本项目使用的 v2.0.0 固件，来源于 ElicoftZ / Flipper-Zero-meets-M5Stack-Cardputer 这一移植项目，把 Flipper 的软件框架搬到了 Cardputer-ADV 的 ESP32-S3 硬件上【日志+源码确认，来源：FACTBASE-固件篇 §0；全书契约 §1.3；项目内 037/038/041/042/043 报告】。

【图：Flipper Zero Firmware 官方仓库页面｜Flipper Devices｜https://github.com/flipperdevices/flipperzero-firmware｜设计血统的源头，对应本章 8.1｜授权状态：未获取书面授权，仅标注来源与出处】

一个最关键的理解：**它是移植版，不是官方原版**。移植意味着界面框架和交互范式来自 Flipper，但底层硬件适配（引脚、驱动、显示屏尺寸）是为 Cardputer-ADV 重做的。因此本书反复提醒：不要把 Flipper Zero 原版或者其他设备上的功能，想当然地套到这台机器上。

### 8.2 三个层次，别叠成一层

请在心里把三件事分开【实测+尚未确认，来源：FACTBASE-固件篇 §0】：

1. **冻结产物**：`Dolphin-U219-CardputerADV-ZH-v2.0.0-full-8MB.bin`，有明确的 SHA256 与大小，这是【实测】的事实。
2. **当前源码树**：`/opt/data/cache/scratch/dolphin_real`，git HEAD `728a19e4`，有未提交改动。下面所有的菜单、功能、双语逻辑，都是"这棵源码树的事实"。
3. **真机运行状态**：未刷入、未验证。`flash=false`、`functional=false`【日志，GAP-01】。

"我读了源码，知道菜单里有一项 `Sub-GHz`"——这是第 2 层；"我刷进机器，点了它，看到了读卡界面"——那才是第 3 层。本书诚实地停在第 2 层，并把这一事实写进每一章。

### 8.3 数据保存在哪里：SD 卡上的 /ext/ 路径

Flipper 生态习惯把配置、资源包、录制文件放在 microSD 卡的 `/ext/` 目录下，而不是塞进固件。在这套移植版的源码里，能直接读到两个这样的路径：`/ext/subghz/assets/dangerous_settings`（危险频段开关文件，见 11.1）与 `/ext/infrared/assets/tv.ir`（红外通用遥控资源库，见 11.2）【源码确认，来源：FACTBASE-固件篇 §3、§4；subghz_dangerous_freq.c:9-30；infrared_scene_universal_common.c:194】。

这两个路径有一个共同点：**它们在 SD 卡上，不在固件二进制里**。由此可以推出一条很实用的排查原则——当某个功能报"文件找不到"时，先怀疑 SD 卡内容（是否格式化正确、资源包是否拷入、路径大小写是否一致），而不是急着怀疑固件损坏。第三篇第七章提到的真机问题 `No databases found on SD card`，正是 sdcard.zip 的 1200 个文件没有拷进 SD 卡导致的，拷入即可消除，无需改固件【已定位（问题定位）+源码确认，来源：030_真机烧录验收报告.md:61-65】。

但这里同样要划清证据边界：以上只是**源码层面的路径事实**与一个历史真机案例；本项目没有在 v2.0.0 上逐一核对 SD 卡目录结构，也没有验证上述两个路径在读卡器里是否真的被找到【尚未确认】。另外，SD 卡本身在这一设备上是有真机识别记录的，方向键高亮切换也在真机上验过【实测（有限），来源：030_真机烧录验收报告.md:17,142】——但这两条窄结论绝不能外推成"所有 SD 资源读取都已验证"。

### 8.4 章末小结与延伸阅读

本章确立了 Flipper 移植版的来源与证据层次。它的最大特色是"全局双语"——一套覆盖所有界面文本的中文显示机制，这正是下一章的主题。

**延伸阅读**：Flipper Devices 官方固件仓库 https://github.com/flipperdevices/flipperzero-firmware；项目内 FACTBASE-固件篇.md §0；038_编译报告（v2.0.0）。

---

## 第九章 主界面与全局双语机制：en（中文）是怎么拼出来的

### 本章要回答的问题

- 菜单上的 `Infrared（红外）` 这种写法是怎么来的？为什么有的项只有英文？
- "Marquee 滚动"是什么？它解决了什么问题？
- 这套双语机制是逐个菜单改字符串，还是一次覆盖全局？

### 学习目标

读完本章，你能解释 `zh_lookup()` 的整串精确匹配、`"%s（%s）"` 拼接、超长退回英文、以及 Marquee 横向滚动的完整链路，并知道哪些环节真机未验。

### 9.1 直觉：给每个标签套一层"翻译贴纸"

设想有一本厚厚的英汉词典，程序每次往屏幕上画任何一段文字前，都先拿这段文字去查词典：查得到，就把它改写成"英文（中文）"；查不到，就原样显示英文。这就是 Flipper 移植版双语机制的核心比喻——**它不是把每个模块的字符串逐个改成中文，而是在最底层的文字绘制函数上加了一层统一"翻译贴纸"**【源码确认，来源：FACTBASE-固件篇 §1.4；components/gui/zh_dict.c:1357-1388；components/gui/canvas.c:264-275,288-309】。

### 9.2 整串精确匹配：命中才翻译，不命中就英文

具体机制如下【以下均为【源码确认·未实机验证】，来源：FACTBASE-固件篇 §1.4，components/gui/zh_dict.c:1357-1388、canvas.c:264-275,288-309，menu.c:48/54/60、submenu.c:107/165/173】：

- `zh_lookup_bilingual()` 对词条表 `zh_table[]` 做**整串 `strcmp` 精确匹配**（大小写敏感）。命中就按 `"%s（%s）"` 输出——英文在前，全角中文括号包住中文，于是得到 `Infrared（红外）` 这样的显示。
- 超过 320 字节时兜底退回英文，防止超长文本撑破布局。
- `zh_lookup()` 走同一条路径；所有的 `canvas_draw_str` / `canvas_draw_str_aligned` 在绘制前都先过一遍 `zh_lookup(str)`。
- 菜单项标签经由 `menu.c`、`submenu.c` 的绘制函数，因此这层机制**全局覆盖内部页面、状态栏和扩展应用**，不需要逐模块改字符串。
- 左对齐且命中后文字过宽时，调用 `canvas_marquee_try()` 做横向滚动——这就是 Marquee（跑马灯）滚动。

词条表规模：037 词条表共 1364 条；042 报告记录修正过 27 条嵌套双括号瑕疵（文档字段，不影响运行时绘制）【日志，来源：FACTBASE-固件篇 §1.4；037/042】。

### 9.3 关键细节：为什么有些菜单项"没翻译"

这套机制的软肋恰恰在于"精确匹配"：只要英文原名与词条表里的字符串差一个字符、差一个大小写，就匹配不上，界面就只显示英文。例如字典里是 `SubGhz`，而真实菜单项是 `Sub-GHz`，两者不同，于是 `Sub-GHz` 不命中、显示英文；字典里是 `Wifi`，菜单项是 `WiFi`，也不命中【源码确认，来源：FACTBASE-固件篇 §1.1 注、GAP-03】。

这不是 bug，而是"整串精确匹配"的必然结果。它给我们一个重要的阅读方法：**看到某项只显示英文，不要以为"没做汉化"，很可能是字符串没对上字典**。这正是 GAP-03 列出的 7 个未命中顶层标签的成因。

【尚未确认】的部分必须写明：Marquee 滚动是否平滑、长中文会不会被截断、真机上命中表现是否如源码推导——这些都没有真机截图或录屏验证，属于 GAP-11【来源：FACTBASE-固件篇 §1.4、GAP-11】。

### 9.4 工作示例：命中与未命中的对照

把上面这套"整串精确匹配"的规则套到第十章的菜单表上，命中与未命中的分界就变得很直观【源码确认，来源：FACTBASE-固件篇 §1.1、GAP-03；zh_dict.c】：

| 菜单里的英文原名 | 字典里的候选串 | 结果 | 界面显示（推导） |
|---|---|---|---|
| `Infrared` | `Infrared=红外` | 命中 | Infrared（红外） |
| `Clock` | `Clock=时钟` | 命中 | Clock（时钟） |
| `Sub-GHz` | 只有 `SubGhz` | **未命中** | 仅显示 Sub-GHz |
| `125 kHz RFID` | 只有 `LF RFID` | **未命中** | 仅显示 125 kHz RFID |
| `NFC` | 字典为小写 `nfc` | **未命中** | 仅显示 NFC |
| `WiFi` | 字典为 `Wifi` | **未命中** | 仅显示 WiFi |
| `Bad USB` | 字典为 `BadUsb` | **未命中** | 仅显示 Bad USB |

看懂这张表，就理解了为什么第十章里有的项目显示双语、有的只剩英文：差别不在"有没有做汉化"，而在"字符串有没有和词条表逐字符对齐"。大小写、连字符、空格——任何一处不同都会让精确匹配失败【源码确认】。也正因如此，042 报告记录的"27 条嵌套双括号瑕疵"修的是文档字段，并不改变运行时绘制逻辑【日志】。

### 9.5 知识卡片、章末小结与延伸阅读

**知识卡片——双语机制链路**

`menu/submenu 标签` → `canvas 绘制函数` → `zh_lookup(整串 strcmp)` → 命中：`"%s（%s）"` 拼接 + 过宽时 Marquee 滚动；未命中：原样英文；超 320 字节：退回英文。覆盖：内部页/状态栏/扩展应用全局。真机观感：【尚未确认】。

**章末小结**：双语机制解释了"en（中文）拼接"与"Marquee 滚动"的来源，也预告了下一章菜单表里"命中/未命中"列的来历。正是这套机制，让顶层 12 项里有的显示双语、有的只剩英文。

**延伸阅读**：components/gui/zh_dict.c、canvas.c（项目源码）；项目内 037 词条表、042 报告。

---

## 第十章 菜单结构：顶层 12 + Apps 22 + Settings 8（中英对照）

### 本章要回答的问题

- 这套固件的主菜单到底有几项？是怎么分组的？
- `Apps` 二级里的 22 项都是什么？哪些有中文？
- `Settings` 二级的 8 项是什么？

### 学习目标

读完你能准确复述三层菜单的数量与内容，并理解"命中字典→显示双语；未命中→显示英文"的规律。

### 10.1 顶层主菜单：12 项（10 个 App + 2 个容器）

主菜单由 `loader_menu_build_menu()` 组装：`Apps` 容器 + `FLIPPER_APPS` + `FLIPPER_EXTERNAL_APPS` + `Settings` 容器【源码确认，来源：FACTBASE-固件篇 §1.1；applications.c:93,171；loader_menu.c:141-171；loader.h:9】。中文显示名按上一章的 `zh_lookup()` 精确匹配推导【源码确认】。

| # | 英文原名（源码精确串） | 双语显示（推导） | appid / path | 用途 |
|---|---|---|---|---|
| 1 | `Apps` | Apps（应用） | LOADER_APPLICATIONS_NAME | 插件容器，二级 22 项 |
| 2 | `Sub-GHz` | **未命中，仅英文** | subghz | CC1101 Sub-GHz 收发（第十一章） |
| 3 | `125 kHz RFID` | **未命中，仅英文** | lfrfid | 125kHz 低频 RFID（第十一章） |
| 4 | `NFC` | **未命中，仅英文** | nfc | NFC 读/写/模拟，PN532 后端（第十二章） |
| 5 | `Infrared` | Infrared（红外） | infrared | 红外遥控/学习（第十一章） |
| 6 | `Recorder` | Recorder（录制器） | recorder | 录音/录制类插件 |
| 7 | `NRF 2.4GHz` | **未命中，仅英文** | nrf24 | 2.4GHz nRF24L01+（第十一章） |
| 8 | `WiFi` | **未命中，仅英文** | wlan | ESP32-S3 Wi-Fi（第十一章） |
| 9 | `Bluetooth` | Bluetooth（蓝牙） | ble_spam | BLE Spam/Walk（第十一章） |
| 10 | `Bad USB` | **未命中，仅英文** | bad_usb | BadUSB HID 脚本 |
| 11 | `Clock` | Clock（时钟） | clock | 时钟/闹钟 |
| 12 | `Settings` | Settings（设置） | 容器 | 设置容器，二级 8 项 |

> 注：`FLIPPER_APPS` 只含 `subghz` 一项，其余无线电模块都是 `MENUEXTERNAL` 外部应用——这是移植版的真实分组，**不是官方 Flipper 原版菜单顺序**【源码确认，来源：FACTBASE-固件篇 §1.1 注，applications.c:171-182】。

### 10.2 `Apps` 二级：22 项（6 命中 / 16 未命中）

来源【源码确认】：applications.c:184-209；loader_applications.c:191-198（submenu header = "Applications"）。"命中"指在 zh_dict 中精确整串命中【来源：FACTBASE-固件篇 §1.2；GAP-13】。

| 英文原名 | 显示（命中则双语） | 用途 | 英文原名 | 显示 | 用途 |
|---|---|---|---|---|---|
| Tamagotchi | 拓麻歌子 | 电子宠物 | Authenticator | 未命中 | TOTP 口令 |
| Pong | Pong（乓） | 乒乓游戏 | Game 15 | 未命中 | 数字华容道 |
| FindMy Flipper | 查找我的设备 | 寻找设备 | Snake 2.0 | 未命中 | 贪吃蛇 |
| Weather Station | 气象站 | 气象站接收 | Blackjack | 未命中 | 21 点 |
| QRCode | 二维码 | 二维码生成 | Blackjack Split | 未命中 | 分牌 21 点 |
| Slots | 未命中 | 老虎机 | Texas Holdem | 未命中 | 德州扑克 |
| nRF24 Jammer | 2.4G 干扰 | 2.4G 干扰 | Asteroids | 未命中 | 小行星游戏 |
| XRemote | 未命中 | 通用遥控 | [GPIO] RGB LED | 未命中 | GPIO RGB LED |
| Key Copier | 未命中 | 钥匙复制 | ProtoPirate | 未命中 | 协议分析（RF） |
| Tetris | 未命中 | 俄罗斯方块 | DOOM | 未命中 | DOOM 游戏 |
| ZeroFIDO | 未命中 | FIDO2 认证 | Dice D&D | 未命中 | 骰子 |

注：22 项全查，6 命中 / 16 未命中，译名质量与真机显示未逐条核对（GAP-13）【源码确认·未实机验证】。

### 10.3 `Settings` 二级：8 项

来源【源码确认】：applications.c:153-169；loader_menu.c:178-190。

- **内部设置（4 项）**：`Power`（电源）、`Storage`（存储）、`Module Pins`（模块引脚）、`Sound & Display`（声音与显示）。
- **外部设置（4 项，通过 path 启动）**：`About`（关于）、`Bluetooth`（蓝牙，bt_settings）、`Animation Customize`（动画定制）、`Passport`（护照）。

四项英文原名在 zh_dict 中精确命中（例 `Power=电源`），但**真机显示未验证**【源码确认+尚未确认，来源：FACTBASE-固件篇 §1.3】。

【图：Elicoft / 小海豚 Flipper 移植固件菜单真机照片｜项目本地真机照片（非下载）｜见 FACTBASE-资料图片篇 §5 本地截图登记 #2｜屏幕可见 "Flipper Zero / ESP32 Port / M5Stack Cardputer-ADV / FW: 1.16 - Elicoft"，对应本章 10.1｜版本提示：这是 1.16，不是 v1.0.0/v1.1.0；未确认版本归属，不作新版固件截图使用】

### 10.4 知识卡片、章末小结与延伸阅读

**知识卡片——菜单数量**：顶层 12（10 App + Apps 容器 + Settings 容器）；Apps 二级 22（6 命中）；Settings 二级 8；可独立启动 App 合计 32（10+22）。全部【源码确认·未实机验证】。

**章末小结**：三层菜单的全貌搭建完成。下一章进入最实用的部分——逐个功能模块的用途、硬件需求、操作步骤、报错与排查。请记住：那些"操作步骤"是源码路径的还原，真机未跑过。

**延伸阅读**：generated/applications.c、components/loader/loader_menu.c（项目源码）；项目内 037 词条表。

---

## 第十一章 逐个功能模块：用途、硬件、操作、报错与排查

### 本章要回答的问题

- 每个无线电功能需要什么硬件？在主菜单里走哪条路径？
- 常见报错是什么含义？遇到"xxx Not Available"该怎么想？
- 哪些功能在这台设备上有硬件基础，哪些需要外接模块？

### 学习目标

读完你能按"用途→硬件→操作→正常现象→报错→排查→案例"的框架，逐模块说清 Flipper 移植版的主要功能，并始终区分"源码路径"与"真机结果"。

### 11.0 阅读约定

以下每个模块的"操作步骤"都是**源码里还原出的菜单路径**，标【源码确认·未实机验证】；"正常现象/报错"是源码里的字符串或逻辑推导，同样未真机截图核对（GAP-11）【来源：FACTBASE-固件篇 §4】。带 ⚠ 的模块表示需要额外硬件或存在已知限制。

### 11.1 Sub-GHz（CC1101，主菜单第 2 项）

- **用途**：Sub-GHz 读/录/发/干扰/频谱分析【源码确认，来源：FACTBASE-固件篇 §3】。
- **所需硬件**：U219 板载 CC1101（CS5/GDO0 15/SW0 13，SPI3）【源码确认】。
- **操作路径**：主菜单 → `Sub-GHz` → `Read` / `Read RAW` / `Playlist` / `Jammer` / `Bruteforce` / `Saved` / `Add Manually` / `Add Manually [Advanced]` / `Frequency Analyzer` / `Radio Settings`【源码确认，来源：subghz_scene_start.c:18-69】。
- **正常现象（推导）**：进入后可见上述子项；频率表覆盖 300–348/387–464/779–928MHz，默认 433.92MHz【源码确认·未实机验证，来源：subghz_setting.c:16-85】。
- **常见报错/限制**：所谓"危险频段"开关来自读 SD 卡 `/ext/subghz/assets/dangerous_settings` 里的 `yes_i_want_to_destroy_my_flipper` 后调用 `set_dangerous_frequency()`；实际生效与频段合规均未验【源码确认·未实机验证，GAP-09，来源：subghz_dangerous_freq.c:9-30】。
- **故障排查思路**：先确认收到的是 `CC1101 not found` 一类硬件探测失败还是参数问题——但需说明，Flipper 线的具体报错字符串本书未逐项枚举；项目真机记录为 `CC1101 / SubGHz 433：未真机收发`（L0）【尚未确认】。
- **案例**：本书**不能**给出"已成功复制某遥控器"的案例，因为项目没有真机收发验证。可给出的真机案例是反面：SD 卡缺资源时的 `No databases found on SD card`（见 11.3）【已定位】。

### 11.2 Infrared（红外，主菜单第 5 项）

- **用途**：红外遥控、学习新遥控、通用遥控库【源码确认】。
- **所需硬件**：外接 U002（TX G2/RX G1）或板载 LED（TX G44）——详见第三篇第七章，两者不可混用【源码确认·未实机验证】。
- **操作路径**：主菜单 → `Infrared` → `Universal Remotes` / `Learn New Remote` / `Saved Remotes` / `GPIO Settings`；debug 开启另有 `Learn New Remote RAW`、`Debug RX`【源码确认，来源：infrared_scene_start.c:22-59】。
- **常见报错**：`No databases found on SD card`——源码定位到读 `/ext/infrared/assets/tv.ir` 失败；原因是 sdcard.zip 的 1200 个文件未拷入 SD 卡，**拷入即可消除，无需改固件**【已定位+源码确认，来源：030_真机烧录验收报告.md:61-65；infrared_scene_universal_common.c:194】。
- **协议**：编码/解码 NEC、RC5/RC6、Samsung、SIRC、Kaseikyo、Pioneer、RCA【源码确认·未实机验证，来源：lib/infrared/encoder_decoder/*】。
- **案例**：这是全书少数"真机见过并查清成因"的问题——它属于资源缺失，不是硬件故障【已定位】。

【图：Infrared 通用遥控菜单真机照片｜项目本地真机照片（非下载）｜见 FACTBASE-资料图片篇 §5 本地截图登记 #8｜屏幕标题 "Universal Remotes"，菜单 Learn New Remote / Saved Remotes / GPIO 设置，对应本章 11.2｜版本提示：版本未知，不作新版固件截图使用】

### 11.3 WiFi（主菜单第 8 项）

- **用途**：ESP32-S3 原生 Wi-Fi（**非 CC1101**）——连接、握手抓包、Deauth、Sniffer、Evil Portal 等【源码确认，来源：FACTBASE-固件篇 §3；wlan_app/scenes/scene_main.c:34-70】。
- **所需硬件**：ESP32-S3 内置 Wi-Fi，无需 U219【源码确认】。
- **操作路径**：未连接时 → `Select Wifi`；已连接时 → `<SSID> Attack` + `Switch Wifi` + `Disconnect`；进而 `Capture Handshake` / `Deauth` / `Sniffer` / `Packet Capture` / `SSID Spam`【源码确认，来源：scene_main.c:34-70】。
- **常见报错**：`WiFi Unavailable`——该字符串在 zh_dict.c:713 命中，会双语显示，但未实机验【源码确认·未实机验证】。
- **故障排查**：项目真机记录过"KARMA/Wi-Fi 攻击页随机重启，根因未定位，待 CP2102 抓复位码"【尚未确认，来源：我的设备清单.md:72；未确认项 U-16】。这是真实存在的未解问题，本书不掩盖。
- **边界提醒**：此类功能仅可用于自有/授权设备，详见附录法律安全章【根据官方资料推断】。

### 11.4 Bluetooth（BLE，主菜单第 9 项）

- **用途**：BLE Spam / Walk / 服务与特征枚举【源码确认，来源：FACTBASE-固件篇 §3；ble_spam scenes】。
- **所需硬件**：ESP32-S3 内置 BLE，无需 U219【源码确认】。
- **操作**：`attack_names[]`（含 SwiftPair 等）与 Walk 服务/特征枚举，入口在 `ble_spam` 子模块【源码确认，来源：scene_spam_menu.c:3-26、scene_running.c:16】。
- **证据**：全部【源码确认·未实机验证】；无真机截图。

### 11.5 NFC（主菜单第 4 项）——详见第十二章的专章澄清

此处只提示：该项的**读卡后端是 PN532，并可切换 ChameleonUltra over BLE**，不是板载 ST25R3916；且其 app 可用时出现 `NFC Not Available`【源码确认·未实机验证，来源：FACTBASE-固件篇 §3、§4；nfc_app.c:466；zh_dict.c:565】。这是本篇最容易误导读者的一项，第十二章专门展开。

### 11.6 125 kHz RFID（主菜单第 3 项）⚠

- **用途**：125kHz 低频 RFID 读/写/模拟【源码确认】。
- **所需硬件**：⚠ 需要 125kHz RFID 硬件；U219 板载的是 13.56MHz 的 ST25R3916，不是 125kHz【根据官方资料推断+源码确认】。
- **协议**：EM4100(32/16)、Electra、H10301、Idteck、Indala26/224、FDX-A/B、HID Generic/Ex、Viking、Jablotron、Paradox、Keri、NexWatch、GProxII、Noralsy【源码确认·未实机验证，来源：lfrfid_protocols.c:1-42】。
- **报错**：`RFID Unavailable`（zh_dict.c:571 命中，双语显示，未实机验）【源码确认·未实机验证】。

### 11.7 NRF 2.4GHz（主菜单第 7 项）⚠

- **用途**：2.4GHz nRF24L01+ 频谱/干扰/MouseJacker【源码确认】。
- **所需硬件**：⚠ 需要外接 nRF24L01+ 模块；本机 U219 不含该芯片【根据官方资料推断+源码确认】。
- **操作路径**：主菜单 → `NRF 2.4GHz` → `Spectrum Analyzer` / `Jammer` / `MouseJacker`【源码确认，来源：nrf24/scenes/scene_menu.c:17-30】。
- **报错**：`NRF24 Not Available`、`NRF24 not found`（后者在 zh_dict.c:944 之说见 FACTBASE §4 提示；前者已列 GAP-03 未命中场景）【源码确认·未实机验证】。

### 11.8 GPIO 与 Bad USB

- **GPIO**：手动引脚控制**已移植**；但源码注释明确 "USB-UART bridge is not ported to ESP32 yet"——即 USB 转串口桥功能**缺失**，这是已知功能缺口 GAP-08【源码确认，来源：applications/main/gpio/application.fam】。请勿把它当成"GPIO 全部功能可用"。
- **Bad USB**：BadUSB HID 键盘脚本，appid `bad_usb`；字典里是 `BadUsb`，与 `Bad USB` 不同故未命中、仅显英文【源码确认·未实机验证，GAP-03】。

### 11.9 Recorder / Clock / Apps 容器

- `Recorder`（录制器）、`Clock`（时钟/闹钟）与 `Apps` 容器下的 22 个插件（游戏、工具、ProtoPirate 协议分析等）均为源码确认存在，**全部未实机验证**【源码确认·未实机验证；GAP-01】。不逐项展开，数量与命中情况见第十章。

### 11.10 如果读者想自己验证：一份不越界的清单

本书反复强调 `functional_verified = false`，但"未由项目验收"不等于"读者不能自己试"。如果你打算在自有设备上验证这些功能，建议按下面的顺序做，并且每一步都只把观察到的现象记成"我这台机器上看到 X"，而不是"该固件支持 X"【根据官方资料推断，以下为本书方法论，不是项目实测结论】：

1. **先验版本**：进入固件的版本/关于页面，记录完整版本号与日期。本地真机照片没有一张能确认 v1.0.0/v1.1.0，版本不明一切免谈（见 13.2）。
2. **再验硬件**：确认 U219 扣稳、SD 卡已格式化且资源包拷入、红外的外接 U002 与内部 LED 接法分清（第三篇第七章）。
3. **从只读功能开始**：先试不发射的功能——读卡、频谱观察、RSSI 显示、录制。发射类功能（Jammer、Bruteforce、SSID Spam 等）只在自有设备与合规频段上做。
4. **记录报错原文**：如 `NFC Not Available`、`No databases found on SD card`，先按"硬件/驱动/配置/协议/信号源/环境"六类归因（见第九篇），再决定是否换线、换卡、改配置。
5. **区分现象与结论**：看到界面出现某菜单项，只能写"源码确认、本机可见"；看到读卡成功，才写"本机实测读出某卡 UID"，并注明卡类型与环境。

这份清单的价值在于：它让你在不虚构任何结论的前提下，仍然能真正动手探索。本书能给的边界是"源码事实 + 证据档位"，剩下的真机结果，需要你自己在合法合规的前提下补上【根据官方资料推断】。

### 11.11 章末小结与延伸阅读

本章按统一框架走查了主要功能模块。一个贯穿始终的教训是：**"菜单里有"和"硬件支持"和"真机能跑"是三件事**——125kHz/NRF24 需要额外硬件，GPIO 的 USB-UART 桥已知缺失，其余功能即便源码完整也未经真机验收。下一章专门澄清最容易被误解的 NFC 后端问题。

**延伸阅读**：applications/main/{subghz,nfc,infrared,wlan_app,ble_spam,nrf24,gpio}（项目源码）；项目内 030_真机烧录验收报告.md。

---

## 第十二章 重点澄清：NFC 后端是 PN532 + ChameleonUltra，不是板载 ST25R

### 本章要回答的问题

- 第三篇说 U219 上有板载 ST25R3916，为什么这里又说 Flipper 的 NFC 走 PN532？
- 这两句话矛盾吗？我该相信哪一个？

### 学习目标

读完你能清楚地区分"硬件上有 ST25R3916"与"某固件的 NFC App 用哪个芯片"，并理解这条澄清为什么是全书最重要的防误导点之一。

### 12.1 两句话都真，但说的不是一回事

先把两句话摆在一起：

1. **硬件事实**：U219 帽子上确实焊着一颗 ST25R3916（NFC 前端），CS=G6 / IRQ=G4【源码确认，第三篇第六章；FACTBASE-硬件篇 §3】。
2. **固件事实**：Flipper 移植版的 NFC 应用，读卡后端是 **PN532**，并可切换到 **ChameleonUltra over BLE**；它**不是**直接去驱动板载 ST25R3916【源码确认，来源：FACTBASE-固件篇 §3（nfc_scene_detect.c:6-11）、§5 GAP-07；全书契约 §1.3】。

这两句话不矛盾：前者说的是"板上有什么芯片"，后者说的是"这套固件的 NFC 功能实际调用哪套驱动"。就像一台电脑装有蓝牙模块，但某个软件偏要用外接 USB 蓝牙适配器——硬件在，不等于软件用它【根据官方资料推断】。

### 12.2 证据在哪

- 协议层：NFC 枚举了 ISO14443-3a/3b/4a/4b、ISO15693-3、FeliCa、MIFARE Ultralight/Classic/Plus/Desfire、SLIX、ST25TB、NTAG4xx、Type4Tag、EMV【源码确认·未实机验证，来源：nfc_protocol.h:179-199】。
- 后端层：读卡后端为 PN532，另可切 ChameleonUltra over BLE【源码确认·未实机验证，来源：nfc_scene_detect.c:6-11】。
- 报错层：`NFC Not Available`，在 zh_dict.c:565 命中会双语显示，但未实机验【源码确认·未实机验证，来源：nfc_app.c:466】。

**而 ST25R3916 在 Flipper 这一条线上的驱动状态，项目没有定位清楚**——这是 GAP-07【尚未确认】。换句话说：固件 manifest 的名字里写着 ST25R3916（那是项目命名与硬件事实），但 NFC App 的运行时路径走的是 PN532；ST25R3916 是否被这套 Flipper 固件正确驱动，是未确认的。

### 12.3 为什么这条澄清如此重要

如果不讲清，读者会以为"用 Flipper 的 NFC 菜单读卡 = 用 U219 板载 ST25R3916 读卡"，进而误判硬件、误判接线、误判问题归属【根据官方资料推断】。正确的心智模型是：

> 板载 ST25R3916 是**硬件资源**；Flipper 的 NFC App 是**软件功能**；两者在这套移植版里并未直接画等号，实际读卡走 PN532（外接）/ChameleonUltra（BLE）。

这与 Bruce 线形成鲜明对照：Bruce 的 RFID 菜单里明确列出了 `ST25R-SPI` / `ST25R-I2C` 探测后缀，是有板载 ST25R3916 路径的（见第五篇）。**两条固件线不可互换事实**，这是全书反复强调的纪律。

### 12.4 章末小结与延伸阅读

本章完成了全书最重要的 firmware→hardware 澄清之一。下一章（第十三章）把本篇所有"源码确认但实机未验证"的功能集中标注成一张清单，让证据状态一目了然。

**延伸阅读**：components/nfc/protocols/nfc_protocol.h、applications/main/nfc/scenes/nfc_scene_detect.c（项目源码）；FACTBASE-固件篇 §5 GAP-07。

---

## 第十三章 全局标注：哪些是"源码确认、实机未验证"

### 本章要回答的问题

- 这套固件到底有哪些功能被真机验过？
- 我读到的菜单清单，可信度边界在哪？

### 学习目标

读完你能一眼看出本篇所有功能的证据档位分布，并明确"截图不能证明版本"这一事实。

### 13.1 功能证据状态清单

下表把 Flipper v2.0.0 的全部主要功能与证据档位集中列出（汇总口径见 FACTBASE-固件篇 §6）【源码确认·未实机验证 / 尚未确认，来源：FACTBASE-固件篇 §5、§6；GAP-01】：

| 模块 | 证据档位 | 备注 |
|---|---|---|
| Sub-GHz / CC1101 | 【源码确认·未实机验证】 | 频率表、协议源码存在；真机收发未验 |
| NFC | 【源码确认·未实机验证】 | 后端 PN532；ST25R 驱动状态【尚未确认】GAP-07 |
| 125 kHz RFID | 【源码确认·未实机验证】 | 需外接 125kHz 硬件 |
| Infrared | 【源码确认·未实机验证】 | 资源缺失报错已定位；发射未接设备实测 |
| Wi-Fi | 【源码确认·未实机验证】 | KARMA 页随机重启未解 U-16 |
| BLE | 【源码确认·未实机验证】 | — |
| NRF 2.4GHz | 【源码确认·未实机验证】 | 需外接 nRF24L01+ |
| GPIO | 【源码确认·未实机验证】 | USB-UART 桥缺失（已知）GAP-08 |
| Bad USB / Clock / Recorder | 【源码确认·未实机验证】 | — |
| Apps 22 插件 | 【源码确认·未实机验证】 | 命中/未命中静态比对，译名未核对 GAP-13 |

**本固件线唯一【实测】的事实**：冻结产物的 SHA256 与大小、菜单与功能源码结构、双语映射逻辑、字体进入二进制（这些是软件侧的实测，不是功能可用）。设备识别/烧录/启动/部分中文显示属真机有限验证，但**不能推广到上述任何无线电功能**【实测（有限）+尚未确认，来源：FACTBASE-硬件篇 §7；全书契约 §1.4】。

### 13.2 截图诚实声明

项目本地有 14 张 Cardputer-ADV 真机菜单照片，但**没有一张可确认为 v1.0.0 / v1.1.0 固件截图**；其中一张明确显示 `FW: 1.16 - Elicoft`（小海豚移植版本 1.16），不是新版本【尚未确认，来源：FACTBASE-资料图片篇 §5、§6 结论 4】。因此本篇只在注明"版本未知/1.16、不作新版截图"的前提下引用这些照片，并把它登记为待补充项。

【图：待补充-可确认版本的 Flipper v2.0.0 双语版真机菜单截图。缺口：本地未发现对应图（对应图片清单 P7）；建议在真机进入版本页重新截图，含版本号与日期，禁止拿 1.16 Elicoft 图冒充】

### 13.3 本篇小结与延伸阅读

第四篇到此结束。我们看了一套血统来自 Flipper Zero、以"全局双语拼接 + Marquee 滚动"为特色、拥有 12+22+8 三层菜单的移植固件；它的每个功能都停留在源码确认层，`functional_verified = false`。最关键的澄清是 NFC 后端走 PN532/ChameleonUltra 而非板载 ST25R3916。下一篇转向另一套固件 Bruce v1.1.0，看它如何用 CJK 字体与硬编码双语走出不同的设计路线。

**延伸阅读**：FACTBASE-固件篇.md 全文；043_冻结与验收报告；附录法律安全章（功能使用边界）。
