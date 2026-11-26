---
permalink: vault/03-research/设备/cardputer-adv-扩展屏选型与方案
title: Cardputer-ADV扩展屏选型与方案
type: note
---

# Cardputer / Cardputer ADV 扩展屏：选型与接法清单

> 核对日期：2026-11-26。事实来自官方 spec/原理图、官方 GitHub 源码、GitHub 仓库 README 与 Reddit/M5Stack 论坛原帖。star 与更新时间为 2026-11-26 用 GitHub API 实查。价格为电商快照，仅标"约"，未逐条深核，下单前自行比价。
> 本轮只调研、不刷机、不改设备。

## 结论先行：最值得买的 3 款

| 序 | 屏 | 大概价格 | 为什么 |
|---|---|---|---|
| 1 | **2.8" 红板 TFT，320×240，ILI9341 或 ST7789V，带 XPT2046 电阻触摸** | 约 ¥20–40 | 社区事实标准。双屏/OS/模拟器/鱼缸几乎全用这款，现成代码最多，触摸可做输入，320×240 正好是无 PSRAM 的甜点分辨率。一个屏覆盖工作流、天气、鱼缸三用途。 |
| 2 | **2.4" ILI9341，240×320，无触摸** | 约 ¥15–35 | 最省钱最省引脚。guicmg 双屏教程（97★）用它，接线表照抄即可。只显示信息不要触摸时首选。 |
| 3 | **0.96" SSD1306 I2C OLED，128×64** | 约 ¥8–20 | Grove 口 4 线直插，不用碰 EXT 排针和 SD 卡共用总线，最适合只显示一行状态。明确不做动画（单色小屏 + OLED 烧屏）。 |

想要成品质感可加钱买 **Waveshare 2" ST7789V IPS，240×320，约 ¥50–90（未核实）**：竖屏、IPS 可视角好、有现成 Doom 外屏固件直接抄。
**不建议买 ILI9488 3.5"（480×320）做常亮动画**：能跑但无 PSRAM 下帧缓冲放不下、刷新慢；只在要大屏看静态内容时考虑。

## 一、设备能力：能接什么、带不带得动

来源：M5Stack 官方 Cardputer-Adv 文档 https://docs.m5stack.com/en/core/Cardputer-Adv ；社区逐脚核对 https://github.com/meister5/CardputerGPIO/blob/main/docs/HARDWARE.md （均核对 2026-11-26）。

- SoC **ESP32-S3FN8，8MB Flash，无 PSRAM**；内置屏 ST7789V2 1.14" 240×135；电池 1500mAh（2026-07-13 由 1750 改为 1500）。
- 对外接口：**Grove HY2.0-4P**（I2C）、**EXT 2.54-14P 排针**（SPI/UART/GPIO）、**microSD 卡槽**、**USB-C**。
- 电流：工作 120.2mA / WiFi 132.3mA / BLE 154.6mA（@4.2V）。外接屏背光是板上最大单项功耗，常亮动画基本必须插 USB。

### EXT 2.54-14P 排针（pin1 在左上角）

| pin | 信号 | 能否用 | pin | 信号 | 能否用 |
|---|---|---|---|---|---|
| 1 | G3 RESET | 可用（ADC1） | 2 | 5VIN | **电力输入：仅插 USB 时有电** |
| 3 | G4 INT | 可用 | 4 | GND | 地 |
| 5 | G6 BUSY | 可用 | 6 | 5VOUT | **屏供电接这里**（电池也有电） |
| 7 | G40 SCK | 可用，但与 microSD CLK 共用 | 8 | G8 I2C_SDA | **系统 I2C，锁死** |
| 9 | G14 MOSI | 可用，但与 microSD 共用 | 10 | G9 I2C_SCL | **系统 I2C，锁死** |
| 11 | G39 MISO | 可用，但与 microSD 共用 | 12 | G13 UART_TX | 可用 |
| 13 | G5 CS | 可用 | 14 | G15 UART_RX | 可用 |

三个决定成败的坑：

1. **G8/G9 不能碰**。它们被键盘控制芯片 TCA8418（@0x34）、IMU BMI270、音频编解码 ES8311 共用，当 GPIO 用会直接让键盘失灵，且只能重刷恢复（meister5 HARDWARE.md）。
2. **屏的 VCC 接 pin6（5VOUT），不要接 pin2（5VIN）**。cardputerOS 明确记录：接 pin2 时电池供电下屏黑屏/闪烁，因为 pin2 只在插 USB 时带电（https://github.com/daniebker/cardputerOS ）。注意 guicmg 教程把 VCC 接到 pin2，是它能在插电演示下工作、电池下会翻车的原因，照抄要改。
3. **屏模块要自带 3.3V 稳压**，把 J1 跳线断开（闭合=绕过稳压，5V 直接灌进屏和触摸芯片，T_DO 会反向把 5V 送进 G39）。见 NucleoOs 外屏文档 https://github.com/indecenti/NucleoOs/blob/main/docs/external-display.md 。

### 各类屏能不能接

| 屏类型 | 接法 | 结论（含依据） |
|---|---|---|
| I2C OLED（SSD1306/SH1106 128×64） | Grove 黄 G2=SDA / 白 G1=SCL | **能接，最简单**。M5GFX 官方支持 Unit OLED/Mini OLED/Glass（https://docs.m5stack.com/en/arduino/m5cardputer/display ）。注意 Grove 上 SCL 是靠近 5V 那根，与常见 Grove 图相反（meister5）。只适合文字/状态条。 |
| SPI TFT（ILI9341/ST7789V 320×240） | EXT：SCK G40 / MOSI G14 / CS G5 / DC G15 或 G6 / RST G3 或 G13 | **能接，主推**。多个成品固件跑通（见下表）。 |
| SPI TFT（ILI9488 480×320） | 同上，另一个 SPI host | **能跑，别做动画**。zx-spectrum 外屏版用 TFT_eSPI 走 SPI3_HOST、内置屏走 SPI2_HOST 避免冲突才跑通（https://github.com/AndyAiCardputer/zx-spectrum-cardputer-external ）。 |
| 并口 RGB | 需 16 根数据线 | **不现实**。EXT 只有 14P 且多数已占用，搜索未发现任何 ADV 并口 RGB 案例（核对 2026-11-26）。 |
| ePaper / 电子墨水 | 需专用驱动+电源 | **不建议在 ADV 上做**。M5Stack 官方 ePaper 产品都是自带 MCU 的整机（M5Paper 用 ESP32-D0WDQ6+8MB PSRAM，https://shop.m5stack.com/products/m5paper-esp32-development-kit-v1-1-960x540-4-7-eink-display-235-ppi ），未找到 ADV 外挂 eInk 的现成方案（搜索核对 2026-11-26）。要常显低功耗不如直接买 M5Paper。 |

### 无 PSRAM 的真实上限

- 空闲堆：约 225–290KB（terrarium 实测 225KB、meister5 记录约 290KB），来源 https://github.com/shrimpapplepro/cardputer-terrarium 、https://github.com/meister5/CardputerGPIO/blob/main/docs/HARDWARE.md 。
- 240×135×2B 帧缓冲 = 65KB，舒服；320×240×2B = 150KB，能分配但很紧，NucleoOs 的做法是**不分配整帧、按条带直接写**来规避（https://github.com/indecenti/NucleoOs/blob/main/docs/external-display.md ）。
- 刷新率实测（NucleoOs，同一文档）：320×240 一帧 1.23Mbit，10MHz≈8fps、40MHz≈30fps（CPU 驱动无 DMA）；80MHz 在杜邦线上闪烁掉帧已移除。**接线越长越要降速**。
- 一句话：**甜点是 320×240，硬上限是 480×320（静态/慢刷）**。不要相信"接 4" 屏流畅跑动画"的说法。

## 二、别人实际接了什么（具体型号、接法、可抄代码）

star / 更新时间为 2026-11-26 GitHub API 实查。

| 项目 | 屏 | 接法要点 | star / push | 可抄的东西 |
|---|---|---|---|---|
| guicmg/cardputer_adv_external_screen https://github.com/guicmg/cardputer_adv_external_screen | 2.4" ILI9341 240×320 | 硬件 SPI，CS G5 / RST G13 / DC G15 / MOSI G14 / SCK G40；VCC 接 pin2（**要改成 pin6**）；LED 接 5VOUT | 97★ / 2026-07-15 | 完整接线表 + `dual_screen_test.ino`；初始化顺序：先 `M5Cardputer.begin(cfg,true)`，delay(100)，再 `externalDisplay.init()`，双 sprite 缓冲 |
| indecenti/NucleoOs https://github.com/indecenti/NucleoOs | 2.8" 红板 320×240，ILI9341/ST7789V 自动识别，XPT2046 触摸 | CS G5 / RST G13 / DC G15 / LED G3 / T_CS G6 / T_IRQ G4；SDO(MISO) 可选，接了可能让 SD 掉线 | 121★ / 2026-11-23（updated 11-26，最活跃） | 最完整文档 https://github.com/indecenti/NucleoOs/blob/main/docs/external-display.md ：接线、故障排查表、R/G/B 校验、触摸校准、Web API `/api/screen?display=ext`、`/api/status`、SD 卡 `settings.json` 配置 |
| daniebker/cardputerOS https://github.com/daniebker/cardputerOS | 2.8" ILI9341 320×240 作主屏 | VCC pin6 / CS G5 / RST G3 / DC G6 / MOSI G14 / SCK G40 / LED G13；SDO 不接 | 0★ / 2026-11-13 | 供电坑说明、背光 GPIO 可关断的功耗设计、Web 烧录器、SSH+WebDAV 源码 |
| dbgoodPQ/CardputerAdvDoomExtScreen https://github.com/dbgoodPQ/CardputerAdvDoomExtScreen | Waveshare 2" ST7789V IPS 240×320 | CS G5 / DC G6 / RST G3 / BL G4 / MOSI G14 / SCK G40，屏设 3.3V，SPI 40MHz | 0★ / 2026-11-09 | `spi_display.hpp` 面板驱动、GitHub Action 自动构建、20/40/80MHz 编译开关 |
| AndyAiCardputer/zx-spectrum-cardputer-external https://github.com/AndyAiCardputer/zx-spectrum-cardputer-external | ILI9488 3.5" 480×320 | 外屏 TFT_eSPI 走 SPI3_HOST，内置屏 M5GFX 走 SPI2_HOST；外屏先初始化、内置后 | 54★ / 2026-04-08 | 480×320 双屏能跑的完整证明与讨论 https://github.com/AndyAiCardputer/zx-spectrum-cardputer-external/discussions/2 |
| AndyAiCardputer/zx-spectrum-cardputer-ili9341 https://github.com/AndyAiCardputer/zx-spectrum-cardputer-ili9341 | 2.8" ILI9341 320×240 | CS G5 / RST G3 / DC G6 / MOSI G14 / SCK G40，LED 接 VCC 或 PWM | 41★ / 2026-05-09 | 接线表、可编译的模拟器源码 |
| purplxhazee/Purplx- https://github.com/purplxhazee/Purplx- | ILI9341 320×240 外屏 | 外屏主显示、内置屏 HUD | 31★ / 2026-07-03 | 双屏 OS 框架、10 游戏 + WiFi CSI 雷达 |
| Zeloksa/WiFi-Remote-Display-ADV https://github.com/Zeloksa/WiFi-Remote-Display-ADV | **内置屏**（投屏，非外屏） | PC 端 Python(mss+opencv) 截屏，UDP 推到屏，15–20fps | 32★ / 2026-10-31 | "PC→WiFi→屏"数据流思路；M5Stack Web Burner 可直接烧。许可 CC BY-NC，商用不可 |
| shrimpapplepro/cardputer-terrarium https://github.com/shrimpapplepro/cardputer-terrarium | **内置屏 240×135**（不是外屏） | 无需接线，预编译 bin 直接刷 | 13★ / 2026-11-18 | **模拟鱼缸/生态缸的正主**：20fps（亮）/10fps（暗），WiFi+BLE+IMU+麦克风扰动生态，Web 烧录器 https://shrimpapplepro.github.io/cardputer-terrarium/ ，host 预览可导出 gif/mp4 |

论坛/帖子佐证：
- r/M5Stack 双帖展示 guicmg 双屏实物（41 / 40 票）：https://www.reddit.com/r/M5Stack/comments/1r31p5b/cardputer_advexternal_screen/ 、https://www.reddit.com/r/M5Stack/comments/1r3d0o4/cardputer_advexternal_screen/
- r/CardPuter 原帖写 2.4" ILI9341，外壳 STL 来自 AndyAICardputer（https://youtu.be/-N_J1kQnoHg ）；作者提到他的固件需要 PSRAM 所以改了接线 —— **我们设备无 PSRAM，别照抄他的接线**：https://www.reddit.com/r/CardPuter/comments/1r2ps1m/cardputer_advexternal_screen/
- M5Stack 官方论坛有帖子 "Cardputer-Adv as a second screen + physical approval keypad for an AI agent"：https://forum.m5stack.com/tags/cardputer （与 agent 工作台共用屏相关，线索级，未找到源码）

## 三、三个用途怎么选

### ① 常年显示工作流（cron 输出、Hermes API、总册）

**选 NucleoOs + 2.8" 320×240 触摸红板。** 理由：它是唯一把外屏做成"可编程数据终端"的项目——有 `settings.json`、有 Web API（`/api/screen?display=ext` 拿外屏画面、`/api/status` 拿状态），还持续更新到 2026-11-26。把工作流数据做成 JSON 让屏拉取，或写个守护进程推给它，比从零写驱动省几周。

注意：
- 常亮插 USB，别指望 1500mAh 电池；外屏背光接 GPIO（NucleoOs 参考接线用 G3）才能定时关，接 5VOUT 就永远亮。
- TFT 不会烧屏，OLED 会——常年显示工作流别选 OLED。
- microSD 与 G40/G14/G39 共用总线：屏的 SDO(MISO) 不接（放弃自动识别芯片型号，手动在配置里指定 `ili9341`），否则 SD 读写出错。

备选：Zeloksa 的 WiFi 投屏方案把 Windows 桌面直接投到屏上（15–20fps），但要一直连电脑、且是 CC BY-NC；当"第二显示器"看工作流比改固件省事。

### ② 天气 + 流量小组件

**内置屏就够，不必为它买屏。** 内置 240×135 已有成熟天气/GPS 固件（如 https://github.com/hongxin/m5cardputer-xzyos 、https://github.com/PatsBotBench/Cardputer_Weather_Env4 ）。若想统一用一块外屏，直接复用①的 2.8" ILI9341，一个屏干三件事，别为小组件单买屏。

真正"常显几乎不耗电"的需求应该买 **M5Paper 这类自带 MCU 的 eInk 整机**（官方商店页见上，Hackster 有完整天气日历时钟项目 https://www.hackster.io/hiramxu/m5paper-e-ink-weather-calendar-clock-with-touch-ui-969039 ），而不是给 ADV 外挂墨水屏。

### ③ 模拟鱼缸装饰动画

**最省事：直接刷 terrarium 到内置屏，不用买任何屏。** 它正是用户描述的"模拟鱼缸"原型（玻璃缸、水草、跳虫、鼠妇、瓢虫、跳蛛，昼夜循环，被周围 WiFi/BLE 和晃动扰动），20fps 跑在 240×135 上，有 Web 烧录器和 host 预览。5 分钟搞定，且是非商业化可玩的成品。
- 固件入口：https://github.com/shrimpapplepro/cardputer-terrarium/releases/latest 和 https://shrimpapplepro.github.io/cardputer-terrarium/
- 注意：它无 RTC，断电后时间不累积；USB 热插拔不支持，要先插线再开机。

**想放大到外屏**：把 ASCII-Aquarium（CYD 上的 320×240 字符鱼缸，TFT_eSPI，https://github.com/POWER-PILL/ASCII-Aquarium ）移植到 2.8" ILI9341——分辨率和驱动完全一致，主要改引脚定义，它有鱼群/气泡/水草/投喂/时钟现成逻辑。无 PSRAM 下别整帧缓存动画，分块直接写；背光必须接 GPIO 做定时熄灭；插电常亮。

## 四、和 agent 工作台共用一块屏（对接另一个任务的页面方案）

另一任务（13a036520be1）出工作台页面。共用一块 2.8" 外屏的落地方式：

1. **屏端选 NucleoOs**：它已有 Web API 和 SD 配置文件，把外屏定义成一个"可被写入的区域"最省事。工作台页面只需产出 320×240 的图（或轻量的 JSON 由屏端渲染），经 `settings.json` + Web API 推上去。
2. **内置屏保留交互**：键盘和 1.14" 内屏继续做操作/状态区，外屏专职展示——这正是 guicmg 双屏、Purplx、cardputerOS 的成熟分工，不用抢资源。
3. **互斥与省电**：工作台有更新时亮屏展示，空闲时切 terrarium/鱼缸当屏保；空闲 30s 自动降背光、3min 熄屏（terrarium 已有现成逻辑可抄）。外屏背光单独接 GPIO，别接 5VOUT。
4. **一屏两用的红线**：G8/G9 永远不动；屏 SDO 不接以保 SD 卡；长杜邦线把 SPI 降到 10–27MHz；屏模块 J1 断开、VCC 接 pin6。

## 五、照着买：下单清单

- 主屏：**2.8" TFT SPI 红板 320×240，ILI9341 或 ST7789V，带电阻触摸**，约 ¥20–40。淘宝参考 ¥17.90 起 https://world.taobao.com/item/RThwWnZYL2d5VG5GdUxFTWZwdEhKdz09.htm ；AliExpress 约 $5.39 https://it.aliexpress.com/w/wholesale-2.8-tft-ili9341-touch-display.html 。买 2 块备一块。
- 备选省钱：**2.4" ILI9341 240×320 无触摸**，约 ¥15–35。
- 想省事尝鲜：**0.96" SSD1306 I2C OLED**，约 ¥8–20，Grove 直插。
- 连接：2.54mm 杜邦线一排 + 可选 XPT2046 触摸排线；外壳 STL 用 AndyAICardputer 免费版（https://github.com/AndyAiCardputer/zx-spectrum-cardputer-external ）自己打，别买成品壳。
- 别买：ILI9488 3.5"（动画慢）、任何并口 RGB（接不了）、给 ADV 外挂的 eInk（无现成方案）。

> 注：2.8" 红板同一块板子可能发 ILI9341 或 ST7789V，丝印不区分；买时问清或按 NucleoOs 的自动识别（接 SDO 可读 ID）处理。价格是 2026-11-26 电商快照，波动大，标"约"未深核。