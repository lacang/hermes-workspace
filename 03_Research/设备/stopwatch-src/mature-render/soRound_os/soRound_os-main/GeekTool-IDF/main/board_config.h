#pragma once
// GeekTool-IDF —— ESP32-S3-Touch-AMOLED-1.75C 板级引脚
// 取自小智官方板级配置(1.75C 分支)。注意:与 Arduino 版的复位脚不同!
#include "driver/i2c_master.h"

// ---- 显示 QSPI(CO5300) ----
// C152/M5StopWatch 官方引脚(来自 M5GFX Panel_StopWatch,已验证能点亮);
// 之前抄小智 1.75C 的 12/38/4/5/6/7 全错 → 像素写空气→黑屏不崩溃。
#define LCD_QSPI_CS    39           // 官方 GPIO39:OLED CS
#define LCD_QSPI_PCLK  40           // 官方 GPIO40:SCLK
#define LCD_QSPI_D0    41           // 官方 GPIO41:IO0
#define LCD_QSPI_D1    42           // 官方 GPIO42:IO1
#define LCD_QSPI_D2    46           // 官方 GPIO46:IO2
#define LCD_QSPI_D3    45           // 官方 GPIO45:IO3
#define LCD_RST        -1           // 官方 pin_rst=NC,屏幕复位走 IOE1 G5(在 main.c 初始化)
#define LCD_TE         38           // 官方 GPIO38:OLED TE
#define LCD_H_RES      468
#define LCD_V_RES      468
#define LCD_GAP_X      0x06         // 官方 offset_x=6
#define LCD_BITS_PER_PIXEL 16

// ---- 触摸(I2C) ----
// 官方 C152 用 CST816S(不是 CST9217): int=GPIO13, SDA47/SCL48, I2C_NUM_1
#define TOUCH_RST      4            // 官方 IOE1 G4 = TP RST(main.c 供电序列里拉)
#define TOUCH_INT      13           // 官方 GPIO13:touch INT

// ---- I2C(触摸 / TCA9554 / 音频 codec 共用) ----
// C152 (M5StopWatch) 内部 I2C: SDA=GPIO47 / SCL=GPIO48
// (原 soRound 面向小智 1.75C: SDA=15/SCL=14, C152 上触摸+IMU 全 timeout)
#define I2C_SDA        47
#define I2C_SCL        48
#define TCA9554_ADDR   ESP_IO_EXPANDER_I2C_TCA9554_ADDRESS_000   // 0x20

// ---- 音频 I2S(1.75C) ----
#define AUDIO_MCLK     16
#define AUDIO_WS       45
#define AUDIO_BCLK     9
#define AUDIO_DIN      10          // 麦克风(ES7210)
#define AUDIO_DOUT     8           // 扬声器(ES8311)
#define AUDIO_PA       46         // 功放使能

// ---- 按键 ----
#define BOOT_BUTTON    0

// ---- 板级服务 ----
// 共享 I2C 总线句柄(在 main.c 创建);供 I2C 扫描器等 app 使用
i2c_master_bus_handle_t board_i2c_bus(void);
