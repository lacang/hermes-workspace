---
permalink: vault/03-research/设备/cardputer-固件源码精读/06-d4rkmen-plai
title: 06-d4rkmen-plai
type: note
---

# 06 d4rkmen/plai

- star 203 / license GPL-3.0 / 最后提交 2026-07-27 / main / 仓库约 200MB（含 LGFX 字体）
- 本地路径 /opt/data/cache/scratch/fwstudy/d4rkmen_plai/plai-main
- 阅读范围：main/main.cpp 全文（115 行）、main/hal/hal.h 全文（277 行）、hal_config.h 1-40、apps/apps.h、hal/keyboard/keyboard_reader.h 全文、keyboard.h 1-120、keyboard.cpp grep、apps/launcher/launcher.cpp 1-90、settings/settings.cpp 1-40 + grep（NVS/分区/导入导出）、utils/theme/theme_define.h 尺寸宏
- 没读完的：mesh_service.cpp(4327)、app_nodes.cpp(4707)、其余 apps、LovyanGFX 组件本体

## 1) 仓库定位
**Meshtastic 客户端（LoRa 对讲/节点地图）跑在 Cardputer 上**，基于 mooncake 框架 + LovyanGFX，是"把成熟框架当骨架、自己只写业务"的最佳样本；同时是唯一一个把 **键盘做成策略模式（两代硬件两个 Reader）** 的仓库。

## 2) 目录与模块划分（最标准的 ESP-IDF 组件化）
```
main/
  main.cpp              # 115 行：settings.init → hal.init → mooncake.init → installApp(...)
  hal/                  # 硬件抽象：hal.h + hal_cardputer.cpp + keyboard/ + display/ + radio/...
    keyboard/
      keyboard_reader.h          # 抽象接口 IKeyboardReader
      keyboard_reader_tca8418.cpp # ADV：TCA8418（248 行）
      keyboard_reader_iomatrix.cpp# 老款：GPIO 矩阵（96 行）
      tca8418_driver.cpp         # 寄存器级驱动（316 行）
  apps/                 # 每个 app 一个目录（launcher / app_nodes / app_channels...）
  mesh/                 # 协议层（packet_router / node_db / mesh_service）
  settings/             # 声明式设置表 + NVS + SD 导入导出
components/             # mooncake / LovyanGFX / Nanopb（第三方以组件形式内嵌）
partitions.csv  nvs.csv
```

## 3) UI 架构
- 沿用 mooncake 的 **App 生命周期 + 双 canvas**：`_canvas`（主区）+ `_canvas_system_bar`（系统条），`canvas_update()` 只推主区、`canvas_system_bar_update()` 只推状态条（`hal.h:168-177`）。
- 睡眠时**直接跳过推送**（`if (!_display_sleeping)`），而不是画完再关屏——省 SPI 与 CPU。
- 菜单/图标仍是 mooncake 的 smooth_menu（`ICON_WIDTH 48 / GAP 20 / MARGIN_TOP 20`，`theme_define.h:42-45`），与 M5 官方 UserDemo 同源。
- 字体用 LovyanGFX 内置 + efontCN（`components/LovyanGFX/.../lgfx_efont_cn.c` 19 万行），中文靠 efont，不用自己拼点阵。
- 设置页是**声明式生成**的：每个 group 一张表（名称/类型/默认/最小/最大/说明），UI 自动渲染（`settings.cpp:34-100` 起）。加一个设置项＝加一行，不写 UI 代码。

## 4) 输入处理（架构最干净的一份）
- **策略模式**：`KeyboardReader` 纯虚接口只有 `init()/update()/keyList()` 三个方法（`keyboard_reader.h:38-71`），两种硬件各实现一份：
  - `TCA8418KeyboardReader`：ADV，I2C + INT 引脚，`setNotifyTask()` 用 `xTaskNotifyFromISR` 唤醒键盘任务
  - `IOMatrixKeyboardReader`：老款，GPIO 扫描
- 运行时自动探测：先试 TCA8418，成功打 `TCA8418 initialized successfully - using CARDPUTER_ADV mode`，失败回退矩阵（`keyboard.cpp:29-50`）。
- 上层 `Keyboard` 类维护**按下集合 + 维度时间**（`set_dim_time`、`setDimmed`、`setDimmedCallback`），超时自动熄屏，任意键唤醒（`launcher.cpp:39-57`）。
- 上层提供 `keysState()`（word/hid_keys/modifier/del/enter/fn）与按键 repeat（`utils/ui/key_repeat.h`），业务 app 不碰寄存器。
- 没有任何全局 `volatile bool NextPress` 之类的散装标志——事件在 `Keyboard` 内聚，app 主动查询状态。

## 5) 配网
- 有 `HAL_USE_WIFI` 开关（Kconfig），launcher 的 `onCreate` 里：`wifi()->init()` 成功且设置项 `wifi.enabled` 为真才 `connect()`（`launcher.cpp:59-69`）。
- 连接/配网细节在 `hal/wifi`（本次未细读），从设置表看有 SSID/密码/enabled 三组键，存 NVS namespace `wifi`。
- Meshtastic 的主链路不是 WiFi 而是 LoRa（`radio()` 为空直接弹错误框并重启，`launcher.cpp:73-78`）——这告诉你**外设缺失时的处理策略：能降级就降级，核心外设缺失就明确报错重启**。

## 6) 存储与配置
- **声明式设置表**：`SettingGroup_t{name, nvs_namespace, items[]}`，每项 `{key, label, type, default, current, min, max, description}`（`settings.cpp:32-100`）。UI、NVS 读写、SD 导入导出全部由这张表驱动。
- NVS 分区**按优先级查找**：`{"nvs", "apps_nvs", nullptr}`（`settings.cpp:27`），主分区没有就换备用分区，`nvs_flash_init_partition` 失败会 `nvs_flash_erase_partition` 重来（`:727-733`）——量产设备防"分区表变了导致 NVS 打不开"的实用做法。
- 支持 **SD 卡导入/导出** `settings.txt`（`settings.cpp:584-632`），配置文件可备份、可批量刷。
- 分区表另有 `apps_nvs`，给"每个 app 独立 namespace"预留。

## 7) 库与版本
- ESP-IDF + `idf_component.yml`；第三方库以 `components/` 内嵌（mooncake、LovyanGFX、Nanopb），**版本随仓库锁定**，`dependencies.lock` 记录解析结果。
- 功能裁剪走 **Kconfig**（`hal_config.h` 把 `CONFIG_HAL_USE_*` 映射成 `HAL_USE_*`），`idf.py menuconfig` 可关掉 I2C/显示/键盘/喇叭/GPS 等组件——同一份代码能给不同硬件裁剪。
- 板型 `BoardType::AUTO_DETECT` 运行期识别（`hal.h:72`）。

## 8) OTA
- 未在本次阅读范围内看到 OTA 实现（`grep -i ota main/` 无源码命中，仅 `partitions.csv` 有 app 分区）。Mesh 固件升级通常走 LoRa/蓝牙差分，不在 Cardputer 侧做 HTTP OTA。

## 9) 值得抄的三条
1. **`KeyboardReader` 策略接口**（`keyboard_reader.h:38-71`）：两代 Cardputer 键盘差异被关在一个 73 行头文件后面，上层永远只看到 `keyList()`。换硬件＝加一个 reader，不动业务。
2. **声明式设置表**（`settings.cpp:32-100`）：设置项是数据不是代码，UI/NVS/导入导出全自动。项目里 200+ 个设置项也没变成 200 段重复代码。
3. **NVS 分区回退 + 失败自动擦除重建**（`settings.cpp:727-733`）：换分区表/刷机后 NVS 版本不兼容导致启动崩溃，这一招能自愈。

## 10) 不值得抄的地方
- 依赖 mooncake 全家桶（mooncake + LovyanGFX + efont 字体表），flash 占用巨大（仓库 200MB，固件也接近 4MB 分区上限），**8MB 无 PSRAM 的板子上这是重装**；自己写小固件别背这套。
- 单 app 动辄 4000+ 行（app_nodes.cpp 4707），mooncake 框架没有强制拆分。
- 大量 `#if HAL_USE_*` 预处理散落在业务代码里，Kconfig 裁剪的代价是可读性。