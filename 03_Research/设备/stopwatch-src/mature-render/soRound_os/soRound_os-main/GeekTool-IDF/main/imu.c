// BMI270 六轴 IMU (I2C 0x68) —— C152/M5StopWatch 板载（实测 CHIP_ID=0x24）。
// 移植自官方 M5Unified BMI270_Class: 上电需加载 8192 字节 config 固件。
// 加速度 0x0C 起 6 字节大端, 量程 ±8G → 8/32768 g/LSB;
// 陀螺   0x12 起 6 字节大端, 量程 ±2000dps → 2000/32768 dps/LSB。
#include "imu.h"
#include "board_config.h"
#include "esp_log.h"
#include <string.h>
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"

static const char *TAG = "imu";
#include "bmi270_config.h"

static i2c_master_dev_handle_t s_dev;
static bool s_ok, s_initializing;
static portMUX_TYPE s_init_mux = portMUX_INITIALIZER_UNLOCKED;
static int64_t s_ready_at_us;
static int64_t s_retry_after_us;
static unsigned s_read_errors;
static SemaphoreHandle_t s_io_lock;
static StaticSemaphore_t s_io_storage;

#define IMU_RETRY_US (5LL * 1000 * 1000)
#define BMI270_ADDR 0x68

// BMI270 寄存器
#define R_CHIP_ID      0x00
#define R_INTERNAL_ST  0x21
#define R_ACC_X_LSB    0x0C
#define R_GYR_X_LSB    0x12
#define R_PWR_CONF     0x7C
#define R_PWR_CTRL     0x7D
#define R_CMD          0x7E
#define R_INIT_CTRL    0x59
#define R_INIT_ADDR_0  0x5B
#define R_INIT_DATA    0x5E

// 屏幕平面映射(右=+x,下=+y)。方向不对改这里。
#define MAP_TX(ax, ay, az)  (ay)
#define MAP_TY(ax, ay, az)  (ax)

static bool rd(uint8_t reg, uint8_t *buf, size_t n) {
    return s_dev && i2c_master_transmit_receive(s_dev, &reg, 1, buf, n, 200) == ESP_OK;
}
static bool wr(uint8_t reg, const uint8_t *buf, size_t n) {
    if (!s_dev || n > 63) return false;
    uint8_t b[64]; b[0] = reg;
    memcpy(b + 1, buf, n);
    return i2c_master_transmit(s_dev, b, n + 1, 200) == ESP_OK;
}
static bool wr8(uint8_t reg, uint8_t v) { return wr(reg, &v, 1); }
static void drop_device(void) {
    if (!s_dev) return;
    i2c_master_bus_rm_device(s_dev);
    s_dev = NULL;
}

// 分块上传 config: 每块写 INIT_ADDR_0(offset 相关2字节) + INIT_DATA(块数据)
static bool upload_config(void) {
    const size_t CHUNK = 32;  // 单块数据字节数(留足 I2C 余量)
    size_t total = sizeof(bmi270_config_file);
    for (size_t off = 0; off < total; off += CHUNK) {
        size_t n = total - off; if (n > CHUNK) n = CHUNK;
        uint8_t addr[2] = { (uint8_t)((off >> 1) & 0x0F), (uint8_t)(off >> 5) };
        if (!wr(R_INIT_ADDR_0, addr, 2)) return false;
        if (!wr(R_INIT_DATA, bmi270_config_file + off, n)) return false;
    }
    return true;
}

static bool init_device(void) {
    int64_t now = esp_timer_get_time();
    if (now < s_retry_after_us) return false;
    s_retry_after_us = now + IMU_RETRY_US;
    drop_device();
    i2c_device_config_t dc = { .dev_addr_length = I2C_ADDR_BIT_LEN_7,
                               .device_address = BMI270_ADDR, .scl_speed_hz = 400000 };
    if (i2c_master_bus_add_device(board_i2c_bus(), &dc, &s_dev) != ESP_OK) { s_dev=NULL; return false; }
    uint8_t chip = 0;
    if (!rd(R_CHIP_ID, &chip, 1) || chip != 0x24) {
        ESP_LOGW(TAG, "BMI270 not found @0x68 (chip=0x%02X)", chip);
        drop_device(); return false;
    }
    // 软复位
    if (!wr8(R_CMD, 0xB6)) { drop_device(); return false; }
    vTaskDelay(pdMS_TO_TICKS(2));
    // 等 PWR_CONF 可读(非0)
    for (int i = 0; i < 16; i++) { uint8_t v=0; if (rd(R_PWR_CONF,&v,1) && v) break; vTaskDelay(1); }
    // 关省电
    wr8(R_PWR_CONF, 0x00);
    vTaskDelay(1);
    // 上传 config + 启动初始化
    bool res = upload_config();
    wr8(R_INIT_CTRL, 0x01);
    if (!res) { ESP_LOGW(TAG, "BMI270 config upload failed"); drop_device(); return false; }
    // 等初始化完成
    bool init_ok = false;
    for (int i = 0; i < 32; i++) {
        uint8_t st = 0;
        if (rd(R_INTERNAL_ST, &st, 1) && st) { init_ok = true; break; }
        vTaskDelay(1);
    }
    if (!init_ok) { ESP_LOGW(TAG, "BMI270 init timeout"); drop_device(); return false; }
    // 使能 accel + gyro (temp off), normal mode
    wr8(R_PWR_CTRL, 0x0E);
    vTaskDelay(2);
    s_ready_at_us = esp_timer_get_time() + 100000;
    s_read_errors = 0;
    ESP_LOGI(TAG, "BMI270 ready (chip=0x%02X, %d config bytes)", chip, sizeof(bmi270_config_file));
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
    if (s_io_lock && xSemaphoreTake(s_io_lock, pdMS_TO_TICKS(200)) == pdTRUE) {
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

// 读 6 字节大端三轴 (accel 或 gyro)
static bool read6(uint8_t reg, uint8_t *b) {
    if (!imu_init() || !s_io_lock) return false;
    if (xSemaphoreTake(s_io_lock, pdMS_TO_TICKS(120)) != pdTRUE) return false;
    int64_t now = esp_timer_get_time();
    portENTER_CRITICAL(&s_init_mux); bool ready=s_ok; portEXIT_CRITICAL(&s_init_mux);
    bool ok=false;
    if (ready && now >= s_ready_at_us) {
        uint8_t raw[6] = {0};
        if (!rd(reg, raw, 6)) {
            if (++s_read_errors >= 3) sample_fault("I2C read", now);
        } else {
            s_read_errors = 0;
            memcpy(b, raw, 6);
            ok = true;
        }
    }
    xSemaphoreGive(s_io_lock); return ok;
}

static int16_t be16(const uint8_t *b) { return (int16_t)((b[0] << 8) | b[1]); }

bool imu_read_accel(float *x, float *y, float *z) {
    uint8_t b[6];
    if (!read6(R_ACC_X_LSB, b)) return false;
    const float r = 8.0f / 32768.0f;  // ±8G
    *x = be16(b) * r; *y = be16(b+2) * r; *z = be16(b+4) * r;
    return true;
}

bool imu_read_gyro(float *x, float *y, float *z) {
    uint8_t b[6];
    if (!read6(R_GYR_X_LSB, b)) return false;
    const float r = 2000.0f / 32768.0f;  // ±2000dps
    *x = be16(b) * r; *y = be16(b+2) * r; *z = be16(b+4) * r;
    return true;
}

bool imu_read_tilt(float *tx, float *ty) {
    float ax, ay, az;
    if (!imu_read_accel(&ax, &ay, &az)) return false;
    *tx = MAP_TX(ax, ay, az); *ty = MAP_TY(ax, ay, az);
    return true;
}

bool imu_read_tilt_z(float *tx, float *ty, float *z) {
    float ax, ay, az;
    if (!imu_read_accel(&ax, &ay, &az)) return false;
    *tx = MAP_TX(ax, ay, az); *ty = MAP_TY(ax, ay, az); *z = az;
    return true;
}
