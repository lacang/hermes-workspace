---
permalink: vault/03-research/设备/adv-固件-ui-重写进展
title: ADV固件-UI重写进展
type: note
---

# ADV 全中文 UI 骨架固件 · 进展

2026-11-22 17:10。结论：`pio run -e cardputer_adv` 通过，0 error 0 warning，firmware.bin 1,166,176 字节（1.11MB）。字库 174 字、数据 5,916 字节。五个页面骨架可跑，9 个功能模块留空壳。**没有上机验证**，以下都是编译与静态检查的结论。

## 目录

```
/opt/data/firmware/adv_ui/
├── platformio.ini          espressif32@8.0.0 / m5stack-stamps3 / default_8MB / -Os
├── include/font_cn.h       自动生成的 16x16 点阵字库（174 字）
├── src/
│   ├── main.cpp            状态机、页面切换、轮播动画、按键分发
│   ├── ui.h / ui.cpp       状态栏、提示条、轮播、列表、几何图标、drawCN
│   ├── pages.h / pages.cpp 菜单表、设置页、自检页、关于页、占位页
│   ├── kbd.h / kbd.cpp     TCA8418 优先 + GPIO 矩阵回退、边沿/重复
│   └── storage.h / .cpp    SD 探测（2 秒节流）、NVS 设置项
├── tools/
│   ├── genfont.py          从文泉驿正黑渲染字库，文案变了就重跑
│   ├── check_glyphs.py     查源码用字是否都有字模（现：118 用字全部命中）
│   ├── layout_audit.py     查文案宽度是否超出 240px（现：全部在版面内）
│   └── preview.py          用同一套布局常数出 PNG 预览
└── preview/ui-preview.png  排版预览（PIL 复刻，不是真机截图）
```

## 编译

```
Flash: 1,137,275 / 3,342,336 字节（34.0%）
RAM:      51,372 /   327,680 字节（15.7%）
bin:     1,166,176 字节
```

内存余量够，后续填功能模块不用先砍字库。

## 字库

`tools/genfont.py` 把 `TEXTS` 里所有界面文案拆字去重，用 wqy-zenhei 16px 渲染，二值化阈值 130，超框的缩放到 16x16 居中。输出按码点升序的 `CnGlyph{uint16 cp; uint8 bmp[32]}` 表，`cnFind()` 二分查找，每行 2 字节 MSB 在左。

174 字 × 34 字节 = 5,916 字节，上限 15KB 没有压力。少了"约 250-300 字"是因为实际文案只用到 118 个不同的字，多留了 56 个字给后续页面。缺字会画空心方块，`check_glyphs.py` 能在编译前拦住。

## 页面

主菜单：12 张卡环形轮播，中间 106x88 完整显示（圆角 10、2px 彩边、顶部 16px 半透明色带、24px 几何图标、底部中文名），左右邻卡 90x74 压暗 45% 不带文字，150ms ease-out 缓动，每帧全屏重绘，底部 12 个圆点。

设置：屏幕亮度、音量、界面主题、开机自启、关于本机，上下选、左右调，亮度/音量改完立刻生效，ESC 退出时写 NVS。关于页给型号、固件版本、存储、内存、电量。

自检：WiFi 芯片、存储卡、姿态传感器、麦克风、电池、键盘六项，显示通过/失败/跳过，OK 重跑。SD 项无卡时显示"未检测到"。

占位：其余 9 项进页显示"开发中"+ 模块名；其中 5 项依赖存储卡，无卡时卡片灰显并加"无卡"角标，进页显示"未检测到存储卡"。

## 无卡降级

SD 走独立 SPI（SCK40/MOSI14/MISO39/CS12，与 M5Unified 板级表一致），只在换页和自检时探测一次，两次探测至少隔 2 秒，失败调 `SD.end()` 释放总线。插卡后不重启，下次进页即生效。

## 输入

`In_I2C.scanID(0x34)` 探到 TCA8418 就用 TCA8418 读者，探不到注入 GPIO 矩阵读者。中断只置标志位，`kbdTick()` 每帧连调 8 次 `updateKeyList()` 排空 FIFO。按键做边沿检测，长按 400ms 后每 120ms 重复。键位：`` ` `` 返回、fn+`;` 上、fn+`,` 左、fn+`.` 下、fn+`/` 右、回车确认。

## 和规范不一致的三处

1. **屏幕用 M5GFX，不是 TFT_eSPI。** ADV 的屏幕引脚、SPI 通道、上电时序都在 M5GFX 里按板型适配好了，TFT_eSPI 要自己写 User_Setup，配错就是黑屏，而我没有板子验证。M5GFX 同样是逐像素直接绘制，没有引 GUI 框架。绘制调用全在 `ui.cpp`，要换回 TFT_eSPI 只动这一个文件。
2. **状态栏/提示条各 16px**（规范 13/15px）。16x16 汉字塞进 13px 会切掉上下笔画，两处各让 1~3px。改回原尺寸只需动 `ui.h` 里 `STATUS_H` / `HINT_H`。
3. **自检用 M5Unified 的 `isEnabled()`** 判 IMU/麦克风，没有逐芯片读 ID；电池取 `getBatteryLevel()`。

## 还没做

- 9 个功能模块全是空壳，没有任何扫描/攻击/红外/文件逻辑（任务要求留空）。
- SD 无卡时 `SD.begin` 单次阻塞多久没实测，代码只做了节流和失败释放。
- 界面主题只存了值，没有第二套配色。
- 时间用 `__TIME__` + `millis()` 推算，没有 RTC/NTP 校时。
- 键位映射按 Cardputer 惯例写的，没在 ADV 上按过。
- 中文输入法、SD 热插拔中断检测、音量实测都没做。

## 复现

```
cd /opt/data/firmware/adv_ui
export PLATFORMIO_CORE_DIR=/opt/data/home/.platformio
export PATH=/opt/data/cache/pioenv/bin:$PATH
export HTTPS_PROXY=http://127.0.0.1:7890
pio run -e cardputer_adv
```
改文案 → 改 `tools/genfont.py` 的 `TEXTS` → `/usr/local/bin/python3 tools/genfont.py` → 重新编译。注意用 `/usr/local/bin/python3`（自带 PIL），pioenv 里的 python 没有 Pillow。