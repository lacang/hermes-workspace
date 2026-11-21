---
permalink: vault/03-research/设备/cardputer-固件源码精读/04-xiaozhi-cardputer-adv
title: 04-xiaozhi-cardputer-adv
type: note
---

# 04 lichen79/xiaozhi-cardputer-adv

- star 3 / license MIT / 最后提交 2026-05-31；local：/opt/data/cache/scratch/fwstudy/lichen79_xiaozhi-cardputer-adv/xiaozhi-cardputer-adv-main（xiaozhi-esp32 的 ADV 移植 fork）
- 阅读范围：main/boards/cardputer/cardputer.cc 全文（158 行）、config.h 全文（59 行）、config.json 全文、partitions/v2/8m.csv、main/settings.cc 全文（108 行）、main/ota.cc 263-340、main/display/lcd_display.cc 100-175 与 grep 定位的 LVGL 主题/字体部分
- 没读完的：application.cc(871)、audio_service.cc(695)、protocols/*、display/emote_display.cc(654)、其余 60 个 boards（用不上）

## 1) 仓库定位
**小智 AI 语音助手（xiaozhi-esp32）的 Cardputer ADV 板级移植**。整个工程的重点不是 UI，而是"**把一块新板子接进现有框架**"的标准动作：板级文件只做引脚/总线/编解码器/显示注册，其余全继承。

## 2) 目录与模块划分
```
main/
  boards/cardputer/cardputer.cc    # 唯一需要为新板写的文件（158 行）
  boards/cardputer/config.h        # 引脚宏 + 屏幕参数（59 行）
  boards/cardputer/config.json     # target=esp32s3 + sdkconfig_append（关 PSRAM！）
  boards/common/                   # wifi_board / 通用 board 基类
  display/lcd_display.cc           # LVGL + esp_lcd 显示层（1113 行，全板共用）
  audio/  codecs/                  # I2S/ES8311 编解码
  application.cc                   # 主状态机（唤醒/对话/OTA）
  settings.cc                      # NVS 封装
  ota.cc                           # A/B 分区 OTA
partitions/v2/8m.csv               # nvs/otadata/ota_0/ota_1(各2.9M)/assets(2M spiffs)
```

## 3) UI 架构
- **LVGL 8/9 + esp_lvgl_port**，不是手绘。显示层 `SpiLcdDisplay` 继承 `LcdDisplay`，板级只传尺寸/偏移/mirror（`cardputer.cc:106-107`）。
- LVGL 缓冲配置是**无 PSRAM 板的关键参数**（`lcd_display.cc:133-154`）：
  ```cpp
  .buffer_size = width_ * 20,   // 240*20 = 4800 px ≈ 9.6KB
  .double_buffer = false,
  .flags = { .buff_dma = 1, .buff_spiram = 0, .full_refresh = 0, .direct_mode = 0 }
  ```
  即 **单缓冲 + 20 行 + DMA**，不申请整屏（240*135*2=64.8KB 会吃掉大半 RAM）。
- 图像缓存**按 PSRAM 是否存在分支**：`#if CONFIG_SPIRAM` 才 `lv_image_cache_resize`（`lcd_display.cc:108-119`），本板 config.json 显式 `CONFIG_SPIRAM=n`，所以这块直接跳过。
- 主题是**对象化的 LvglTheme**（light/dark 两套，各自 8 个颜色槽：背景/文字/气泡/边框/低电），`LvglThemeManager` 单例取用（`lcd_display.cc:25-75`）——把"配色"做成数据结构，而不是散落的 `lv_color_hex`。
- 字体抽象成 `LvglBuiltInFont(&BUILTIN_TEXT_FONT)` / icon font / `font_awesome_30_4` 三种角色（`lcd_display.cc:25-27`），换字号只换绑定。
- 布局本身交给 LVGL（flex/grid），板级代码**不含任何像素坐标**——这是与 01/02/03 最大的差别。

## 4) 输入处理
- **本项目没有实现键盘**。`grep -rn "tca8418\|TCA8418" main/` 无结果，`cardputer.cc` 只注册了 `BOOT_BUTTON_GPIO`（GPIO0）一个 `Button`：
  - `OnPressDown → StartListening()`、`OnPressUp → StopListening()`、`OnDoubleClick → WakeWordInvoke("你好小智")`（`cardputer.cc:66-79`）
- 也就是说 **ADV 的 56 键 TCA8418 在这份固件里完全没用上**，只能按住侧键说话。这是这个 fork 最大的缺口，也说明"语音优先"的产品不需要键盘。
- 按键抽象是 `Button` 类的事件回调（Click/DoubleClick/PressDown/PressUp），比 02 的全局布尔量干净，但**没有长按进设置**（原版有，被注释掉了，`cardputer.cc:56-64`）。

## 5) 配网
- 走 xiaozhi 框架的 `WifiBoard`：开机连不上 → 进入 **SoftAP 配网模式**（框架内 `wifi_configuration_ap`），用手机连热点后填 SSID/密码，配网结果存 NVS。
- 板级文件里看不到配网代码——**这就是"继承"的价值**：新板只要 `class cardputer : public WifiBoard` 就自动获得配网/重连/OTA。
- 失败上报由框架的 `Application` 状态机 + 屏幕提示 + 语音播报（assets/locales/*/wificonfig.ogg）完成，不是板级职责。

## 6) 存储与配置
- `main/settings.cc` 是一个**很好的 NVS RAII 封装**（108 行）：
  - 构造 `nvs_open(ns, READWRITE)`，析构时**只有 `dirty_` 才 `nvs_commit`**（`settings.cc:12-19`）——避免每次 set 都写 flash，延长寿命。
  - `GetString` 先取长度再取内容，并**剥掉尾部 `\0`**（`settings.cc:26-37`）——NVS 字符串带终止符的经典坑。
  - 只读句柄写入时打 WARN 而不是崩（`settings.cc:44-46`）。
- 分区里有独立 `assets` (spiffs 2M) 放语音/表情资源，**固件与资源分离**，OTA 升级 app 不动 assets（也可以单独升 assets）。
- `config.json` 里 `sdkconfig_append` 是最有价值的配置样板：`CONFIG_ESPTOOLPY_FLASHSIZE_8MB=y`、自定义分区表、`CONFIG_SPIRAM=n` 且 `SPIRAM_IGNORE_NOTFOUND=y`——**明确告诉构建系统"这块板没有 PSRAM，别初始化"**。

## 7) 库与版本
- ESP-IDF + `idf_component.yml` 管依赖（esp_lcd、esp_lvgl_port、esp_codec_dev、78/esp-sr 等），版本范围写在 yml 里，比 PlatformIO 的 lib_deps 更严格。
- 板级选择在 `main/boards/` 目录 + `DECLARE_BOARD(cardputer)` 宏（`cardputer.cc:158`），编译期 `CONFIG_BOARD_TYPE_*` 决定，**一份代码多板**。
- 显示驱动用 IDF 原生 `esp_lcd_new_panel_st7789`，不依赖 M5GFX——**脱离 M5 生态的路线**，代价是要自己写所有 UI。

## 8) OTA
- **标准 A/B 双槽 + 回滚**：`partitions/v2/8m.csv` 里 ota_0/ota_1 各 0x2F0000（约 3MB）。
- 流程（`ota.cc:263-340`）：`esp_ota_get_next_update_partition` → HTTP GET → 读前 512B 解析 `esp_app_desc_t` **比对版本号** → `esp_ota_begin(OTA_WITH_SEQUENTIAL_WRITES)` → 循环 `esp_ota_write` → 每秒回调进度与速度（`upgrade_callback_(progress, bytes_per_sec)`）→ `esp_ota_end` + `esp_ota_set_boot_partition`。
- **回滚确认**：`MarkCurrentVersionValid()` 检查 `esp_ota_get_state_partition`，若 `PENDING_VERIFY` 则 `esp_ota_mark_app_valid_cancel_rollback()`（`ota.cc:243-260`）——新固件首次启动必须主动"转正"，否则下次重启回滚。**这是 OTA 必须抄的一条**。
- 触发：开机 `CheckVersion()` 请求服务端（带 `Device-Id`/`Client-Id`/`Activation-Version` 头，`ota.cc:52-68`），有新版即后台升级并语音播报。

## 9) 值得抄的三条
1. **ADV 的完整硬件引脚表**（`boards/cardputer/config.h:21-57`）：ES8311 I2C SDA8/SCL9、I2S BCLK41/WS43/DOUT42/DIN46、**MCLK 不用（`GPIO_NUM_NC`，ES8311 从 BCLK 派生）**、PA 由硬件拉高无需 GPIO、ST7789 MOSI35/SCK36/DC34/CS37/RST33/BL38、**offset (40,55) + swap_xy**。这份表直接可抄进自己的 board 层。
2. **LVGL 单缓冲 20 行 + DMA**（`lcd_display.cc:133-154`）：无 PSRAM 的 240x135 屏，9.6KB 缓冲就够流畅，不必整屏 sprite。
3. **NVS 延迟提交 + PENDING_VERIFY 转正**（`settings.cc:12-19`、`ota.cc:243-260`）：前者省 flash 寿命，后者让 OTA 失败能自动回滚。

## 10) 不值得抄的地方
- **键盘完全没接**：TCA8418 一行代码都没有。想在这份固件上加"按键说话/按键选菜单"，得自己从 02 或 M5 官方仓库搬驱动。
- 板级文件把 `InitializeButtons` 里写死了中文唤醒词 `"你好小智"`（`cardputer.cc:69`），没有走 Kconfig/多语言。
- 大量 `ESP_ERROR_CHECK` 在构造路径上（`cardputer.cc:40,52,92,99`）：一个外设初始化失败就 panic 重启，没有"降级运行"（比如屏幕坏了也应该还能语音）。
- 注释掉的旧代码留在文件里（`:56-64, :124`），fork 卫生差。