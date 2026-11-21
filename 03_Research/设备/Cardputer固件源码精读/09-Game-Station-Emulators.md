---
permalink: vault/03-research/设备/cardputer-固件源码精读/09-game-station-emulators
title: 09-Game-Station-Emulators
type: note
---

# 09 geo-tp/Cardputer-Game-Station-Emulators

- star 261 / license MIT / 最后提交 2026-06-01 / main / 约 30MB（含 nofrendo 模拟器源码）
- 本地路径 /opt/data/cache/scratch/fwstudy/geo-tp_Cardputer-Game-Station-Emulators/Cardputer-Game-Station-Emulators-main
- 阅读范围：platformio.ini 全文、src/main.cpp 全文（51 行）、src/input/CardputerInput.cpp 全文（67 行）、src/selector/VerticalSelector.cpp 全文（110 行）、src/display/CardputerView.cpp 103-135（topBar）/ 241-300（verticalSelection 分页数学）、src/sd/SdService.cpp 1-100（目录列举）
- 没读完的：src/display/CardputerView.cpp 其余 500 行、lib/arduino-nofrendo（第三方模拟器）、nes/ 音视频实现

## 1) 仓库定位
**NES 模拟器 + ROM 选择器**：技术核心是"**在 240x135 上手写一套可复用的列表选择器**（分页、搜索、快捷键、返回）"，以及"把第三方模拟器的 main 当库调用"的集成方式。

## 2) 目录与模块划分
```
src/
  main.cpp                 # setup 里先跑 UI 选 ROM，再调 nofrendo_main(argc,argv)（阻塞）
  display/CardputerView.*  # 所有绘制：topBar / welcome / verticalSelection / stringPrompt / keymapping
  input/CardputerInput.*   # 按键→字符（单字符语义）
  selector/VerticalSelector.* # 列表选择器（业务逻辑，不画图）
  selector/HorizontalSelector.*
  sd/SdService.*           # SD 目录列举、文件读、路径拼装
  nes/                     # 模拟器胶水（controller/sound）
  load_rom.h  UiConfig.h
lib/arduino-nofrendo/      # 第三方 NES 核心（原样引入）
```

## 3) UI 架构
- **布局数学是显式公式**（`CardputerView.cpp:265-290`）：
  ```cpp
  currentStartRow = selectedIndex / visibleRows * visibleRows;  // 按页翻，不按行滚
  y = TOP_BAR_HEIGHT + i * 26;                                  // 行距 26
  drawRect(isSelected, 5, y, width-13, 22, 0);                  // 选中框高 22
  ```
  `TOP_BAR_HEIGHT 30 + 4*26 = 134` ≈ 135 屏高——**4 行是算出来的，不是试的**。
- 文字统一 `truncateString(option, 20)` 截断（`:289`），不量像素宽，靠"20 个字符"这个保守上限保证不溢出。
- `topBar(title, submenu, searchBar)` 一个函数管三种顶栏状态（`CardputerView.cpp:103-135`）：普通标题、子菜单（带返回箭头）、搜索态（显示 query + 光标）。
- 选中态＝**描边矩形**（`drawRect(isSelected, ...)` 内部判断画实线/虚线/不画），不反色、不放大图标——低功耗小屏上最稳妥的做法。
- 只在 `lastIndex != currentIndex || query 变化` 时重画列表（`VerticalSelector.cpp:29-34`），其余帧只读键盘。
- 两个画面切换（欢迎页 → 列表 → keymapping → 游戏）全靠函数调用，无状态机；因为流程是线性的。
- 无 sprite，直接画屏。

## 4) 输入处理
- **输入层返回"单个字符"**（`CardputerInput.cpp:3-45`）：`handler()` 每次返回一个 `char`，OK=`'\n'`、DEL=`'\b'`、LEFT/RIGHT=`','`/`'/'`，其余取 `status.word` 的**第一个字符**（`:34-40`）。
- 两个已知硬件坑写在代码里：
  - `%` 键需要两次输入才产生（`:35-38` 特判返回 `'5'`）；
  - `BtnA`（GO 键）用 `delay(150)` 去抖（`:9-11`）。
- `flushInput(ms)`（`:60-67`）：**阻塞操作后把键盘状态刷掉**，否则积压按键会在进入下一屏时触发误操作——和 05 的 `kbd::flushEvents()` 是同一个结论，两个独立项目都踩过。
- **选择器是标准交互模板**（`VerticalSelector.cpp:9-83`）：`select(title, options, subMenu, searchBar, labels, shortcuts)` 一个函数提供
  - 上下循环（首尾相接，`:48-53`）
  - 回车返回**原始下标**（搜索过滤后仍返回 `options` 里的位置，`:54-59`）——这个细节很多人写错
  - 左键/GO/ESC 返回 -1
  - 退格删搜索字符、字母键追加搜索并实时过滤（`:64-78`）
  - 首字母快捷键直达（`checkShortcut`，`:102-108`）
- 无长按、无 repeat。

## 5) 配网
- **无 WiFi**。纯离线。

## 6) 存储与配置
- SD 卡是唯一存储：`SdService::listElements(dir, limit)` 逐目录列举（`SdService.cpp:50-95`），拼路径、判断 `.nes` 后缀。
- 无 NVS、无配置文件；设置写在 `UiConfig.h` 编译期常量里。
- ROM 路径用 `static char romArg[256]` + `strncpy` 传给模拟器（`main.cpp:42-45`），生命周期靠 static 保证——**给 C 库传字符串的标准做法**。

## 7) 库与版本
- `[env:m5stack-stamps3]`、`board = m5stack-stamps3`、`framework = arduino`。
- `m5stack/M5Cardputer@^1.0.3`（**有 pin，允许小版本**），比 08 的 git URL 规范。
- 无自定义分区表（用默认），`CORE_DEBUG_LEVEL=5 + DEBUG` 全开——调试期配置，发布应关。
- `-Wl,--wrap=bmp_create --wrap=bmp_destroy`：**链接期劫持模拟器的位图分配**，换成自己的缓冲（省 RAM 的关键手法）。

## 8) OTA
- **无 OTA**。

## 9) 值得抄的三条
1. **`VerticalSelector::select()` 这个签名**（`VerticalSelector.cpp:9-17`）：把"列表选择"做成一个同步函数，带搜索/快捷键/子菜单/返回码，任何 app 一行调用。这是小设备上最实用的 UI 复用单元。
2. **分页数学 `startRow = idx / rows * rows`**（`CardputerView.cpp:280`）：翻页而不是逐行滚动，配合 26px 行距 + 22px 框，4 行刚好占满 135。
3. **`-Wl,--wrap=` 替换第三方内存分配**（`platformio.ini:26-27`）：接模拟器/大库时不用改它源码就能控制内存，比 fork 一份干净。

## 10) 不值得抄的地方
- 无状态机、无 App 抽象：加第二个模拟器（GB/GBC）就得复制整条 `setup()` 流程。
- 文字按"20 字符"截断而不是量像素（`truncateString(options[index], 20)`），中英文混排会溢出或浪费。
- 调试开关（`DEBUG`、`CORE_DEBUG_LEVEL=5`）直接写在发布配置里。
- 键盘轮询里 `delay(10)` 阻塞（`CardputerInput.cpp:43`），动画/音频会被拖慢；应该用非阻塞计时。