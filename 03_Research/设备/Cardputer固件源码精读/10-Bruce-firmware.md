---
permalink: vault/03-research/设备/cardputer-固件源码精读/10-bruce-firmware
title: 10-Bruce-firmware
type: note
---

# 10 BruceDevices/firmware

- star 7349 / license AGPL-3.0 / 最后提交 2026-11-19 / main / 约 200MB
- 本地路径 /opt/data/cache/scratch/fwstudy/BruceDevices_firmware/firmware-main
- 阅读范围：boards/m5stack-cardputer/interface.cpp 1-200（ADV 探测 + TCA8418 初始化 + ES8311/MCLK 注释）、boards/m5stack-cardputer/m5stack-cardputer.ini、src/main.cpp 结构、src/core/main_menu.cpp 1-110 + 200-350、include/globals.h 84-110（Option 结构体）、src/core/display.cpp 545-700（loopOptions）/ 935-1010（drawOptions 分页数学）、src/core/config.cpp 100-130 / 440-475、src/core/wifi/wifi_common.cpp 143（softAP）
- 没读完的：src/modules/ 下 100+ 模块（nrf/rfid/ir/wifi 攻击等，与架构无关）、其余 20 个 boards、WebUI

## 1) 仓库定位
**多功能攻防/工具固件**（Flipper 的开源替代），支持 20+ 块板子、每个功能一个 module。它的菜单系统是**社区里被抄得最多的一套**：`std::vector<Option>` + `loopOptions()` + 自动分页。

## 2) 目录与模块划分
```
src/
  main.cpp                # 634 行：setup/loop，全局状态机
  core/
    main_menu.cpp/.h      # MenuItemInterface 体系 + 主菜单（宫格/列表两种风格）
    display.cpp           # 所有绘制 + loopOptions/drawOptions（菜单引擎）
    config.cpp            # JSON 配置读写（LittleFS + SD 备份）
    mykeyboard.cpp        # 键盘抽象（矩阵 + TCA8418）
    menu_items/*.cpp      # 每个一级菜单一个类（WifiMenu/BleMenu/...）
  modules/                # 每个功能一个目录（wifi/rfid/nrf24/ir/badusb...）
  hal/                    # 板级抽象（bus_HAL / powerSave）
boards/<board>/interface.cpp + <board>.ini   # 20+ 块板的引脚与初始化
include/globals.h         # Option / Globals / 全局状态
```

## 3) UI 架构
- **菜单项是一个带回调的结构体**（`include/globals.h:84-110`）：
  ```cpp
  struct Option { String label; std::function<void()> operation; bool enabled;
                  bool (*hover)(void*, bool); void *hoverPointer;
                  uint16_t x,y,w,h;  bool contain(int px,int py); };
  ```
  既有回调又有**最近一次绘制的包围盒**（供触摸点击命中测试），一个结构体同时服务键盘和触摸。
- **分页行数由公式算出，不是常量**（`display.cpp:944-949`）：
  ```cpp
  int rowHeightPx = FM * LH + 4;                       // 字高*行高倍数 + 4px 间隔
  int margin = 10;
  int fitRows = (tftHeight - 2 * margin) / rowHeightPx; // 能放几行算几行
  if (compact && fitRows > 5) fitRows = 5;
  ```
  然后按 `fitRows` 把 `options` 切成 pages（每页还要为"上一页/下一页"指示行让位），`index` 落在哪页就画哪页（`:995-1010`）。
- **统一按 240x135 基准缩放**：菜单项绘制时 `scale = tftWidth/240`（`main_menu.cpp:60-61`），子菜单类自己按 scale 画图标——一套代码适配 135x240 到 320x240 的所有板。
- 选中态可配置：`selcolor` 反色 / 描边，宫格与列表两种渲染器由 `bruceConfig.mainMenuStyle` 切换（`main_menu.cpp:51-70`）。
- 只重绘"变化的两行"（`last_index`/`last_init` 静态变量，`display.cpp:939-940`），全屏清屏只在切换菜单时。
- 无 sprite（多板兼容，内存优先），靠局部重绘 + `drawMainBorder` 固定边框遮丑。

## 4) 输入处理
- ADV 探测：`interface.cpp:162-190` 先 `Wire1.begin(8,9)` 再 `tca.begin(0x34,&Wire1)`，成功置 `UseTCA8418=true`，失败回落 GPIO 矩阵——**与 02 完全同源**（Bruce 与 bmorcelli/Launcher 有共同祖先）。
- repeat 参数也相同：`TCA8418_REPEAT_START_MS 350 / TCA8418_REPEAT_MS 150`（`interface.cpp:31-32`）。
- `loopOptions()` 是一套完整的**列表交互引擎**（`display.cpp:545-700`）：
  - 跳过 `enabled=false` 的项（`findNextEnabled`，`:568-577`），不会卡在禁用项上
  - 字母首键直达（`letterShortcuts`）
  - PageUp/PageDown 整页跳（`pageJumpSize`）
  - 触摸点击用 `Option::contain(px,py)` 命中（保存的 x/y/w/h）
  - 返回选中 index，业务层 `switch(index)` 或直接执行 lambda
- 键盘抽象在 `core/mykeyboard.cpp`，向上提供 `NextPress/PrevPress/SelPress/EscPress` 等语义布尔量（老式但全项目统一）。

## 5) 配网
- 有 **SoftAP**：`wifi_common.cpp:143` `WiFi.softAP(ssid, pwd, 6, 0, 4, false)`（通道 6、最多 4 个客户端），用于 WebUI/文件管理。
- STA 配置存在 `bruceConfig`（JSON）里，含 SSID/密码/是否 AP 模式；没有二维码/门户配网流程，靠菜单里手输。
- 断线重连交给 Arduino `WiFi` 自动重连 + 菜单里"重连"项，没有失败原因上报。

## 6) 存储与配置
- 配置是**一个 JSON 文件**（LittleFS 根目录），`config.cpp:108-130` 读、`:448-462` 写。
- 掉电安全：写前先备份到 SD（`copyToFs(LittleFS, SD, filepath, false)`，`:465`），reset 时把旧文件 `rename` 成 `/bak.*` 而不是删除（`:471`）。
- SD 卡存脚本、字典、红外库、录音等大数据；LittleFS 只放配置与少量资源。
- 有版本化：`config.json` 里有 `version` 字段，读到旧版本走迁移（`config.cpp:7-87` 的 `toJson/fromJson` 默认值填充）。

## 7) 库与版本
- PlatformIO，每板一个 `.ini`（`boards/<board>/<board>.ini`），`platformio.ini` 用 `extra_configs` 引入。
- `lib_deps` 大量使用 `owner/lib@^x.y.z`，允许小版本漂移；核心库（M5Cardputer、Adafruit TCA8418）按板条件引入。
- 板定义＝`boards/<board>/interface.cpp` 里的 `_setup_gpio/_post_setup_gpio` + `pins_arduino.h`，**PlatformIO 的 board 只是个占位**。
- 编译裁剪靠 `-DLITE_VERSION`、`-DDISABLE_INTERPRETER` 等宏（`main_menu.cpp:12-32`）。

## 8) OTA
- **没有 HTTP OTA**（`grep esp_ota` 无命中）。升级靠 USB 或 Web 刷写器（浏览器 WebSerial）。
- 有 SD 卡"更新固件"的社区方案，但不在本仓库核心路径。

## 9) 值得抄的三条
1. **`Option` 结构体 + `loopOptions()` 引擎**（`globals.h:84-110`、`display.cpp:545-700`）：一个结构体同时支持键盘、触摸、禁用项、快捷键、分页；业务只 push lambda。这是 240x135 上最成熟的菜单模板。
2. **`fitRows = (tftHeight - 2*margin) / (FM*LH + 4)`**（`display.cpp:944-949`）：**先算能放几行再分页**，彻底替代"手算每个 y"。任何列表/宫格都应该这么写。
3. **配置写前备份、reset 只改名**（`config.cpp:448-475`）：LittleFS 掉电易损坏，`copyToFs` 到 SD + `bak.` 前缀是最低成本的保险。

## 10) 不值得抄的地方
- AGPL-3.0：代码可用于学习，但**派生分发必须开源**，商用要谨慎。
- 全局可变状态极多（`globals.h` 的 `Globals` 单例 + 各模块 extern 变量），模块间靠全局耦合，无法单测。
- 20 块板 × 100 模块的 `#if defined(...)` 地狱，编译时间与维护成本都很高；个人项目别学这种"全都要"的结构。
- 菜单引擎与绘制函数耦合在同一个 `display.cpp`（2000+ 行）里，想复用必须整文件拖走。