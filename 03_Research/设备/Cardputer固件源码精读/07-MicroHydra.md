---
permalink: vault/03-research/设备/cardputer-固件源码精读/07-micro-hydra
title: 07-MicroHydra
type: note
---

# 07 echo-lalia/MicroHydra

- star 330 / license GPL-3.0 / 最后提交 2026-10-31 / main / 约 15MB
- 本地路径 /opt/data/cache/scratch/fwstudy/echo-lalia_MicroHydra/MicroHydra-main
- 阅读范围：devices/CARDPUTER_ADV/definition.yml 全文、devices/CARDPUTER_ADV/lib/userinput/_keys.py 全文（99 行）、tca8418.py 1-70、src/launcher/launcher.py 1-120（常量与 scan_apps）/ 294-400（居中与滚动条）/ 661-770（主循环）、src/lib/hydra/config.py 1-75、src/lib/hydra/menu.py 结构与 grep、README/CONTRIBUTING 关键段
- 没读完的：displaycore.py(682)/st7789.py(483)/menu.py(966) 只读结构与函数签名；files.py/editor 等

## 1) 仓库定位
**MicroPython 的"固件层 Launcher + SDK"**：跑在官方 MicroPython 之上，提供统一的显示/输入/声音/菜单 API，app 是 /apps 下的 `.py`（或编译后的 `.mpy`）文件夹。它的价值是**"把硬件差异全部外置成一份 YAML 定义"**。

## 2) 目录与模块划分
```
devices/CARDPUTER_ADV/
  definition.yml          # 硬件定义：引脚常量 + 支持的 features 列表（49 行）
  lib/userinput/_keys.py  # 键盘：TCA8418 + 键位映射（99 行）
  lib/userinput/tca8418.py# TCA8418 MicroPython 驱动
  lib/userinput/bmi270.py # IMU 815 行
src/
  main.py                 # 启动 → hydra 加载
  lib/display/            # displaycore + st7789/ili9342 驱动 + font
  lib/userinput/          # 通用 input 抽象（keys/mouse/touch）
  lib/hydra/              # menu / popup / statusbar / config / i18n / beeper
  launcher/               # launcher.py / getapps.py / files.py / editor
tools/                    # parse_files.py（构建期把 device yml + mh_if 注释编进代码）
apps/                     # 用户 app 示例
```

## 3) UI 架构
- **"单图标轮播"启动器**，不是宫格：一次只显示一个 48x48 图标 + 应用名 + 滚动条（`launcher.py:373-400`），左右键切换，切换时有 `ease_out_cubic` 的横向滚动动画（`:309-330, 425-461`）。240x135 上信息密度低但**识别成本最低**。
- 文字居中不靠猜：`center_text_x(text)`（`:294-307`）用显示驱动返回的文本宽度算，任何字号都自动居中。
- 菜单组件 `menu.py`（966 行）是**可复用控件**：`Menu(display, items, title)` + `Menu.update()` 返回选中索引，app 里 `while True: choice = menu.update()`。设置页、文件浏览器、编辑器共用同一套。
- 显示层抽象 `displaycore.Display`：`fill/rect/text/bitmap/hline` + `get_text_width`，具体驱动 st7789 只管初始化与 `blit`——**驱动与控件解耦**。
- 主题是 `CONFIG.palette`（6 色数组，`launcher.py:694`），换配色改 config.json 即可。
- 无 sprite（MicroPython 内存更紧张），整屏 fill + 局部重绘。

## 4) 输入处理
- **输入层提供"新按键"语义**：`KB.get_new_keys()` 只返回本帧新按下的键（`launcher.py:703`）——边缘检测在输入层完成，业务层不需要记上次状态。这是与 C++ 项目最大的思路差异。
- TCA8418 是**纯轮询 FIFO**，不用 INT 引脚（`_keys.py:113-117` 先 `read_event_count()` 再循环 `scan()` 排空）。简单、无中断竞态，代价是轮询频率决定延迟。
- 键列表是"当前按下集合"，按下 append、抬起 remove（`_keys.py:81-90`），天然支持组合键。
- **Fn/Shift 层是查表**：`KEYMAP / KEYMAP_SHIFT / KEYMAP_FN` 三张 dict，键码 1..68（行×列），Fn 优先于 Shift（`_keys.py:126-137`）。
- **Cardputer 专属适配**：`ext_dir_dict = {';':'UP', ',':'LEFT', '.':'DOWN', '/':'RIGHT', '`':'ESC'}`（`_keys.py:58`），且 `definition.yml` 里用 `launcher_ext_dir_keys` 这个 feature 开关，构建期决定是否注入（`launcher.py:705-709` 的 `mh_if` 注释）——**同一份启动器代码适配有/无方向键的硬件**。
- 无长按、无 repeat（MicroPython 场景靠连点）。

## 5) 配网
- 极简：`config.json` 里 `wifi_ssid`/`wifi_pass` 两个键，只在**开机对时**时用：`NIC.connect(ssid, pass)`，只在 `sync_clock` 为真且 RTC 未对过时执行（`launcher.py:670-681`）。
- 失败只 `print` 一句然后继续（不阻塞、不重试、不提示用户）——**对"非核心功能"的正确态度**。
- 没有扫描列表、没有 SoftAP、没有 NVS（MicroPython 用文件系统）。

## 6) 存储与配置
- 配置在 **`config.json`（LittleFS 根目录）**，`Config` 类提供 `CONFIG['key']` 读写 + `save()`（`config.py:46-75`）；文件损坏时自动回退默认值并重写（`:55-57`）。
- 硬件常量不在代码里，在 **`definition.yml`**（`devices/CARDPUTER_ADV/definition.yml:12-49`）：
  ```yaml
  constants: {_MH_DISPLAY_CS: '37', _MH_DISPLAY_DC: '34', _MH_DISPLAY_WIDTH: '240', ...}
  features: [keyboard, launcher_ext_dir_keys, imu, display, i2s_speaker, ir_blaster, wifi, bluetooth]
  ```
  构建期 `tools/parse_files.py` 把这些值替换进代码（`mh_if feature:` 条件编译）。**换硬件＝写一份 yml，不改一行 Python**。
- app 分发：`/apps/<app>/` 里放 `main.py` + `icon.png`，启动器扫描目录生成列表（`launcher.py:161-252`）。

## 7) 库与版本
- 不用 PlatformIO/IDF，直接用 **官方 MicroPython 固件 + 用户文件系统**；`pyproject.toml` 只管 lint。
- 依赖 MicroPython 版本特性（`@micropython.viper`、`const()`），跨版本兼容靠 `mh_*` 预处理与 feature 列表。
- 设备定义生成：`devices/<BOARD>/definition.yml` → 构建期生成常量 → `mpy_arch: xtensawin`、`source_board: MICROHYDRA_GENERIC_S3`。

## 8) OTA
- **没有 OTA**。升级＝把 `.mpy`/`.py` 拷进文件系统（USB 或 SD），或重刷 MicroPython 固件。

## 9) 值得抄的三条
1. **`definition.yml` 硬件描述文件**（`devices/CARDPUTER_ADV/definition.yml`）：引脚、屏幕参数、功能开关全在一份 YAML，构建期注入。这是"接续性开发"最需要的东西——换板子不用翻代码找引脚。
2. **输入层返回"新按键"**（`_keys.py` + `launcher.py:703`）：`get_new_keys()` 把边缘检测封装掉，所有 app 都不用写 `if (now && !last)`。
3. **`ext_dir_dict` + feature 开关**（`_keys.py:58`、`launcher.py:705-709`）：没有方向键的 Cardputer 用 `;,./`` 充当方向键，且这个适配是**按设备开关**的，不会污染别的板子。

## 10) 不值得抄的地方
- TCA8418 纯轮询、无 INT：CPU 空转且按键延迟取决于主循环；C++ 固件应该用 INT + 任务通知。
- 配置文件是明文 JSON 且每次 `save()` 全量重写，掉电可能截断（无临时文件+rename）。
- 老款 Cardputer 用 GPIO 矩阵、ADV 用 I2C，两套 `_keys.py` 完全重复（键位表复制两份），没有共享映射表。
- MicroPython 在 8MB 无 PSRAM 上跑大 app 会 OOM，只能做轻量工具；重型 UI 别选这条路。