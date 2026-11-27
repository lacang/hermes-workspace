#pragma once

#include "esp_lcd_touch.h"

#ifdef __cplusplus
extern "C" {
#endif

esp_err_t esp_lcd_touch_new_i2c_cst816s(const esp_lcd_panel_io_handle_t io, const esp_lcd_touch_config_t *config, esp_lcd_touch_handle_t *out_touch);

#define ESP_LCD_TOUCH_IO_I2C_CST816S_ADDRESS (0x15)

/* CST816S: 8位寄存器, cmd=寄存器地址, 关掉 control phase 独立传输 */
#define ESP_LCD_TOUCH_IO_I2C_CST816S_CONFIG()   \
    {                                            \
        .dev_addr = ESP_LCD_TOUCH_IO_I2C_CST816S_ADDRESS, \
        .control_phase_bytes = 1,                \
        .dc_bit_offset = 0,                      \
        .lcd_cmd_bits = 8,                       \
        .flags = { .disable_control_phase = 1 }, \
    }

#ifdef __cplusplus
}
#endif
