---
permalink: vault/03-research/设备/cardputer-固件源码精读/05-lewis-peter-adv-firmware
title: 05-Lewis-Peter-ADV-firmware
type: note
---

# 05 Lewis-Peter/cardputer-adv-firmware

- star 2 / license NOASSERTION（自定义）/ 最后提交 2026-10-08 / main / 仓库约 20MB
- 本地路径 /opt/data/cache/scratch/fwstudy/Lewis-Peter_cardputer-adv-firmware/cardputer-adv-firmware-main
- 阅读范围：platformio.ini 全文（约 90 行）、src/config.h 全文（98 行）、src/keyboard_adv.h/.cpp 全文（75+188 行）、src/main.cpp 1018-1160（bootSelfTest + setup 全文）、src/wifi_net.cpp 1-80、src/globals.cpp canvas 分配段（116-170）、docs/dependency-pins.md 全文前 80 行、docs/memory-audit.zh-CN.md 前 60 行
- 没读完的：src 下 100+ 文件（gnss.cpp 3575、ssh_app.cpp 1913、bt.cpp 1793 等）；docs 里 7 篇文档只读了 dependency-pins 与 memory-audit 两篇全文，其余读了目录与开头

## 1) 仓库定位
**目前见过的工程纪律最好的一份 Cardputer ADV 固件**（摸鱼时钟/工具箱）。它的价值不在功能，而在"一个人怎么把无 PSRAM 小设备做到可控"：版本全钉死、内存逐阶段打点、开机自检、文档把每个决定的代价写清楚。

## 2) 目录与模块划分（真实结构）
```
platformio.ini      # 平台/core/每个库都钉死版本，旁边注释写清"为什么"
src/                # 一功能一文件：clock/radio/gnss/ir/lora/ssh/chat/wifi_net/kbd...
  config.h          # 编译期默认值，全部 #ifndef 可覆盖
  config_local.h.example  # 个人覆盖模板（gitignore），不让人改 config.h
  globals.cpp/.h    # 全局画布、配色、NVS 小工具（loadUChar 等）
  keyboard_adv.cpp  # TCA8418 裸寄存器驱动（188 行）
  ram_profile.*     # 逐阶段堆内存打点
  bctrail.*         # RTC 面包屑（死机后看卡在哪一步）
  settings_ui.cpp   # 设置页 + 内存/ROM 占用条 + 自检
lib/  data/(证书/资源)  tools/(memsweep.py 等)  docs/(10 篇中英文档)
```

## 3) UI 架构
- **一块 240x135 全屏 Canvas（64.8KB）+ 脏标记重绘**：`globals.cpp:145-170`
  ```cpp
  cvMem = heap_caps_malloc(canvasAllocBytes(), MALLOC_CAP_DMA);
  cv.setBuffer(cvMem, SW, SH, 16);   // 不 createSprite，避免库自己再分配一次
  ```
  `canvasAllocBytes()` 把请求凑到 IDF 4.4 TLSF 的整档边界（`:116-134` 注释），否则碎片化后要不到连续块——**无 PSRAM 板必须懂这一条**。
- 渲染是 `render()` 按 `screen` 枚举分发（`main.cpp:174`），`dirty` 标志驱动，`pushSprite` 整屏推（13ms@40MHz）。
- 配色是全局变量 + 主题数组：`ACCENT/CARD_BG/DIM_BORDER/ICON_DIM`，未选中态用"暗一档的同色系"而不是灰色（`main.cpp:1103-1106`）。
- 菜单有分组与"翻组"概念（`menuNextGroup()`），不是简单上下。
- 字体用 M5GFX 内置 + 自建 GBK 表（`gbk_table.cpp` 1542 行）显示中文，不用 efontCN 大字体。

## 4) 输入处理（`keyboard_adv.cpp` 188 行，可整段复用）
- **直接操作 TCA8418 寄存器**，不依赖 Adafruit 库：`REG_KEY_LCK_EC=0x03` 取待处理事件数，`REG_KEY_EVENT_A=0x04` 逐条读（`:105-113`），bit7=按下。
- 复用 `M5.In_I2C` 而**不自己 `Wire.begin`**（`keyboard_adv.h:8-9` 注释："避免两个 I2C 主机抢同一对引脚"）——这是 ADV 上最容易犯的错。
- 初始化：`KP_GPIO1=0x7F, KP_GPIO2=0xFF, KP_GPIO3=0x00` 配成 4x14，先排空 FIFO 再清 INT_STAT（`:72-83`）。
- 键位映射是两张 `char[4][14]` 表（普通/Shift），特殊键用 HID 码占位（0xff=Fn、0x81=Shift、0x80=Ctrl、0x83=Opt、0x82=Alt）（`:18-30`）。
- **粘滞修饰键**：单击 Ctrl 再松手＝锁定，再点解锁（`:118-125`）；`tapCandidate` 保证"按住 Ctrl+C"不会误锁。单手可用。
- **Fn 层完整映射**：Fn+; . , / → 方向键，Fn+Tab → Esc，Fn+1..0-= → F1-F12，Fn+` → 本机返回（私有码 163），Fn+Enter → 私有码 164（`:148-165`）。
- **连发默认关**，只有 BLE 键盘页 `setAutoRepeat(true)`；参数 420ms 首延迟 / 55ms 间隔（`:43-44`）。
- **`flushEvents()` 是杀手级细节**（`:93-103`）：任何阻塞操作（WiFi 连接、扫描）结束后必须排空 FIFO，否则阻塞期间积压的按键会在下一帧批量灌进 UI，表现为"闪烁/跳页/卡死"。头文件注释直接写明用途。

## 5) 配网
- 启动**不阻塞**：`bootWifiStart()` 只"踢一脚"，真正连接由 `loop()` 里的状态机推进（`main.cpp:1124-1129` 注释："原来阻塞最坏 15s WiFi + 8s NTP ≈ 23s 卡黑屏"）。
- 连接过程有**阶段日志**（终端风格）：`wifi> ssid` → `. start` → `. assoc ch%d auth` → `. ip x.x.x.x` → `. rssi -xx`，失败打 `. disc (reason %d)`（`wifi_net.cpp:53-74`）——用户能看懂卡在哪一步。
- WiFi 事件回调里**只写 volatile 标量和定长缓冲**，主循环再读出来拼日志（`wifi_net.cpp:31-46` 注释："避开竞态"），不在回调里 `Serial.print`/`String`。
- 记住上次网络后**保持常开**（不再对完时就关 radio），代价是"记住的网不在范围内时协议栈每 2.4s 重试、期间 scan 会失败"，解法是 `doScan()` 前先复位 STA（`main.cpp:1117-1121`）。
- 没有 SoftAP 门户；有独立 Hotspot app（`CFG_HOTSPOT_SSID`，密码存 NVS，默认 `cardputer123` 可在 config_local.h 改）。

## 6) 存储与配置
- **三层配置**，界限清楚（`config.h:1-11`）：
  1) 编译期默认值（`#ifndef CFG_*`）
  2) 个人覆盖 `config_local.h`（`__has_include` 探测，gitignore）
  3) 运行期 NVS（时区、SSH、音量、亮度、主题、WiFi）
- NVS 小工具 `loadUChar("sys","theme",0)` 之类，namespace+key 两段式，读写都带默认值。
- 资源与证书放 `data/`，`board_build.embed_files = data/cert/x509_crt_bundle.bin` **把 121 张 Mozilla 根证书编进 flash（约 56KB）**，从而对任意 HTTPS 做真校验，不用 `setInsecure()`。

## 7) 库与版本（本项目最值得抄的一篇文档）
- 全部钉死到精确版本：`platform = espressif32@7.0.1`、`framework-arduinoespressif32@3.20017.241212`、`m5stack/M5Unified@0.2.20`、`m5stack/M5GFX@0.2.27`、`FastLED@3.10.3`、`ArduinoJson@7.4.3`…
- 理由写在 `docs/dependency-pins.md`，且有**实测代价表**：
  - 基线：RAM 110,980 / Flash 3,631,405
  - 只升 FastLED → 3.10.5：**RAM +6.3KB、Flash +375KB**（原因：新引入 `std::ios_base::Init` 把 iostream/locale 整套链进来，且 SK6812 驱动从 RMT 退回 CPU 忙等）
  - 只升 M5GFX → 0.2.30：Flash +7.4KB，且**整屏刷新从 ~6.5ms 变 ~13ms**（上游把"实际 80MHz"修正成 40MHz）
- `build_src_flags` 只对自己的 `src/` 开 `-Wall -Wextra`，不污染第三方库日志（`platformio.ini`）——这条直接解决"警告被库淹没"。
- 板定义：`board = esp32-s3-devkitc-1`（不是 cardputer 板），引脚靠 M5Unified 自动识别 + 自己的 board 层。

## 8) OTA
- **没有 OTA**。`esp_ota_ops.h` 只用来读当前分区大小算 ROM 占用条（`settings_ui.cpp:506-509`）。升级靠 USB（原生 USB-C，`ARDUINO_USB_CDC_ON_BOOT=1`）。
- 分区表引用 `max_app_8MB.csv`，但**仓库里没有这个文件**（`find . -iname "*8MB*"` 无结果）——干净 clone 后编译会失败，属于交付缺陷。

## 9) 值得抄的三条
1. **`keyboard_adv.cpp` 整份**（188 行）：裸寄存器、FIFO 排空、粘滞修饰键、Fn 层、`flushEvents()` 防阻塞积压。ADV 键盘直接用它，别自己写。
2. **`docs/dependency-pins.md` 的方法**：不写"建议锁版本"，而是**逐个库实测 RAM/Flash 增量并列表**，再给升级步骤。以后任何一次"要不要升"都有数据可查。
3. **开机自检 `bootSelfTest()`**（`main.cpp:1018-1050`）：逐项打点 `soc / mem(no-psram) / disp / keys(TCA8418@0x34) / imu(BMI270) / audio(ES8311@0x18) / sd / gnss / heap+temp`，失败项标红。**这就是自检层的模板**。

## 10) 不值得抄的地方
- 分区表文件缺失（见上），仓库不是"clone 即可构建"的状态。
- license 是 NOASSERTION 自定义条款，用代码前必须读 LICENSE。
- `ramMark` 打点很好，但只在 Debug 生效、且靠串口输出，没做成屏上可查的页（设置页只显示总量条）。
- 全局变量极多（`globals.h` + 各文件 static），单文件 1441 行的 main.cpp 仍然偏大。