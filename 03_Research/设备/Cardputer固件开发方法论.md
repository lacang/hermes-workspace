---
permalink: vault/03-research/设备/cardputer-固件开发方法论
title: Cardputer固件开发方法论
type: note
---

# Cardputer 固件开发方法论（ADV / ESP32-S3FN8 / 8MB / 无 PSRAM / 240x135）

版本 v1.0，2026-11-22。来源分两类，全文用 **[A]**（从 10 个仓库源码读出来的）和 **[B]**（外部公开规范/文档）标注；冲突单列在第 10 节。

配套材料：
- 逐仓库精读 `03_Research/设备/Cardputer固件源码精读/01..10-*.md`
- 外部规范摘录 `03_Research/设备/外部方法论摘录.md`

---

## 0. 一句话总纲

**先用公式算出"这一屏能放几行几列"，再让数据去填；输入只暴露六个语义动作；阻塞操作后必须冲刷键盘队列；配置三层分离；升级与自检当成一等公民。**

这四条分别解决"手算 y 坐标""硬件换代""按键积压/闪烁""改一个参数要重编译""砖了不知道为什么"。

---

## 1. 工程骨架

### 1.1 目录（推荐，源自 [A] plai 的 hal/apps 分层 + 05 的文件粒度）

```
src/
  main.cpp              # ≤150 行：只做 init 顺序 + 主循环 + 状态机
  board/
    board.h             # 引脚/屏幕/键盘/音频常量（唯一硬件真相）
    board_adv.cpp       # ADV 实现：TCA8418 + ST7789 + ES8311 + BMI270
    board_v11.cpp       # 老款实现（可选，未来兼容）
  ui/
    layout.h            # 网格公式与常量（见第 3 节）
    screen_list.cpp     # 列表页
    screen_grid.cpp     # 宫格页
    widget_statusbar.cpp
  input/
    keymap.h            # 键码 → 字符/动作映射表
    keyboard.cpp        # TCA8418 驱动 + 事件队列
  net/
    wifi_manager.cpp    # 状态机：扫描/匹配/连接/退避/失败原因
    provisioning.cpp    # SoftAP 门户
  store/
    settings.cpp        # NVS 封装（延迟 commit）
    config_file.cpp     # SD/LittleFS 的 JSON 配置
  app/
    app.h  app_launcher.cpp  app_settings.cpp ...
  diag/
    selftest.cpp        # 开机自检
    ram_profile.cpp     # 阶段内存打点
```

依据：`d4rkmen/plai` 的 `main/main.cpp` 只有 115 行，硬件全在 `main/hal/`，业务全在 `main/apps/` **[A]**；`Lewis-Peter` 把键盘独立成 `src/keyboard_adv.cpp`（188 行）、内存打点独立成 `ram_profile.*` **[A]**。

### 1.2 配置三层（源自 [A] 05 的 `config.h` + `config_local.h`）

```cpp
// config.h —— 编译期默认值，全部 #ifndef 可覆盖
#ifndef CFG_WIFI_SSID
#define CFG_WIFI_SSID ""
#endif
#ifndef CFG_BRIGHTNESS
#define CFG_BRIGHTNESS 128
#endif

// config_local.h —— 个人覆盖，gitignore，构建时探测
#if __has_include("config_local.h")
#include "config_local.h"
#endif
```

第三层是运行期 NVS（用户改的设置）。三层界限：**改代码默认值 → config.h；改我这台的偏好 → config_local.h；用户在屏幕上改 → NVS**。
反例：`M5Cardputer-UserDemo` 把 WiFi 默认值写成 `"6"/"6"` 硬编码在 `wifi_connect_wrap.c:21-22` **[A]**。

### 1.3 依赖 pin（源自 [A] 05 + [B] PlatformIO）

- 平台与框架写精确版本：`platform = espressif32@7.0.1`、`framework-arduinoespressif32@3.20017.241212`。
- 库写精确版本，**升级前先量化**：05 的实测表显示 FastLED 小版本升级 RAM +6.3KB / Flash +375KB、M5GFX 升级让整屏刷新从 6.5ms 变 13ms **[A]**。
- 永远不要写裸 git URL：08 的 `M5Cardputer=https://github.com/m5stack/M5Cardputer` 无法复现 **[A]**；PlatformIO 官方也只保证 `owner/lib@^1.3.8` 这类描述符的语义 **[B]**。
- `build_src_flags = -Wall -Wextra` 只作用于自己代码，不要污染第三方库日志 **[A]**。

### 1.4 分区表（8MB 推荐）

| 名称 | 类型 | 大小 | 用途 |
|---|---|---|---|
| nvs | data/nvs | 0x6000 (24K) | 设置、WiFi 列表 |
| otadata | data/ota | 0x2000 | OTA 状态 |
| ota_0 | app | 0x2F0000 (2.9M) | 固件 A |
| ota_1 | app | 0x2F0000 (2.9M) | 固件 B |
| assets | data/spiffs | 0x200000 (2M) | 图片/语音/字体 |
| 余量 | — | ~0.1M | 预留 |

依据：`lichen79/xiaozhi-cardputer-adv` 的 `partitions/v2/8m.csv` 就是 nvs/otadata/两个 2.9M app + 2M assets **[A]**。

---

## 2. 硬件引脚表（ADV，交叉验证）

两个独立仓库（`04` 的 `boards/cardputer/config.h:21-57`、`05` 的 `config.h`、`10` 的 `boards/m5stack-cardputer/interface.cpp`）给出一致结果 **[A]**：

| 功能 | 引脚/参数 |
|---|---|
| 屏幕 ST7789 | MOSI 35 / SCK 36 / DC 34 / CS 37 / RST 33 / BL 38；240x135；offset (40,55)；swap_xy；SPI 40–80MHz |
| 键盘 TCA8418 | I2C SDA 8 / SCL 9，地址 **0x34**，INT 11（上升沿是假中断，只认下降沿） |
| 音频 ES8311 | I2C SDA 8 / SCL 9，地址 0x18；I2S BCLK 41 / WS 43 / DOUT 42 / DIN 46；**MCLK 不用**（芯片从 BCLK 派生）；PA 硬件常开 |
| IMU BMI270 | I2C 0x68（SA0 接地） |
| SD | CS 12 / MISO 39 / MOSI 14 / SCK 40 |
| 红外 | GPIO 44 |
| 电池 ADC | GPIO 10 |

注意：`awesome-m5stack-cardputer` 描述的是 **1.1 版**（PDM 麦克风、NS4168 功放、无 IMU）**[B]**，不能拿来配 ADV。ADV 的 ES8311 如果把 MCLK 设成 GPIO43，会和 LRCLK 抢脚导致没声音——`10` 的 `interface.cpp:97` 有明确注释 **[A]**。

---

## 3. UI 层：把"手算 y"换成公式

这是本次最核心的一节，直接回应"一行一行手算 y 坐标"的问题。

### 3.1 三种布局的取舍（[A] 10 个仓库的分布）

| 布局 | 代表仓库 | 一屏信息量 | 适合 |
|---|---|---|---|
| 横向图标列表（选中居中放大） | 01 M5 官方、06 plai | 4–5 个 | 应用启动器 |
| 2 列卡片宫格 + 字母直达 | 03 Sparks | 8 个 | 应用多、要快 |
| 单图标轮播 | 07 MicroHydra | 1 个 | 极简、要好看 |
| 竖向列表 + 分页 | 09 GameStation、10 Bruce | 4–6 行 | 设置、文件 |

**结论**：启动器用 03 的"2 列卡片 + 字母键直达"，设置/文件用 09 的"竖向列表 + 分页"，不要自创。

### 3.2 240x135 的网格公式

先定三条基准线（源自 03 的 `include/app_header.h:6-26` 与 09 的 `TOP_BAR_HEIGHT 30`）**[A]**：

```c
#define SCREEN_W 240
#define SCREEN_H 135
#define STATUS_H 14          // 顶栏：8px 字 + 上下各 3px
#define HINT_H   12          // 底栏按键提示（可省）
#define CONTENT_Y  STATUS_H
#define CONTENT_H  (SCREEN_H - STATUS_H - HINT_H)   // = 109
```

**(a) 宫格（推荐 2 列 × 4 行 / 8 项）** —— 03 的实测常量，正好铺满：

```c
#define GAP_X 8
#define GAP_Y 4
#define CARD_W ((SCREEN_W - 2*5 - GAP_X) / 2)     // (240-10-8)/2 = 111
#define CARD_H 22
#define ORIGIN_X 5
#define ORIGIN_Y STATUS_H                          // 14
// 行数 = (CONTENT_H - 3*GAP_Y) / (CARD_H + GAP_Y) = (109-12)/26 = 3.7 → 3 行
// 若把 STATUS_H 压到 12、GAP_Y 压到 3： (111-9)/25 = 4.08 → 4 行（03 用 28px 顶栏仍放 4 行，
// 是因为它的 CARD_H=22、GAP_Y=4 且底栏与最后一行重叠显示页码圆点）
```

经验值：**2 列 × 4 行、卡片 111x22、间距 8x4** 是 03 在真机上验证过的组合 **[A]**。

**(b) 竖向列表** —— 09 的公式（`CardputerView.cpp:265-290`）**[A]**：

```c
#define ROW_H  (FONT_H + 4)                  // 8px 字 → 12；16px 字 → 20
#define LIST_ROWS ((CONTENT_H - 2*2) / ROW_H) // 8px: 8 行；16px: 5 行
// 分页而不是逐行滚动：
int startRow = sel / LIST_ROWS * LIST_ROWS;
int y = CONTENT_Y + (i * ROW_H);
drawRoundRect(5, y, SCREEN_W-13, ROW_H-4, 3, sel==i ? ACCENT : BG);
```

Bruce 的写法更通用（`display.cpp:944-949`）**[A]**：

```c
int rowHeightPx = FM * LH + 4;                  // 字高倍数*行高 + 4
int fitRows = (tftHeight - 2*10) / rowHeightPx; // 能放几行算几行，再分页
```

**(c) 3 列小宫格（需要 12+ 项时）**：

```c
#define CELL_W ((SCREEN_W - 2*6 - 2*6) / 3)   // (240-12-12)/3 = 72
#define CELL_H 30
#define CELL_Y (STATUS_H + 6)
// 3 列 x 3 行 = 9 项，占 6+72*3+12 = 234 宽、6+30*3+12 = 108 高
```

### 3.3 字号与 efontCN 的边界

| 用途 | 字号 | 说明 |
|---|---|---|
| 状态栏/提示 | M5GFX Font0（8px） | ASCII，零成本 |
| 列表正文/卡片标题 | 8px ASCII 或 12px 中文 | 中文用 12px 点阵子集 |
| 页面大标题 | 16px（efontCN_16 或 16px 点阵） | 一屏最多 1 行 |
| 大数字/时钟 | 24–32px 缩放 | 用 `setTextSize()` 缩放 8px 字，或单独点阵 |

**efontCN 使用边界**（实测 [A]：01 的 `main/apps/utils/theme/`、03 的 `src/`、05 的 `src/` 都引了 `efontCN_16`；06 用的是 LovyanGFX 自带 efont 子集）：
- efontCN_16 的 GB2312 级字库放 flash 约 **200–300KB（估算，未上板实测）**；ADV 的 app 分区 2.9MB，**全字库会吃掉约 10%**，且每个中文字渲染要 16x16x2 的临时缓冲。
- 正确用法：**只在标题/菜单名用 16px，正文用 8px ASCII**；中文界面要么做**子集字库**（只打包用到的 300–800 字，约 20–50KB），要么用 **12px 点阵 + 手工字模**。
- 反例：把 16px 中文当正文/列表字体用——一屏 5 行就得 5 次字模查表，且行高从 12 涨到 20，行数直接少一半。03 的做法是列表正文 8px ASCII、只有标题/中文项才用中文字模 **[A]**。

### 3.4 刷新策略（240x135 的关键）

三种方案，按 RAM 预算选：

1. **分区 canvas（RAM 最省）**：01 的做法，主区 204x109 + 键盘条 36x135 + 状态条 204x26，各自 `pushSprite` **[A]**。总 RAM ≈ 204*109*2 + 36*135*2 + 204*26*2 ≈ 44.5K + 9.7K + 10.6K = **64.8KB**（和整屏一样，但可以只分配主区）。
2. **整屏 canvas（最简单）**：05/08 的做法，`M5Canvas` 240x135x16 = **64.8KB**，`pushSprite` 一次推完，无闪烁 **[A]**。05 还把它凑到 TLSF 整档大小避免碎片（`globals.cpp:116-134`）**[A]**。
3. **无 canvas，脏矩形直绘**：03/09/10 的做法，只重绘变化的行/卡片，零额外 RAM，但要自己管"擦干净" **[A]**。

**推荐**：默认方案 3（零 RAM），需要平滑动画/整屏切换时临时分配方案 2 的 canvas，用完 `deleteSprite()`。
**绝不要**：同时开整屏 canvas + HTTPS + BLE。KyleBing 的实测门槛是"HTTPS 需 Free≥48KB 且 MaxAlloc≥24KB"，整屏 canvas 一占就没戏 **[B]**。

**选中态三种画法**（[A]）：
- 反色/换底色（01、03、10）——最省，适合列表；
- 描边矩形（09）——低功耗屏上最清楚；
- 放大图标 + 换尺寸（01 的 48→64）——好看但需要两套位图或矢量图标。
- **更好的是 08 的矢量图标**：在 32x32 逻辑坐标里画，`px(v)=x+v*s/32` 缩放到任意尺寸，选中态直接换 `s`，不占 flash、不要第二套图 **[A]**。

### 3.5 LVGL 值不值得上

| 项 | 成本（240x135 / 无 PSRAM） |
|---|---|
| Flash | 内核 + 默认主题 + 字体 ≈ **180–260KB** |
| RAM | 显示缓冲 240x20x2 = **9.6KB**（单缓冲 20 行，04 的配置）+ 对象/样式 ≈ **15–25KB** |
| CPU | 单缓冲 20 行 + DMA 可跑到 30fps 级；整屏 `full_refresh` 在 8MB 无 PSRAM 上会掉帧 |
| 学习/调试 | 需要理解 `lv_obj`/style/layout/事件，排错靠日志，不能直接 `printf` 坐标 |

**[B]** LVGL 官方给的 Grid/Flex 确实是"手算坐标"的正统解：3 列 `LV_GRID_FR(1)` + `pad_column 4` 就得到自适应宫格 **[B]**；04 也验证了 240x135 上 LVGL 单缓冲 20 行 + DMA 可行 **[A]**。

**结论**：
- 如果 UI 只是"列表 + 弹窗 + 设置页"（本项目现状）→ **不上 LVGL**，用第 3.2 的公式 + 手写分页，代码量 < 500 行，RAM 0 额外开销。10 个仓库里 9 个都这么做 **[A]**。
- 如果要做"滚动列表、富文本、触摸、复杂动画、多语言"→ 上 LVGL，预算：**flash +250KB、RAM +30KB、开发时间 +3 天**，并且必须用 04 的缓冲配置（20 行、单缓冲、`buff_spiram=0`）。

---

## 4. 交互层：按键状态机模板

### 4.1 分层（源自 [A] 02/06/05 的共同结论）

```
TCA8418 寄存器 ──► Keyboard（FIFO 排空、粘滞修饰键、Fn 层）
                        │
                        ▼ 六个语义动作
        NEXT / PREV / UP / DOWN / SELECT / BACK  (+ 文本字符流)
                        │
                        ▼
                  页面/选择器（只认动作，不认键码）
```

02 用 `UseTCA8418` 开关同时支持两代硬件 **[A]**；06 把它做成 `KeyboardReader` 策略接口（`keyboard_reader.h:38-71`），TCA8418 与 GPIO 矩阵各一个实现 **[A]**。

### 4.2 模板（可直接用）

```cpp
// keyboard.h —— 只暴露语义，不暴露寄存器
enum class Key { None, Up, Down, Left, Right, Select, Back, Char };
struct KeyEvent { Key key; char ch; bool repeat; };

class Keyboard {
public:
  void begin();                 // I2C + KP_GPIO 配置 + 清 FIFO
  // 主循环每帧调用一次；把所有积压事件转成"本帧新按下"的语义事件
  bool poll(KeyEvent& out);
  void flush();                 // 阻塞操作后必调（见 4.3）
  void setRepeat(bool on);      // 列表页开，文本页关
private:
  static constexpr uint32_t REPEAT_START_MS = 350;  // 02/10 的实测值
  static constexpr uint32_t REPEAT_MS       = 150;
  bool selDown_ = false;        // 选中键上一帧状态（边沿检测）
};
```

```cpp
// keyboard.cpp 关键实现
void Keyboard::begin() {
  // 复用 M5.In_I2C，不要自己 Wire.begin（05 的注释：避免两个 I2C 主机）
  tca_.begin(0x34, &M5.In_I2C);
  // ADV：KP_GPIO1=0x7F, KP_GPIO2=0xFF, KP_GPIO3=0x00 → 4x14
  // 先排空 FIFO，再清 INT_STAT（否则第一个键会丢）
}

bool Keyboard::poll(KeyEvent& out) {
  uint8_t n = readReg(REG_KEY_LCK_EC) & 0x0F;   // 待处理事件数
  while (n--) {
    uint8_t ev = readReg(REG_KEY_EVENT_A);
    bool down = ev & 0x80;
    uint8_t code = ev & 0x7F;
    // 1) 更新按下集合（支持组合键）
    // 2) Fn/Shift 层查表（02 的 sticky 修饰键：单击锁定，再点解锁）
    // 3) 方向键软件 repeat：按下 350ms 后每 150ms 补发
  }
  // 4) SELECT 边沿检测：只有 selDown_ 由 false→true 才产生一次 Select
  return popEvent(out);
}

void Keyboard::flush() {
  uint8_t n = readReg(REG_KEY_LCK_EC) & 0x0F;   // 只读不处理，丢弃
  while (n--) readReg(REG_KEY_EVENT_A);
  selDown_ = false;
}
```

### 4.3 四条硬规则（每条都有出处）

1. **INT 只置标志，FIFO 在任务里一次排空**。02 的注释明说"一次只处理一个事件会让连点堆积、延迟回放" **[A]**；07 也是先读事件数再循环排空 **[A]**。
2. **TCA8418 的 INT 只认下降沿**。02 注释：上升沿是清 INT_STAT 引起的假中断，会把长按状态提前复位 **[A]**。
3. **任何阻塞操作（WiFi 连接、扫描、SD 写、OTA）后必须 `flush()`**。05 的 `kbd::flushEvents()`、09 的 `flushInput(ms)` 是同一个结论，两个独立项目都踩过 **[A]**。不刷的后果：阻塞期间积压的按键在下一帧灌进 UI，表现是"闪一下跳了 3 页"或者"卡死"。
4. **导航只处理行列索引，不处理坐标**。01 用 `getKeyNum() = y*14+x+1`、03 用 `(col,row)`、04/06 用 `keyList()` **[A]**；坐标只在绘制层出现。

### 4.4 菜单交互的两条社区惯例

- **字母键直达 + 方向键翻页**（03 的 `MENU_ITEMS[].key`，`main.cpp:118-142`）**[A]**：56 键设备用九宫格光标是浪费。
- **`;,./` 当方向键、`` ` `` 当 ESC**（07 的 `ext_dir_dict`、08 的 `KEY_ARROW_*`）**[A]**：两个独立项目一致，说明这是社区默认约定。再配合 Fn 层映射（05：Fn+; . , / → 方向，Fn+Tab → Esc）**[A]**。

---

## 5. 网络层

### 5.1 状态机（把 02/03/05 的做法合并）

```
BOOT
 ├─ 有已知 SSID？ ──否──► PROVISION（SoftAP 门户，等用户配）
 └─是
     ▼
   SCAN（异步，不阻塞主循环）
     ▼
   MATCH（按 RSSI 匹配已知列表；记录 channel + BSSID）
     ▼
   CONNECT（WiFi.begin(ssid, pwd, channel, bssid)）
     ├─ 成功 → GOT_IP → 关闭 AP → 记录 RSSI
     └─ 失败/超时 → FAIL(reason) → 退避 2s/5s/10s/30s → 回 SCAN（≤3 次）
                                              └─ 仍失败 → PROVISION（可选）
```

### 5.2 开机自动扫描并匹配已知 SSID（源自 [A] 02/03）

- 已知列表存 **NVS 里一个 JSON 数组**（02 的 `{"wifi":[{"ssid","pwd"}...]}`），支持多网络、同 SSID 去重 **[A]**。
- 密码加密存：02 用 `wifi_crypto` 设备绑定加密 **[A]**；小项目可先明文但要标注风险。
- **扫网后必须先 `WiFi.disconnect(false)` + `delay(settle)` 再 `begin`**，否则射频还在 scan 态，会报 NO_SSID **[A]**（03 的 `app_wifi.cpp:932-935`）。
- **用 channel + BSSID 定点关联**比只给 SSID 稳，重试时扫网结果可能已清空，要缓存 **[A]**（03 的 `app_wifi.cpp:910-916`）。
- 连接期间周期性重发 `begin`（03 的 `WIFI_JOIN_RETRY_MS`），因为关联可能被异步 disconnect 打断 **[A]**。

### 5.3 失败原因上报（03 做到了，其他人没有）

```cpp
switch (WiFi.status()) {
  case WL_CONNECT_FAILED:  show("wrong password?"); break;   // 认证失败
  case WL_NO_SSID_AVAIL:   show("AP not found");    break;   // 扫到了但连不上
  default:                 show("timed out, AP no response"); break;  // 超时
}
```

依据 `KyleBing/app_wifi.cpp:1148-1156` **[A]**。**三个原因对应三种用户动作**：改密码 / 走近一点 / 重启路由。只报"连接失败"等于没报。

### 5.4 SoftAP 门户（可选，但要有）

- 触发：无已知 SSID、或连续 3 次失败、或用户长按 Fn+Esc。
- 做法：`WiFi.softAP(ssid, pwd, 6, 0, 4, false)`（10 的 `wifi_common.cpp:143`，通道 6、最多 4 客户端）**[A]**，起一个极简 HTTP 服务：`GET /` 返回扫描列表 + 表单，`POST /save` 写 NVS 后 `ESP.restart()`。
- 屏幕同时显示 AP 名/密码/二维码文字（不要二维码图片——用户扫码困难，直接显示 SSID+密码更实用）。

### 5.5 NVS 里存什么（[B] + [A]）

- `wifi/list`：JSON 数组（≤4 个网络，每个 ssid ≤32 + pwd ≤64）。
- `wifi/last`：上次成功的 SSID。
- `sys/brightness`、`sys/volume`、`sys/theme`、`sys/tz`。
- **不要**把证书、大 JSON、图标放 NVS：key 限 15 字符、字符串限 4000 字节、大块应放 LittleFS **[B]**。
- 设置写入用 04 的模式：**改内存 + 标记 dirty，退出设置页或 30s 空闲才 `nvs_commit()`** **[A]**（`settings.cc:12-19`）。

---

## 6. 升级层：OTA 与插线刷的分工

| 场景 | 通道 | 说明 |
|---|---|---|
| 日常功能更新 | **OTA（A/B 双槽）** | 用户不拆机；失败能回滚 |
| 分区表变更 / 换框架 / 救砖 | **USB 插线刷** | `esptool.py write_flash` 或 M5Burner |
| 资源包（图片/语音）更新 | 单独写 assets 分区 | 不必重刷 app |

OTA 必须做的三件事（源自 [A] 04 的 `ota.cc:243-340`）：
1. **写前比对版本**：读 512B 的 `esp_app_desc_t`，版本相同就跳过，避免无意义重刷。
2. **顺序写**：`esp_ota_begin(..., OTA_WITH_SEQUENTIAL_WRITES)` + `esp_ota_write` 循环，边下边写，不在 RAM 里攒整个固件（无 PSRAM 必须这样）。
3. **首次启动转正**：新固件起来后检查 `esp_ota_get_state_partition()==ESP_OTA_IMG_PENDING_VERIFY`，自检通过才 `esp_ota_mark_app_valid_cancel_rollback()`；否则下次重启自动回滚 **[A]**。

**触发方式**：设置页"检查更新" + 开机静默检查（带随机延迟，避免所有人同时打服务器）。

---

## 7. 自检层：开机自检清单

源自 [A] 05 的 `bootSelfTest()`（`main.cpp:1018-1050`），按 ADV 硬件补全：

| # | 项 | 方法 | 失败表现 |
|---|---|---|---|
| 1 | SoC / flash | `ESP.getChipModel()`、`ESP.getFlashChipSize()`，应为 ESP32-S3 / 8MB | 红字 + halt |
| 2 | PSRAM | `psramFound()` 应为 false | 若为 true 说明板子不是 ADV |
| 3 | 屏幕 | 填色 + 画四角标记 + 读回 `getRotation()` | 黑屏则只能靠串口 |
| 4 | 键盘 | I2C 扫 0x34，读 `KEY_LCK_EC` 是否可读 | "Keyboard: FAIL 0x34" |
| 5 | IMU | 扫 0x68，读 `CHIP_ID` 应为 0x24 | "IMU: FAIL" |
| 6 | 音频 | 扫 0x18（ES8311），试写寄存器回读 | "Audio: FAIL 0x18" |
| 7 | SD | `SD.begin(12)` + 列根目录 | "SD: no card"（可降级） |
| 8 | WiFi | `esp_wifi_init` 后 MAC 非全 0/FF | "WiFi: FAIL" |
| 9 | 电池 | ADC 读数换算电压，<3.4V 提示充电 | 黄字警告 |
| 10 | 堆 | Free / MaxAlloc / MinFree 三项打点 | 显示在自检页底部 |

**展示方式**：逐项打点（1 秒内完成），失败项红底白字停留 3 秒，全部通过则 0.5 秒后进主界面；同时把结果写进 `diag/last_boot`（NVS），设置页可回看。
**配套**：`bctrail` 面包屑——在 RTC 内存（`RTC_NOINIT_ATTR`）里记"启动到第几步"，死机重启后先读它，就能知道是卡在屏幕还是 WiFi **[A]**（05 的 `bctrail.*`）。

---

## 8. 十条硬规矩（每条注明出处）

1. **布局先算行数再画**：`rows = (H - 2*margin) / (fontH + gap)`，任何列表/宫格都这么写，禁止逐项手算 y。 —— [A] 10 Bruce `display.cpp:944`；09 `CardputerView.cpp:280`。
2. **一屏之内只用一套常量**：顶栏高、行高、间距、圆角集中在 `layout.h`，页面里不出现魔法数字。 —— [A] 03 `app_header.h:6-26`；01 `theme_define.h`。
3. **键盘只暴露六个语义动作**，页面代码永不出现键码。 —— [A] 02 `mykeyboard.cpp`；06 `keyboard_reader.h:38-71`。
4. **阻塞操作后 `flush()` 键盘队列**。 —— [A] 05 `keyboard_adv.cpp:93`；09 `CardputerInput.cpp:60`。
5. **TCA8418 用 INT + FIFO 排空，INT 只认下降沿**。 —— [A] 02 `interface.cpp:8-11,136-139`。
6. **配置三层（默认/本地覆盖/NVS），代码里不许出现别人的 SSID 密码**。 —— [A] 05 `config.h:1-11`；反例 01 `wifi_connect_wrap.c:21`。
7. **依赖 pin 到精确版本，升级前量化 RAM/Flash/帧率**。 —— [A] 05 `docs/dependency-pins.md`；[B] PlatformIO 包描述符。
8. **无 PSRAM 就别想"整屏 canvas + HTTPS + BLE"同时开**；贵操作前检查 Free 与 MaxAlloc。 —— [B] KyleBing `docs/dev/memory.md`；[A] 05 `canvasAllocBytes()`。
9. **OTA 必须 A/B 双槽 + 首次启动转正 + 版本比对**；分区表变更只能插线刷。 —— [A] 04 `ota.cc:243-340`。
10. **开机自检 + 面包屑**：每个外设一项 PASS/FAIL，死机后能知道卡在哪。 —— [A] 05 `bootSelfTest()` + `bctrail`。

---

## 9. 从"现在的固件"迁到这套架构的最小步骤

1. 把 `main.cpp` 里的引脚常量抽到 `board/board.h`，先不改逻辑，编译通过。
2. 引入 `ui/layout.h`，把现有菜单的 y 坐标换成第 3.2 的公式（2 列 × 4 行 或 竖向 5 行），只改绘制，不改交互。
3. 把按键处理收进 `Keyboard` 类，先只做"排空 FIFO + 六动作"，页面侧保持原判断。
4. 加 `flush()` 到所有 WiFi/SD/OTA 调用之后。
5. 把 WiFi 从"开机阻塞连接"改成状态机（第 5.1），屏幕显示阶段日志。
6. 加自检页 + 面包屑，之后再谈 OTA。
7. 最后再决定要不要 LVGL（大概率不需要）。

---

## 10. A 类与 B 类冲突清单

| 冲突点 | [A] 源码做法 | [B] 外部规范 | 结论 |
|---|---|---|---|
| 布局 | 9/10 个仓库用手写常量网格 + 分页 | LVGL 官方推荐 Grid/Flex 自动布局 | 本项目用公式网格；只有需要滚动容器/动画时才上 LVGL（成本见 3.5） |
| WiFi 重连 | 03/05 都限次 + 退避 + 扫描前复位 STA | ESP-IDF 建议"收到 DISCONNECTED 就 `esp_wifi_connect()`" | 采纳 A：无限重连会和扫描互斥，导致 scan 永远失败；重连限 3 次 + 指数退避 |
| 中文显示 | 01/03/05 都用 efontCN_16 | （无外部规范） | 采纳"子集"：全字库吃掉 200–300KB flash，8MB/2.9MB app 分区不划算 |
| ADV 硬件 | 源码引脚表（ES8311/BMI270/TCA8418） | awesome 清单描述 1.1 版（PDM/NS4168/无 IMU） | 以源码为准，清单只用于找项目 |
| 依赖管理 | 05 精确 pin；08 裸 git URL | PlatformIO 支持 git URL 但也支持 `@^x.y.z` | 采纳 05：精确 pin + 升级量化 |

---

## 11. 还没验证/没读完的部分（诚实清单）

- 未在真机上编译验证本方法论里的代码模板（本次是只读研究，未改 `/opt/data/firmware/`）。
- 06 的 `mesh_service.cpp`（4327 行）、09 的模拟器核心、10 的 100+ 模块未逐行读完，只读了架构相关文件。
- LVGL 在 ADV 上的实际帧率/内存占用未实测，表 3.5 的数字来自 04 的配置推算与社区经验，需上板确认。
- OTA 服务端（版本接口）未实现，只整理了客户端流程。