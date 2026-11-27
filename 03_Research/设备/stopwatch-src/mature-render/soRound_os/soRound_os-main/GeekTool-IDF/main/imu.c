// MPU6886 六轴 IMU (I2C 0x68) —— C152/M5StopWatch 板载。
// 官方 M5Unified MPU6886: WHO_AM_I(0x75)=0x19/0x68/0x71;
// 加速度 0x3B..0x40, 陀螺 0x43..0x48 (大端16bit); ±8G→4096 LSB/g, ±250dps→131 LSB/dps。
#include "imu.h"
#include "board_config.h"
#include "esp_log.h"
#include <string.h>
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"

static const char *TAG = "imu";
static i2c_master_dev_handle_t s_dev;
static bool s_ok, s_initializing;
static portMUX_TYPE s_init_mux = portMUX_INITIALIZER_UNLOCKED;
static int64_t s_ready_at_us;
static int64_t s_retry_after_us;
static unsigned s_read_errors;
static SemaphoreHandle_t s_io_lock;
static StaticSemaphore_t s_io_storage;

#define IMU_RETRY_US (5LL * 1000 * 1000)
#define MPU6886_ADDR 0x68

// 屏幕平面映射(右=+x,下=+y)。沿用原板校准;方向不对改这里。
#define MAP_TX(ax, ay, az)  (ay)
#define MAP_TY(ax, ay, az)  (ax)

static bool rd(uint8_t reg, uint8_t *buf, size_t n) {
    return s_dev && i2c_master_transmit_receive(s_dev, &reg, 1, buf, n, 100) == ESP_OK;
}
static bool wr(uint8_t reg, uint8_t val) {
    uint8_t b[2] = { reg, val };
    return s_dev && i2c_master_transmit(s_dev, b, 2, 100) == ESP_OK;
}
static void drop_device(void) {
    if (!s_dev) return;
    i2c_master_bus_rm_device(s_dev);
    s_dev = NULL;
}

static bool try_addr(uint8_t addr) {
    i2c_device_config_t dc = { .dev_addr_length = I2C_ADDR_BIT_LEN_7, .device_address = addr, .scl_speed_hz = 400000 };
    if (i2c_master_bus_add_device(board_i2c_bus(), &dc, &s_dev) != ESP_OK) { s_dev = NULL; return false; }
    uint8_t who = 0, chip = 0;
    bool who_ok = rd(0x75, &who, 1);
    rd(0x00, &chip, 1);  // BMI270 CHIP_ID=0x24
    ESP_LOGI(TAG, "probe @0x%02X: reg0x75=0x%02X(%s) reg0x00=0x%02X", addr,
             who, who_ok?"ok":"fail", chip);
    if (who_ok && (who == 0x19 || who == 0x68 || who == 0x71)) {
        ESP_LOGI(TAG, "MPU6886 found @0x%02X WHO=0x%02X", addr, who);
        return true;
    }
    if (chip == 0x24) {
        ESP_LOGI(TAG, "BMI270 found @0x%02X CHIP_ID=0x24", addr);
        return true;
    }
    drop_device();
    return false;
}

static bool init_device(void) {
    int64_t now = esp_timer_get_time();
    if (now < s_retry_after_us) return false;
    s_retry_after_us = now + IMU_RETRY_US;
    drop_device();
    if (!try_addr(MPU6886_ADDR)) { ESP_LOGW(TAG, "MPU6886 not found @0x68"); return false; }
    bool configured =
        wr(0x6B, 0x80) &&  // PWR_MGMT_1: reset
        wr(0x6B, 0x01) &&  // PWR_MGMT_1: wake, gyro PLL clock
        wr(0x1C, 0x10) &&  // ACCEL_CONFIG: ±8G → 4096 LSB/g
        wr(0x1B, 0x00) &&  // GYRO_CONFIG: ±250dps → 131 LSB/dps
        wr(0x1D, 0x00) &&  // ACCEL_CONFIG2: normal
        wr(0x19, 0x03);    // SMPLRT_DIV
    if (!configured) {
        ESP_LOGW(TAG, "MPU6886 configuration failed; retry in 5s");
        drop_device();
        return false;
    }
    s_ready_at_us = esp_timer_get_time() + 50000;
    s_read_errors = 0;
    ESP_LOGI(TAG, "MPU6886 ready");
    return true;
}

bool imu_init(void) {
    portENTER_CRITICAL(&s_init_mux);
    bool ready = s_ok, busy = s_initializing;
    if (!ready && !busy) s_initializing = true;
    portEXIT_CRITICAL(&s_init_mux);
    if (ready || busy) return ready;
    if (!s_io_lock) s_io_lock = xSemaphoreCreateMutexStatic(&s_io_storage);
    bool ok = false;
    if (s_io_lock && xSemaphoreTake(s_io_lock, pdMS_TO_TICKS(120)) == pdTRUE) {
        ok = init_device();
        xSemaphoreGive(s_io_lock);
    }
    portENTER_CRITICAL(&s_init_mux); s_ok = ok; s_initializing = false; portEXIT_CRITICAL(&s_init_mux);
    return ok;
}

static void sample_fault(const char *reason, int64_t now) {
    ESP_LOGW(TAG, "sensor stalled (%s); reconfigure in 1s", reason);
    portENTER_CRITICAL(&s_init_mux); s_ok = false; portEXIT_CRITICAL(&s_init_mux);
    s_retry_after_us = now + 1000000;
}

// 读 MPU6886 的 14 字节突发: accel(6)+temp(2)+gyro(6), 大端
static bool read_sample(uint8_t *b, size_t count) {
    if (!imu_init() || !s_io_lock) return false;
    if (xSemaphoreTake(s_io_lock, pdMS_TO_TICKS(120)) != pdTRUE) return false;
    int64_t now = esp_timer_get_time();
    portENTER_CRITICAL(&s_init_mux); bool ready=s_ok; portEXIT_CRITICAL(&s_init_mux);
    bool ok=false;
    if (ready && now >= s_ready_at_us) {
        uint8_t raw[14] = {0};
        if (!rd(0x3B, raw, 14)) {
            if (++s_read_errors >= 3) sample_fault("I2C read", now);
        } else {
            s_read_errors = 0;
            size_t n = count < 14 ? count : 14;
            memcpy(b, raw, n);
            ok = true;
        }
    }
    xSemaphoreGive(s_io_lock); return ok;
}

bool imu_read_accel(float *x, float *y, float *z) {
    uint8_t b[14];
    if (!read_sample(b,sizeof b)) return false;
    int16_t ax = (int16_t)((b[0] << 8) | b[1]);
    int16_t ay = (int16_t)((b[2] << 8) | b[3]);
    int16_t az = (int16_t)((b[4] << 8) | b[5]);
    *x = ax / 4096.0f;   // ±8G
    *y = ay / 4096.0f;
    *z = az / 4096.0f;
    return true;
}

bool imu_read_gyro(float *x, float *y, float *z) {
    uint8_t b[14];
    if (!read_sample(b,sizeof b)) return false;
    int16_t gx = (int16_t)((b[8] << 8) | b[9]);
    int16_t gy = (int16_t)((b[10] << 8) | b[11]);
    int16_t gz = (int16_t)((b[12] << 8) | b[13]);
    *x = gx / 131.0f;    // ±250dps
    *y = gy / 131.0f;
    *z = gz / 131.0f;
    return true;
}

bool imu_read_tilt(float *tx, float *ty) {
    float ax, ay, az;
    if (!imu_read_accel(&ax, &ay, &az)) return false;
    *tx = MAP_TX(ax, ay, az);
    *ty = MAP_TY(ax, ay, az);
    return true;
}

bool imu_read_tilt_z(float *tx, float *ty, float *z) {
    float ax, ay, az;
    if (!imu_read_accel(&ax, &ay, &az)) return false;
    *tx = MAP_TX(ax, ay, az); *ty = MAP_TY(ax, ay, az); *z = az;
    return true;
}
