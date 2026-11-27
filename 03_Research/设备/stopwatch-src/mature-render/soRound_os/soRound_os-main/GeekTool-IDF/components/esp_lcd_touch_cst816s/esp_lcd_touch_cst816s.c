/*
 * CST816S touch driver for C152 / M5StopWatch.
 * Protocol from official M5GFX Touch_CST816S (lgfx/v1/touch/Touch_CSTxxx.cpp).
 * 8-bit registers, I2C addr 0x15. INT=GPIO13, SDA47/SCL48.
 * SPDX-License-Identifier: Apache-2.0
 */
#include <string.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_system.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_check.h"
#include "driver/gpio.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_touch.h"
#include "esp_lcd_touch_cst816s.h"

static const char *TAG = "CST816S";

static esp_err_t cst816s_read_data(esp_lcd_touch_handle_t tp);
static bool cst816s_get_xy(esp_lcd_touch_handle_t tp, uint16_t *x, uint16_t *y, uint16_t *strength, uint8_t *point_num, uint8_t max_point_num);
static esp_err_t cst816s_del(esp_lcd_touch_handle_t tp);

/* 读寄存器: 先写寄存器地址(单字节), 再连续读 len 字节 */
static esp_err_t cst816s_read_reg(esp_lcd_touch_handle_t tp, uint8_t reg, uint8_t *data, size_t len)
{
    esp_err_t ret = esp_lcd_panel_io_tx_param(tp->io, reg, NULL, 0);
    if (ret != ESP_OK) return ret;
    return esp_lcd_panel_io_rx_param(tp->io, -1, data, len);
}

static esp_err_t cst816s_write_reg(esp_lcd_touch_handle_t tp, uint8_t reg, uint8_t val)
{
    return esp_lcd_panel_io_tx_param(tp->io, reg, &val, 1);
}

esp_err_t esp_lcd_touch_new_i2c_cst816s(const esp_lcd_panel_io_handle_t io, const esp_lcd_touch_config_t *config, esp_lcd_touch_handle_t *out_touch)
{
    esp_err_t ret = ESP_OK;
    esp_lcd_touch_handle_t tp = NULL;

    ESP_RETURN_ON_FALSE(io && config && out_touch, ESP_ERR_INVALID_ARG, TAG, "Invalid arguments");
    tp = heap_caps_calloc(1, sizeof(esp_lcd_touch_t), MALLOC_CAP_DEFAULT);
    ESP_RETURN_ON_FALSE(tp, ESP_ERR_NO_MEM, TAG, "No memory for CST816S");

    tp->io = io;
    tp->read_data = cst816s_read_data;
    tp->get_xy = cst816s_get_xy;
    tp->del = cst816s_del;
    tp->data.lock.owner = portMUX_FREE_VAL;
    memcpy(&tp->config, config, sizeof(esp_lcd_touch_config_t));

    if (tp->config.int_gpio_num != GPIO_NUM_NC) {
        const gpio_config_t int_gpio_config = {
            .mode = GPIO_MODE_INPUT,
            .intr_type = (tp->config.levels.interrupt ? GPIO_INTR_POSEDGE : GPIO_INTR_NEGEDGE),
            .pin_bit_mask = BIT64(tp->config.int_gpio_num),
        };
        ESP_GOTO_ON_ERROR(gpio_config(&int_gpio_config), err, TAG, "GPIO intr config failed");
        if (tp->config.interrupt_callback) {
            esp_lcd_touch_register_interrupt_callback(tp, tp->config.interrupt_callback);
        }
    }

    if (tp->config.rst_gpio_num != GPIO_NUM_NC) {
        gpio_config_t rst_gpio_cfg = {
            .pin_bit_mask = BIT64(tp->config.rst_gpio_num),
            .mode = GPIO_MODE_OUTPUT,
        };
        ESP_GOTO_ON_ERROR(gpio_config(&rst_gpio_cfg), err, TAG, "GPIO rst config failed");
        gpio_set_level(tp->config.rst_gpio_num, 0);
        vTaskDelay(pdMS_TO_TICKS(10));
        gpio_set_level(tp->config.rst_gpio_num, 1);
        vTaskDelay(pdMS_TO_TICKS(10));
    }

    /* 探测芯片: 读 CHIP ID 寄存器 0x01, 不成功也返回 OK(官方做法: 省电时不应答) */
    uint8_t id[3] = {0};
    if (cst816s_read_reg(tp, 0x01, id, 3) == ESP_OK) {
        ESP_LOGI(TAG, "CST816S chip id: %02x %02x %02x", id[0], id[1], id[2]);
    } else {
        ESP_LOGW(TAG, "CST816S id read failed (may be in sleep), continue anyway");
    }

    /* 官方配置: 0xFA=0x20 (变化时 INT 脉冲), 0xED=20 (INT 低脉冲 2ms) */
    cst816s_write_reg(tp, 0xFA, 0x20);
    cst816s_write_reg(tp, 0xED, 20);

    *out_touch = tp;
    return ESP_OK;

err:
    if (tp) cst816s_del(tp);
    return ret;
}

static esp_err_t cst816s_read_data(esp_lcd_touch_handle_t tp)
{
    uint8_t data[6] = {0};
    esp_err_t ret = cst816s_read_reg(tp, 0x02, data, 6);
    if (ret != ESP_OK) return ret;

    uint8_t points = data[0] & 0x0F;
    if (points > 1) points = 1; /* 单点触控 */

    portENTER_CRITICAL(&tp->data.lock);
    tp->data.points = 0;
    if (points) {
        /* CST816S 原始坐标 0..233(8位), C152 有效显示 468 -> ×2 映射 */
        uint16_t raw_x = data[2] | ((data[1] & 0x0F) << 8);
        uint16_t raw_y = data[4] | ((data[3] & 0x0F) << 8);
        tp->data.coords[0].x = raw_x * 2;
        tp->data.coords[0].y = raw_y * 2;
        tp->data.points = 1;
    }
    portEXIT_CRITICAL(&tp->data.lock);
    return ESP_OK;
}

static bool cst816s_get_xy(esp_lcd_touch_handle_t tp, uint16_t *x, uint16_t *y, uint16_t *strength, uint8_t *point_num, uint8_t max_point_num)
{
    portENTER_CRITICAL(&tp->data.lock);
    *point_num = (tp->data.points > max_point_num) ? max_point_num : tp->data.points;
    for (size_t i = 0; i < *point_num; i++) {
        x[i] = tp->data.coords[i].x;
        y[i] = tp->data.coords[i].y;
        if (strength) strength[i] = 1;
    }
    portEXIT_CRITICAL(&tp->data.lock);
    return (*point_num > 0);
}

static esp_err_t cst816s_del(esp_lcd_touch_handle_t tp)
{
    if (tp->config.rst_gpio_num != GPIO_NUM_NC) gpio_reset_pin(tp->config.rst_gpio_num);
    if (tp->config.int_gpio_num != GPIO_NUM_NC) gpio_reset_pin(tp->config.int_gpio_num);
    free(tp);
    return ESP_OK;
}
