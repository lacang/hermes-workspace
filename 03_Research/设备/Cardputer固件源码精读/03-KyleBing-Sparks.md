---
permalink: vault/03-research/设备/cardputer-固件源码精读/03-kyle-bing-sparks
title: 03-KyleBing-Sparks
type: note
---

# 03 KyleBing/m5stack-cardputer-sparks

- star 39 / license 无（仓库未声明 LICENSE）/ 最后提交 2026-11-09 / main / 11624KB
- 本地路径 /opt/data/cache/scratch/fwstudy/KyleBing_m5stack-cardputer-sparks/m5stack-cardputer-sparks-main
- 阅读范围：platformio.ini 1-60、src/main.cpp 60-145 / 328-545、include/app_header.h 全文、include/app_common.h 1-60、src/app_wifi.cpp 795-960 / 1125-1180、src/app_config.cpp 关键函数（grep 定位）、api/ 目录与 docs/ 清单
- 没读完的：app_nfc.cpp(4507) / app_web.cpp(3970) / app_mijia.cpp(3855) / app_gps.cpp(3434) / app_radio.cpp(3140) / app_hid_keyboard.cpp(3104) / app_cursor.cpp(2593) 等 60 个文件共 6 万行，只按"UI/输入/配置"三条主线抽样

## 1) 仓库定位
一个人写出来的 **"Cardputer 能力全集"固件**（40+ app：IR/NFC/Mijia/GPS/收音机/HID 键盘/Morse/日历…），最大价值不是某个 app，而是它沉淀出的一套 **Cardputer 专用 UI 规范与公共组件**（`include/app_header.h`、`app_common.cpp`、`app_colors.h`）。

## 2) 目录与模块划分
```
src/         app_*.cpp 一 app 一文件（40+ 个），main.cpp 3739 行负责状态机与分发
include/     app_*.h + app_header.h/app_common.h/app_colors.h = UI 规范层
lib/         自有库（mijia_ble、rda5807m、tea5767 …）
api/         作者自写的硬件/API 说明文档（Display.md、M5Unified.md、time/ntp-*.md）
data/        LittleFS 镜像（config.example.json 等，随文件系统一起烧）
partitions/  no_ota_8MB.csv：**无 OTA 双槽，app1 并入 LittleFS**
design/ plan/ docs/  设计稿、规划、说明（作者把设计过程也进了仓库）
m5burner/    一键烧录配置
scripts/     node 脚本（图标打包等）
```

## 3) UI 架构（本项目最值钱的部分：一份可抄的"屏规"）
- **全局栅格是常量表，不是每页手算**：`include/app_header.h:6-26`
  ```cpp
  APP_HEADER_H = 28;              // 顶部状态条（电量/WiFi/BLE/页码圆点）
  APP_CONTENT_Y = 28;             // 内容区顶边
  APP_CONTENT_PAD_Y = 5;          // 内容内边距
  APP_HUB_CARD_W = 111; H = 22;   // 主页卡片
  GAP_X = 8; GAP_Y = 4;
  ORIGIN_X = 5; COLS = 2;         // 2 列 → 5 + 111 + 8 + 111 = 235，右边留 5
  ```
  算一遍：`2*111 + 8 = 230`，加左右各 5 = 240，**刚好铺满 240 宽**——这是"先定公式再排版"的结果，不是试出来的。
- 主页是 **2 列 × 4 行 = 8 项/页**（`main.cpp:338-340`），`MENU_ITEMS_PER_PAGE = COLS * ROWS`，页数 `(count + per -1)/per`（`main.cpp:346-348`），翻页 `menuPage = (menuPage+delta+pageCount)%pageCount`（`main.cpp:490`）。
- **卡片绘制是一个函数**（`main.cpp:411-427`）：圆角底 + 描边 + 左侧 18x16 字母徽章 + 右侧全名，颜色按全局序号循环取 8 色（`main.cpp:351-365`），所以翻页后颜色稳定、不跳。
- **刷新分三级**，写在 header 接口里：`clearAppContentArea()`（只清内容区）/`fillAppContentArea(color)`（只铺背景）/`updateMenuPageDots()`（只画页码圆点）。注释明确："翻页不清整屏，避免 header 擦黑扫过电池时闪出竖线"（`main.cpp:489`）——240x135 上避免闪烁的实战结论。
- 状态栏是共享组件：`drawAppScreenHeader(title)` / `drawMenuScreenHeader(app,page,count)`，所有 app 统一 28px 高、统一右侧状态图标间距 5px（`app_header.h:9`）。
- 字体：只用 M5GFX 内置 1x/2x 点阵（`INFO_LINE_H=10`、`INFO_LINE_H_2X=18`，`app_common.h:7-12`），**没有 efontCN 依赖**，全英文界面。行高公式 `8 * text_size`。
- 无 sprite、无双缓冲，全靠"分区清 + 定量重绘"控制闪烁。

## 4) 输入处理
- **Cardputer 不该用方向键选菜单**——这是本项目最颠覆的一点：`MENU_ITEMS[]` 每项带一个 `char key`（`main.cpp:118-142`），按下字母**直接进 app**（`handleMenuKey`，`main.cpp:510-527`），方向键只用于翻页（`handleMenuPageNav`，`main.cpp:483-500`，还支持 `[` `]`）。
- 按键来源统一是 `Keyboard_Class::KeysState`（M5Cardputer 库），用 `status.word` / `hid_keys` / `modifier_keys` / `fn` / `del` / `enter` 六个字段，业务层不碰扫描。
- 去抖/鬼键处理有一行注释很实用：`main.cpp:516` "休眠唤醒后可能残留鬼键导致多字符；取第一个字母"——只取第一个 ASCII 字母，其余丢弃。
- 每个 app 自己处理 `handleXxxApp(status)`，没有全局事件总线；`h` 键统一打开 Help、`Esc/`` 返回——**约定优于框架**。
- 无长按/组合键框架（个别 app 内自己实现），无 repeat，翻页靠单次按键。

## 5) 配网
- 两条路径：**已保存列表**（`WifiAppPhase::SAVED`，数字键 1-4 选，Backspace 删）与**扫网列表**（`SCANNING→LIST`），`s/w` 切换（`app_wifi.cpp:237-242`）。
- 连接有**明确 deadline**：`wifiConnectDeadline = now + WIFI_JOIN_TIMEOUT_MS`（`app_wifi.cpp:817`），到期按 `WiFi.status()` 给三种原因：`WL_CONNECT_FAILED → "wrong password?"`、`WL_NO_SSID_AVAIL → "AP not found"`、其它 → `"timed out, AP no response"`（`app_wifi.cpp:1148-1156`）。**失败原因上报做到了**，这在同类项目里很少见。
- 两个实战坑写在注释里：
  1) 扫网后射频还在 scan 态，直接 `begin` 易报 NO_SSID → 先 `WiFi.disconnect(false)` + `delay(WIFI_JOIN_SETTLE_MS)` 再连（`app_wifi.cpp:932-935`）。
  2) 扫网结果里的 **channel + BSSID** 要缓存下来，`WiFi.begin(ssid,pwd,channel,bssid)` 定点关联更稳（`app_wifi.cpp:910-916`）；重试时扫网结果可能已清空，用缓存。
- 手动连接期间**周期性重发 begin**（`WIFI_JOIN_RETRY_MS`），因为关联可能被异步 disconnect 打断（`app_wifi.cpp:1137-1143`）。
- 连上后 `WiFi.setAutoReconnect(true)`（`app_wifi.cpp:930`）。
- **没有 SoftAP 门户**，配网靠键盘输入密码 + LittleFS 存 JSON。

## 6) 存储与配置
- 配置全部在 **LittleFS `/config.json`**（`app_config.cpp:8`），含 `wifis[]`（多个 SSID+密码）、亮度、反色、设备热键等。
- 写配置的模式值得注意：**读整文件 → 原地改 JsonDocument → 整文件重写 → reload**（`app_config.cpp:93-119`、`545-599`），每次保存都 `loadAppConfig()` 重建内存态，避免"内存与文件不一致"。
- `data/config.example.json` 随仓库提供，`pio run -t uploadfs` 烧进 LittleFS；**用户改配置不用重新编译**。
- 无 NVS 用途（除 WiFi 库自身）；无 secrets.h，密码就在 config.json 里明文（SD/LittleFS 未加密）。
- 分区表 `partitions/no_ota_8MB.csv`：**放弃 OTA 双槽，把 app1 空间并给 LittleFS**（`platformio.ini:26-28` 注释）——8MB 无 PSRAM 的取舍样本。

## 7) 库与版本
- `board = m5stack-stamps3`（不是 cardputer 板），靠 M5Cardputer 库识别；`board_build.filesystem = littlefs`。
- `lib_deps` 不写版本（除 `ArduinoJson@^7.2.0`、`IRremoteESP8266@^2.8.6`、`RadioLib@^7.1.2`），M5 系列库全浮空 —— 可复现性差，但对"永远用最新 M5 库"的单人项目更省事。
- 板级差异用 `build_flags` 精确控制 USB：`-DARDUINO_USB_MODE=0 -DARDUINO_USB_CDC_ON_BOOT=0`（HID 键盘要 TinyUSB 但不能开机抢 PHY），`build_unflags` 去掉默认值（`platformio.ini:31-37`）。**这是 Cardputer 做 USB HID 的关键配方**。

## 8) OTA
- **没有 OTA**，分区表直接取消双槽。升级靠 USB 或 m5burner（`m5burner/` 目录有配置）。

## 9) 值得抄的三条
1. **字母键直达 + 方向键翻页**（`main.cpp:118-142, 483-527`）：56 键设备的最优解，比九宫格光标选择快一个量级。
2. **一套常量化的屏规**（`include/app_header.h:6-26`）：header 28 + 内容 inset 5 + 卡片 111x22/2 列/间距 8，用公式刚好铺满 240。任何新页面先套这套再画。
3. **WiFi 失败三分法 + 扫网后 settle**（`app_wifi.cpp:932-935, 1148-1156`）：`wrong password?` / `AP not found` / `timed out`，用户能自救；`disconnect+delay` 解决 scan 态关联失败。

## 10) 不值得抄的地方
- `main.cpp` 3739 行单文件 + 40 个 `app_*.cpp` 平铺，没有 App 基类/生命周期接口，每个 app 的 enter/leave/draw/handle 靠约定和全局函数名维系，新人接手成本极高。
- 无 LICENSE（法律上不可直接商用/派生），抄思路别抄代码。
- 配置明文存 WiFi 密码，且配置读改写无原子性（写一半掉电就丢配置）。
- GPIO/引脚散落在各 app 里（IR 38、SD、Grove），没有统一 board 层。