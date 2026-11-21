---
permalink: vault/03-research/设备/cardputer-固件源码精读/01-m5-stack-user-demo
title: 01-M5Stack-UserDemo
type: note
---

# 01 m5stack/M5Cardputer-UserDemo

- star 363 / license MIT / 最后提交 2026-11-05 / 默认分支 main / 5760KB
- 本地路径 /opt/data/cache/scratch/fwstudy/m5stack_M5Cardputer-UserDemo/M5Cardputer-UserDemo-main
- 阅读范围：main/cardputer.cpp 全文、main/hal/hal.h 全文、hal_cardputer.cpp 151-200 行、hal/keyboard/keyboard.cpp 全文、main/apps/apps.h、launcher/launcher.cpp 全文、launcher/views/menu/menu.cpp 全文、menu_render_callback.hpp 全文、utils/theme/theme_define.h、utils/icon/icon_define.h、utils/smooth_menu/src/menu/menu.h、camera.h、utils/wifi_connect_wrap 全文、app_set_wifi.cpp（grep+关键段）、main/CMakeLists.txt、idf_component.yml、partitions.csv、components/mc_conf.h
- 没读完的：app_repl 内嵌 PikaPython 引擎（第三方，跳过）、app_chat/app_ir 等业务实现（与架构无关）、M5GFX 组件本体（第三方图形库）

## 1) 仓库定位
M5Stack 官方 Cardputer 出厂固件（v1.1 硬件，GPIO 矩阵键盘），本质是一个 **mooncake 应用框架 + 自带 HAL + 自写 mini GUI 库 smooth_menu** 的样板工程。

## 2) 目录与模块划分（真实结构）
```
main/
  cardputer.cpp            # app_main：hal.init() → mooncake.init() → installApp() → while(1) mooncake.update()
  hal/                     # 硬件抽象层：display / keyboard / mic / speaker / button / sdcard / bat
    hal.h                  # Hal 基类，纯虚 type()/init()，给上层做 DI
    hal_cardputer.cpp      # 具体实现，_display_init/_keyboard_init/_load_quiet_mode
  apps/
    apps.h                 # 所有 App 的 packer 头文件汇总
    launcher/              # 启动器：views/{boot_anim,menu,keyboard_bar,system_bar}
    app_xxx/               # 每个 app 一个目录：xxx.cpp + xxx.h + assets/（图标数组）
    utils/                 # common_define / theme / icon / anim / smooth_menu / wifi_connect_wrap
components/
  M5GFX/  mc_conf.h        # mc_conf.h 是 mooncake 框架配置（版本、DB key、delay/millis 宏）
partitions.csv             # nvs 0x5000 / factory 4M / storage fat 1M（无 OTA 分区）
```

## 3) UI 架构
- **三块 canvas 拼屏**，不是全屏 sprite：`hal_cardputer.cpp:32-39`
  ```cpp
  _canvas = new LGFX_Sprite(_display);            _canvas->createSprite(204, 109);
  _canvas_keyboard_bar->createSprite(_display->width() - _canvas->width(), display()->height()); // 36 x 135
  _canvas_system_bar->createSprite(_canvas->width(), _display->height() - _canvas->height());    // 204 x 26
  ```
  即 240x135 = 主区 204x109 + 右侧键盘条 36x135 + 底部状态条 204x26。
- 刷新是**局部 pushSprite**，只推变化的那块：`hal.h:70-72`
  `canvas_update() → _canvas->pushSprite(36, 26)`。选菜单时只推主区，状态条单独更新。
- 布局**不是常量硬编码，是「菜单项坐标 + 渲染回调」**：`launcher/views/menu/menu.cpp:79-87` 给每个 app 算
  `x = ICON_GAP + i * (ICON_WIDTH + ICON_GAP)`，y = `ICON_MARGIN_TOP`，尺寸 `ICON_WIDTH x ICON_WIDTH`。
  常量集中在 `theme_define.h:20-26`：ICON_WIDTH 48、ICON_GAP 20、ICON_MARGIN_TOP 20、选中放大到 64、字体 `efontCN_16`（16px 高）。
- **选中态**：不用「重画整行」，而是选中项画 64x64 圆角底 + 56x56 大图标，未选中 48x48 + 40x40 小图标：`menu_render_callback.hpp:54-115`。
- 横向滚动由「相机」实现：`x_offset = -(selector.x) + canvas.width()/2 - ICON_WIDTH/2`（`menu_render_callback.hpp:43`），选中项永远居中，选项随 selector 动画位移。
- 动画不是自己写缓动，直接**搬了 LVGL 的 lv_anim 缓动函数**（`smooth_menu/src/lv_anim/lv_anim.h`，selector 用 `LVGL::ease_out` 400ms，`menu.cpp:36-41`）。
- 双缓冲只有 canvas（sprite 在 PSRAM/内部 RAM），无「前后帧」双缓冲；靠「只推脏矩形」省带宽。

## 4) 输入处理
- 键盘是 **8 输出 x 7 输入的 GPIO 矩阵扫描**，不是 I2C：`keyboard.cpp:91-118` 逐行拉低、读 7 位、按 `X_map_chart` 反查 x。
- 坐标系直接是「行列」：`getKeyNum()` = `y*14 + x + 1`（`keyboard.cpp:133`），导航层只认 keyNum，不认像素。
- 组合键在 `updateKeysState()` 里统一折算：fn+del=DELETE、fn+enter=PAGEUP、fn+space=PAGEDOWN、shift+fn=CAPSLOCK（`keyboard.cpp:280-304`）。
- **防重复触发用「按键数量变化」而不是时间**：`isChanged()` 比较 `_key_list_buffer.size()` 与上次（`keyboard.cpp:330-337`）；菜单层再加 30ms 级周期节流（`menu.cpp:93` `millis() - menu_update_count > menu_update_period`）。
- 无长按逻辑（长按由各 app 自己做），无按键事件队列，只有「当前按下集合」快照——简单但会丢极短按。

## 5) 配网
- **没有 SoftAP 门户**。app_set_wifi 是一个键盘输入向导：state_init → state_wait_ssid → state_wait_password → state_connect → state_wait_quit（`app_set_wifi.cpp:137-208`）。
- 连接逻辑是 ESP-IDF `example_connect` 的整段拷贝：`wifi_connect_wrap.c:326-376`，`WIFI_ALL_CHANNEL_SCAN` + `WIFI_CONNECT_AP_BY_SIGNAL`。
- 断线重连：事件回调里 `esp_wifi_connect()`，重试 5 次后放弃并 `xSemaphoreGive`（`wifi_connect_wrap.c:296-314`）。
- 报错只有一句 `is_wifi_connect_success()` 布尔值，**没有失败原因码**（密码错/找不到 AP/DHCP 失败无法区分）。
- NVS 只存 `quiet_mode`（`hal_cardputer.cpp:96-147`，namespace "cardputer"），SSID/密码交给 ESP-IDF wifi 自身 flash 存储，没有自己的 config 层。

## 6) 存储与配置
- NVS：仅 quiet_mode；分区表 `partitions.csv:3` nvs 0x5000。
- storage：FAT 1M，用户文件走 SD 卡（`hal/sdcard`）。
- 配置分离：**没有 secrets.h**，WiFi 默认值直接写死在 `wifi_connect_wrap.c:21-22`（`"6"/"6"`，明显是作者的调试值）——反例。
- 主题/尺寸全部集中在 `theme_define.h`，这是本项目最值得学的一点：**换皮肤只改一个头文件**。

## 7) 库与版本
- ESP-IDF 工程（CMake），`main/idf_component.yml:14` 要求 `idf >= 4.1.0`，esp-now `=*`、tinyusb `>=0.15.0~2` 按 IDF 版本分支。
- M5GFX 以 **源码组件内嵌**（components/M5GFX），不 pin 版本号，随仓库走——可复现但升级靠手动。
- 板级定义不在 platformio.ini，而在 `hal_cardputer.cpp` 里逐引脚写死（mic 46/43、speaker 42/41/43）；面板参数在 `hal_display.hpp` 全被注释掉，改用 M5GFX 自带 Cardputer 板型。

## 8) OTA
- **没有 OTA**。分区表只有 factory 4M，无 ota_0/ota_1（`partitions.csv:5`）。升级只能插线刷。

## 9) 值得抄的三条
1. **三 canvas 分区刷新**（`hal_cardputer.cpp:32-39` + `hal.h:70-72`）：240x135 不要全屏 sprite，主区/键盘条/状态条各一块，谁变推谁。省 RAM 又省 SPI。
2. **UI 与数据分离的 render callback**（`menu_render_callback.hpp:33-120`）：菜单只维护 item 的 x/y/w/h 与选中索引，画法在回调里；换列表/换宫格不用改导航代码。
3. **主题常量集中**（`theme_define.h:13-40`）：颜色、图标尺寸、间距、字体一处定义，是全项目唯一「设计系统」。

## 10) 不值得抄的地方
- 键盘是 GPIO 矩阵（`keyboard.cpp:22-45`），**ADV 是 TCA8418 I2C**，这套代码在 ADV 上直接不能用，必须换驱动。
- WiFi 封装是 IDF 示例的复制粘贴（600 行里 500 行没用），且把 SSID 打日志（`wifi_connect_wrap.c:370`）、重试计数用全局变量、失败无原因。
- 无 OTA、无配置版本号、无自检页；app 生命周期只有 onCreate/onRunning，没有 onDestroy 资源回收约定（靠 mooncake 的 closeApp 隐式处理）。
- 选中态靠「选中项画大图标」，图标要准备 big/small 两套位图（`icon_define.h:15-26`），图标资源翻倍。