---
permalink: vault/03-research/设备/cardputer-固件源码精读/08-ultimate-remote
title: 08-Ultimate-Remote
type: note
---

# 08 geo-tp/Ultimate-Remote

- star 236 / license NOASSERTION（自定义）/ 最后提交 2026-10-30 / main / 约 8MB
- 本地路径 /opt/data/cache/scratch/fwstudy/geo-tp_Ultimate-Remote/Ultimate-Remote-main
- 阅读范围：platformio.ini 全文、src/main.cpp 全文（8 行）、src/Platform/Arduino/CardputerView.h 常量段、src/Platform/Arduino/CardputerHomeCarousel.cpp 1-290（几何与绘制）、src/Inputs/InputKeys.h 全文、ScopedCommandInput.h 全文、CommandShortcuts.h 关键段、src/Dispatchers/AppDispatcher.h 1-50
- 没读完的：Controllers/Repositories/Services 全部实现、Linux 平台层（840 行 framebuffer 视图等）、tests/

## 1) 仓库定位
**万能红外遥控器**，但真正的价值是它的**分层架构**：同一套业务代码既跑 Cardputer（Arduino）又跑 Linux（framebuffer），带单测和 PC 预览工具——在"个人固件"里极罕见。

## 2) 目录与模块划分（标准 Clean Architecture 落地）
```
src/
  main.cpp            # 8 行：ARDUINO 走 applicationSetup/Loop，否则 Linux main()
  Platform/
    Arduino/          # CardputerView / CardputerHomeCarousel / 输入 / IR 发送
    Linux/            # Framebuffer 视图 + 键盘输入 + LIRC 发送（同接口另一实现）
    Compatibility/
  Interfaces/         # IDisplayView / IInputProvider / IInfraredSender / IAppPlatform
  Models/ Repositories/ Services/ Controllers/ Selections/ Dispatchers/ Contexts/ Enums/
  Encoders/           # 协议编码（MakeHexEncoder 等）
  Utils/ Data/        # AppVersion.h 与 Debian 共用
tools/preview-ui.cpp  # 在 PC 上渲染 UI 看效果
tests/                # check-shortcuts.cpp / check-flipper.cpp
```

## 3) UI 架构
- **UI 只依赖 `IDisplayView` 接口**（`AppDispatcher` 构造函数注入），Arduino 实现是 `CardputerView`，Linux 实现是 `LinuxFramebufferView`——同一份界面逻辑在 PC 上能跑。
- 屏幕常量是"设计令牌"：`CardputerView.h:12-30` `DEFAULT_MARGIN 5 / ROUND_RECT 5 / TOP_BAR_HEIGHT 30`，字号用 M5GFX 的**缩放系数**（`TEXT_BIG 1.0 / LARGE 0.95 / MEDIUM 0.55 / TINY 0.45`），不写像素字号。
- **响应式几何而不是硬编码**（`CardputerHomeCarousel.cpp:279-290`）：
  ```cpp
  centerWidth = min(118, max(78, width * 49 / 100));   // 中间卡片宽 ≈ 屏宽 49%
  sideWidth   = max(0, min(50, centerX - 12));         // 两侧露出的卡片
  centerHeight= min(77, max(58, height - 58));
  centerY     = 28;   // 顶栏 28
  ```
  全用比例 + clamp，同一套代码在 240x135 和未来更大的屏上都成立。
- **图标是矢量代码，不是位图**（`:101-170`）：所有图标在 32x32 逻辑坐标里用 `drawCircle/drawLine/fillRect` 画，`px(v)=x+v*s/32` 缩放到任意尺寸——**不占 flash、任意分辨率、无两套大小图**。这是 5 号仓库"大小图标两份位图"的正解。
- **文字用真实像素宽度做适配**（`:75-99`）：`fitText()` 用 `gfx.textWidth()` 量，超宽就循环删**完整 UTF-8 字符**再加 "..."，`centeredText()` 统一 `setTextDatum(middle_center)`。
- **整帧 sprite + 降级**（`:211-227`）：静态 `M5Canvas frame`，先 `setPsram(false)` + 16bpp 创建；失败则降 8bpp；再失败就直接画屏（`buffered=false`）。240x135 16bpp = 64.8KB，无 PSRAM 板这是上限操作。
- 脏区重绘：首帧全画，之后只 `fillRect(0, 23, width, height-40)` 清卡片区再画（`:238-241`），顶栏和页脚不重绘。
- 页脚固定提示 `<> MOVE` / `OK OPEN`（`:266-269`）——**每个界面都告诉用户能按什么**，这是小屏设备最重要的可发现性设计。

## 4) 输入处理
- 键位常量集中在 `InputKeys.h`：`KEY_ARROW_UP ';' / DOWN '.' / LEFT ',' / RIGHT '/'`（`:8-11`），`KEY_OK '\n'`、`KEY_DEL '\b'`、`KEY_Z_RETURN '\v'`。**方向键就是字母键**，和 MicroHydra 的 `ext_dir_dict` 同一结论，两个独立项目都这么做，说明这是 Cardputer 的社区惯例。
- **作用域路由（scope stack）**：`ScopedCommandInput` 是 RAII 守卫（`:7-17`），构造时开"命令模式"，析构恢复上一个状态；`ScopedTextInput / ScopedLiteralTextInput / ScopedHomeMenuInput / ScopedZBack` 各自负责一层的按键语义。**进入文本框就自动屏蔽全局快捷键，退出自动恢复**——比 `if (mode==EDIT)` 满屏分支干净得多。
- 快捷键是表：`CommandShortcuts` 把 `(scope, key)` 映射到 command id（`:104-137`），业务层只处理 command。
- 无长按框架；翻页/连发靠连点（遥控器场景够用）。

## 5) 配网
- **无 WiFi**（纯红外遥控，不需要）。有 SD 卡存遥控器数据库与自定义协议。
- 校准/设置存 SD（`FileService`/`SdService`），无 NVS 层。

## 6) 存储与配置
- SD 卡是唯一持久层：品牌/型号/命令库、自定义 IR Builder 结果、设置。
- 资源（红外协议表）在 `src/Data/`，编译进固件；用户数据在 SD。
- 没有 secrets/config 分离（无网络凭据）。

## 7) 库与版本
- `[env:cardputer-adv]`、`board = m5stack-stamps3`、`framework = arduino`、`board_build.partitions = partitions_8mb.csv`。
- `lib_deps` 里 **M5Cardputer 直接写 git URL 不加版本**（`M5Cardputer=https://github.com/m5stack/M5Cardputer`）——不可复现，是它最大的工程缺陷；IRremote 与 FastLED 也没 pin。
- `build_flags` 用 `-Os`、`-std=gnu++17`、`-DCORE_DEBUG_LEVEL=0`、`-DULTIMATE_REMOTE_IR_TX_PIN=44`（**ADV 红外发射脚 44**，用宏外置）。
- Linux 构建用 `build_src_filter = -<Platform/Linux/>` 排除，说明同一 platformio.ini 同时管两端。

## 8) OTA
- **无 OTA**，USB 刷写。

## 9) 值得抄的三条
1. **`IDisplayView` + 平台双实现**（`Interfaces/` + `Platform/Arduino|Linux`）：UI 逻辑能在 PC 上预览和跑单测，这是"接续性开发"最高性价比的投入——不接板子也能改界面。
2. **矢量图标 + 32 单位坐标系**（`CardputerHomeCarousel.cpp:101-170`）：不占 flash、任意尺寸、选中态直接换尺寸重画，彻底摆脱"大图小图两套 png"。
3. **RAII 输入作用域**（`Inputs/Scoped*.h`）：进/出编辑态自动切换按键语义，不会出现"在输入框里按 Esc 退出整个 app"这类 bug。

## 10) 不值得抄的地方
- 过度分层：一个红外遥控器有 18 个 `Selections/` 类 + 12 个 Controller，文件数远超功能数，小项目照抄会累死自己。
- 依赖不 pin（git URL 直连），换台机器构建结果可能不同。
- license 自定义，用代码前要读。
- 无任何持久化配置版本号，SD 数据结构升级没有迁移路径。