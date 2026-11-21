---
permalink: vault/03-research/设备/cardputer-固件源码精读/02-bmorcelli-launcher
title: 02-bmorcelli-Launcher
type: note
---

# 02 bmorcelli/Launcher

- star 2397 / license MIT / 最后提交 2026-11-12 / 默认分支 main / 47096KB
- 本地路径 /opt/data/cache/scratch/fwstudy/bmorcelli_Launcher/Launcher-main
- 阅读范围：platformio.ini 1-90 行、boards/m5stack-cardputer/platformio.ini 全文、boards/m5stack-cardputer/interface.cpp 全文（408 行）、include/globals.h 1-150、include/pre_compiler.h 关键宏、src/main.cpp 1-280 + 497 行附近菜单表、src/mykeyboard.cpp 1-120（键盘类封装）、src/display.cpp 1-90 + grep 定位、src/settings.cpp 55-140 / 460-525、src/nvs_helpers.cpp 全文、src/idf/idf_update.cpp OTA 关键点
- 没读完的：webInterface.cpp（2293 行，只看了接口名）、display.cpp 其余 1600 行（逐段抽查）、onlineLauncher.cpp 1500 行（只读 OTA 入口与下载写入）、各 app（videoPlayer 等）

## 1) 仓库定位
**一个"可安装别人固件"的通用 Launcher**：自己是一套 Arduino/PlatformIO 固件，同时能把 SD 卡或 LauncherHub 上的任意 .bin 写进 OTA 分区并切启动分区，是 Cardputer 生态事实上的"应用商店 + 引导器"。

## 2) 目录与模块划分
```
platformio.ini              # 每个设备一个 [env:xxx]，用 -D 宏选板
boards/<device>/
  platformio.ini            # 板级 build_flags / 引脚宏 / lib_deps
  interface.cpp             # 板级适配：GPIO、键盘、屏幕、电源
  pins_arduino.h
include/
  globals.h                 # Option / MenuOptions / keyStroke / LTouchPoint 结构体
  pre_compiler.h            # LH/LW 字符格尺寸、RES 圆角、按板分支的宏
src/
  main.cpp                  # setup()/loop()，菜单表在这里组装
  display.cpp               # 所有绘制（1600+ 行）
  mykeyboard.cpp            # 键盘抽象：InputHandler + keyStroke
  settings.cpp              # 配置 JSON（SD/config.conf）+ NVS 双向合并
  nvs_helpers.cpp           # nvs_handle RAII 封装
  partitioner.cpp           # 分区表操作/清空/切换
  idf/idf_update.cpp        # 裸分区写入 + esp_ota_set_boot_partition
  onlineLauncher.cpp        # api.launcherhub.net 固件列表 / 下载 / 安装
  webInterface.cpp          # WebUI（配网/文件/串口）
```

## 3) UI 架构
- **字符网格布局**，不是像素手算：`include/pre_compiler.h:79-83` 定义 `LH 8`（行高）、`LW 6`（字符宽），屏幕高被裁成整数行：`tftHeight = TFT_WIDTH - (fm * LH + 4)`，即**先算能放几行，再排内容**。
- 选项菜单是**数据驱动**：`std::vector<Option>{ {label, lambda, color}, ... }`（`include/globals.h:35-44`），`loopOptions(options)` 统一处理上下/确认/返回，业务代码只 push lambda（`main.cpp:497` `{"OTA","Online Installer",[=](){ota_function();}}`）。
- 矩形菜单用 `MenuOptions` 带 `x/y/w/h` + `contain(px,py)`（`globals.h:46-83`），说明作者同时支持「字符列表」和「图标宫格」两种模型，但**宫格坐标仍由调用方算好传进来**，库里没有布局引擎。
- 选中态=整行反色（`even_color/odd_color` 斑马纹 + FGCOLOR/BGCOLOR 互换，`globals.h:29-33`），只重画受影响的两行，不做全屏重绘。
- 字体是 Adafruit GFX 的固定点阵（FreeSans9/12/18/24），`LH` 按字号切换（`fm` 变量），没有字体渲染库。
- 无 sprite/双缓冲：直接 `tft.print` 到屏；闪烁靠「只改变化区域」规避。

## 4) 输入处理（本仓库最有价值的部分，直接覆盖 ADV）
- **双后端自动识别**：`interface.cpp:120-131` 先 `tca.begin(0x34,&Wire)`，成功即 `UseTCA8418=true` 走 ADV 分支；失败 `Wire.end(); Keyboard.begin();` 退回 1.1 的 GPIO 矩阵。同一份固件兼容两代硬件。
- 引脚：`TCA8418_INT=11, SDA=8, SCL=9, ADDR=0x34`（`interface.cpp:8-11`），`tca.matrix(7,8)`（`:134`）。
- **中断只置标志，FIFO 在任务里一次排空**：`gpio_isr_handler` 只 `kb_interrupt=true`（`:97`），`InputHandler` 里 `while(tca.available()>0)` 全取出（`:185-190`），注释明说"一次只处理一个事件会让连点堆积、延迟回放"——这是 ADV 上必踩的坑。
- **INT 必须用 FALLING**：`:136-139` 注释「上升沿是清 INT_STAT 引起的假中断，会把 sel/esc 长按状态提前复位」。
- 原始键值→行列的公式（`interface.cpp:64-76`）：
  ```cpp
  u = keyvalue % 10; t = keyvalue / 10;   // 1..8 / 0..6
  row = (u-1) & 0x03;  col = (t<<1) | ((u-1)>>2);
  ```
- **软件自动重复**：`TCA8418_REPEAT_START_MS=350`、`TCA8418_REPEAT_MS=150`（`:23-24`），每个方向键各有独立 `xxxRepeatTime`（`:307-330`），按下先给一次 pulse，再按 350/150 节拍连发——硬件无 repeat 时的标准解法。
- **边沿去重**：`SelPress` 只在 `sel && (!selReported || LongPress)` 时置位（`:348`），`selReported` 记住上一帧状态，保证一次按下只触发一次确认，长按可再触发。
- 语义键不硬编码字符：先 `handleSpecialKeys()`（fn/shift/capslock，`:39-62`），再按 `keyVal` 映射成 `Next/Prev/Up/Down/Sel/Esc` 六个**抽象动作**，上层业务永远不碰键码。

## 5) 配网
- **多 SSID 记住 + 开机自动匹配**：NVS 里存 JSON 数组 `{"wifi":[{"ssid","pwd"}...]}`（`settings.cpp:55-72`），开机与 SD 的 `config.conf` **双向合并**，同 SSID 去重且优先保留有密码的那条（`settings.cpp:69-93`）。
- 密码不是明文：`wifiPwdDecryptStored()`（`settings.cpp:315`）+ `wifi_crypto.cpp`，设备绑定密钥加密后落盘。
- `autoConnect` 布尔开关（`settings.cpp:287-291`），关掉就不自动连。
- 配置源有两个：SD 卡 `config.conf`（人可编辑）+ NVS（运行时写入），`factoryReset()` 只清 NVS namespace `l_wifi`/`launcher` 并把 config.conf 改名 `.old`（`settings.cpp:126-186`）——**配置永不真删，永远留 .old 可回滚**。
- 扫描/连接 UI 在 webInterface.cpp 的 `/wifi` 路由，走 Web 页面选择 SSID，不在设备上打字。

## 6) 存储与配置
- NVS 分 namespace：`launcher`（设置 JSON）、`l_wifi`（WiFi 列表）、`uiflow`（兼容 M5 原生固件的 ssid0-2 键，`settings.cpp:425-443`）。
- `nvs_helpers.cpp` 用 RAII `Handle` 类包 `nvs_open/nvs_close`，所有写入 `commit()` 后才算生效——避免半写状态。
- SD：`config.conf`（JSON）、固件 .bin 缓存、备份 json。
- 配置**外置且人类可读**，设备上的改动与 SD 上的手改会合并，这是它比官方固件强的地方。

## 7) 库与版本
- PlatformIO，每个设备一个 `[env:...]`，板级差异全在 `boards/<dev>/platformio.ini` 的 `build_flags -D`。
- ADV 板 `boards/m5stack-cardputer/platformio.ini` 额外 `Adafruit TCA8418`、`Adafruit BusIO`，并定义 `-DCARDPUTER_ADV`。
- 库版本用 `lib_deps` 里的 `@^x.y.z` 形式 pin（如 M5GFX、ArduinoJson），**不锁死**，允许小版本升级。
- 自定义板定义不在 boards/ 的 JSON 里，而是 `pins_arduino.h` + `interface.cpp` 自己实现——PlatformIO 的 `board` 只是个名字，真实引脚在代码里。

## 8) OTA
- **有两套**：① 自身 OTA（登录 LauncherHub 选固件）；② 给别人装固件（写任意 app 分区）。
- 实现是**裸分区写**而不是 `Update.h`：`idf_update.cpp:226-246` `esp_partition_erase_range` + `esp_partition_write` 分块（带失败重试一次），写完 `esp_ota_set_boot_partition(ctx.partition)`（`:334`）再重启。
- 下载源 `https://api.launcherhub.net/firmwares?category=<ota_tag>`（`onlineLauncher.cpp:725`），`ota_tag` 在板级代码里设成 `"cardputer-adv"`（`interface.cpp:141`）——**同一固件按 tag 拉对应硬件变体**。
- 触发：主菜单 "OTA → Online Installer"（`main.cpp:497`）。
- 断点/校验：按 Content-Range 拿总长（`onlineLauncher.cpp:308-322`），边下边写 SD 再写 flash，避免 RAM 不够。

## 9) 值得抄的三条
1. **键盘抽象成六个动作 + 双后端自动探测**（`interface.cpp:120-131`、`mykeyboard.cpp` 的 `keyStroke`）：业务层只认 Next/Prev/Up/Down/Sel/Esc，硬件换代（1.1 矩阵 → ADV TCA8418）不用改任何页面代码。
2. **按键 repeat 全软件实现**（`interface.cpp:307-330`）：350ms 起、150ms 续，每个键独立计时器，硬件没 repeat 也能有顺畅列表滚动。
3. **配置双源合并 + 永不真删**（`settings.cpp:55-93, 126-186`）：SD 可手改、NVS 运行时可写、冲突去重、reset 只改名 `.old`。这套在无 PSRAM 的小设备上比任何配置框架都实用。

## 10) 不值得抄的地方
- 单文件巨石：`display.cpp` 1740 行、`webInterface.cpp` 2293 行，所有页面绘制挤在一起，没有 view 抽象——可维护性差，是靠作者熟悉度撑着的。
- `globals.h` 用一堆 `volatile bool` 全局变量传按键（`NextPress`…），多任务下容易漏清、难测试；现代写法应是一个事件队列。
- 无 PSRAM 却开 WebUI + 视频播放，内存靠 `heap_caps_malloc` 到处抠，普通项目别学这种「什么都要塞进去」的取向。
- OTA 下载走 HTTP API 且无签名校验（只校验长度），供应链风险自担。