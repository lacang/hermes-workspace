// 麦克风采集 —— C152/M5StopWatch 官方方案: 单颗 ES8311 的 ADC(不是小智 1.75C 的 ES7210)。
// C152 上只有一颗 ES8311@0x18,同时做 DAC(喇叭)和 ADC(麦克风);麦克风数据就是它 ADC 的输出。
// I2S RX 用 I2S1(与输出的 I2S0 物理通道错开),从 DIN=GPIO16 收 ES8311 的 ADC 数据。
// ESP32 侧 I2S 做 master 提供 MCLK/BCLK/WS(与输出侧一致),ES8311 做 slave。
#include "audio_mic.h"
#include "board_config.h"
#include "driver/i2s_std.h"
#include "esp_codec_dev.h"
#include "esp_codec_dev_defaults.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define TAG       "mic"
#define MIC_RATE  16000

// ES8311 I2C: 传 8 位写地址 0x30,esp_codec_dev 的 i2c ctrl 内部 >>1 得 7 位 0x18(C152 官方地址)。
#define ES8311_ADDR ES8311_CODEC_DEFAULT_ADDR   // = 0x30

static i2s_chan_handle_t       s_rx;
static esp_codec_dev_handle_t  s_dev;
static const audio_codec_data_if_t *s_data_if;
static const audio_codec_ctrl_if_t *s_ctrl_if;
static const audio_codec_if_t      *s_codec_if;

bool audio_mic_start(i2c_master_bus_handle_t i2c_bus) {
    if (s_dev) return true;
    // 防上一次中途失败留下半初始化对象;stop 对 NULL 成员幂等。
    if (s_rx || s_data_if || s_ctrl_if || s_codec_if) audio_mic_stop();

    c152_audio_power(true);              // C152: IOE1 G3 音频电源(官方序列,非 AXP2101)
    vTaskDelay(pdMS_TO_TICKS(40));        // 等 codec 上电稳定再配寄存器

    // 1) I2S RX 通道(I2S1, master, 只收)。ES8311 ADC 输出是标准 Philips 2-slot,不是 ES7210 的 4-slot TDM。
    i2s_chan_config_t chan = I2S_CHANNEL_DEFAULT_CONFIG(AUDIO_I2S_PORT_IN, I2S_ROLE_MASTER);
    if (i2s_new_channel(&chan, NULL, &s_rx) != ESP_OK) { ESP_LOGE(TAG, "i2s_new_channel"); return false; }

    i2s_std_config_t std = {
        .clk_cfg  = I2S_STD_CLK_DEFAULT_CONFIG(MIC_RATE),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = AUDIO_MCLK, .bclk = AUDIO_BCLK, .ws = AUDIO_WS,
            .dout = I2S_GPIO_UNUSED, .din = AUDIO_DIN,
        },
    };
    if (i2s_channel_init_std_mode(s_rx, &std) != ESP_OK) {
        ESP_LOGE(TAG, "i2s std init");
        audio_mic_stop();
        return false;
    }

    // 2) esp_codec_dev:I2S 数据接口 + ES8311 的 I2C 控制接口(ADC 模式)。
    audio_codec_i2s_cfg_t i2s_if_cfg = { .port = AUDIO_I2S_PORT_IN, .rx_handle = s_rx, .tx_handle = NULL };
    s_data_if = audio_codec_new_i2s_data(&i2s_if_cfg);
    audio_codec_i2c_cfg_t i2c_cfg = { .port = 0, .addr = ES8311_ADDR, .bus_handle = i2c_bus };
    s_ctrl_if = audio_codec_new_i2c_ctrl(&i2c_cfg);
    if (!s_data_if || !s_ctrl_if) {
        ESP_LOGE(TAG, "codec if");
        audio_mic_stop();
        return false;
    }

    es8311_codec_cfg_t es_cfg = {
        .ctrl_if     = s_ctrl_if,
        .codec_mode  = ESP_CODEC_DEV_WORK_MODE_ADC,   // 录音: 用 ES8311 的 ADC
        .pa_pin      = -1,                            // 录音不需要 PA(PA 只给喇叭)
        .master_mode = false,                         // ESP32 I2S 做 master,ES8311 做 slave
        .use_mclk    = true,
    };
    s_codec_if = es8311_codec_new(&es_cfg);
    if (!s_codec_if) {
        ESP_LOGE(TAG, "es8311 new (ADC)");
        audio_mic_stop();
        return false;
    }

    esp_codec_dev_cfg_t dev_cfg = {
        .dev_type = ESP_CODEC_DEV_TYPE_IN, .codec_if = s_codec_if, .data_if = s_data_if,
    };
    s_dev = esp_codec_dev_new(&dev_cfg);
    if (!s_dev) {
        ESP_LOGE(TAG, "codec_dev_new");
        audio_mic_stop();
        return false;
    }

    esp_codec_dev_sample_info_t fs = { .bits_per_sample = 16, .channel = 1, .sample_rate = MIC_RATE };
    if (esp_codec_dev_open(s_dev, &fs) != ESP_CODEC_DEV_OK) {
        ESP_LOGE(TAG, "codec_dev_open");
        audio_mic_stop();
        return false;
    }
    esp_codec_dev_set_in_channel_gain(s_dev, ESP_CODEC_DEV_MAKE_CHANNEL_MASK(0), 40.0f);  // 增益 40dB(更灵敏)
    ESP_LOGI(TAG, "mic started @ %dHz (ES8311 ADC)", MIC_RATE);
    return true;
}

int audio_mic_read(int16_t *buf, int samples) {
    if (!s_dev) return 0;
    if (esp_codec_dev_read(s_dev, buf, samples * sizeof(int16_t)) == ESP_CODEC_DEV_OK) return samples;
    return 0;
}

void audio_mic_stop(void) {
    // esp_codec_dev_close 内部 disable i2s 通道;若没读过(通道未 enable,如刚进就退)会刷无害的 "not enabled yet",压掉
    esp_log_level_set("i2s_common", ESP_LOG_NONE);
    if (s_dev) { esp_codec_dev_close(s_dev); esp_codec_dev_delete(s_dev); s_dev = NULL; }
    if (s_codec_if) { audio_codec_delete_codec_if(s_codec_if); s_codec_if = NULL; }
    if (s_ctrl_if)  { audio_codec_delete_ctrl_if(s_ctrl_if);   s_ctrl_if  = NULL; }
    if (s_data_if)  { audio_codec_delete_data_if(s_data_if);   s_data_if  = NULL; }
    if (s_rx) { i2s_del_channel(s_rx); s_rx = NULL; }   // codec close 已 disable,直接删
    esp_log_level_set("i2s_common", ESP_LOG_INFO);
}
