---
permalink: vault/03-research/设备/stop-watch-编译日志
title: StopWatch-编译日志
type: note
---

# StopWatch 编译日志
开始: 2026-11-26 20:12:08

## 1. 装 PlatformIO
/opt/hermes/.venv/bin/python3: No module named pip
/opt/data/workspace/03_Research/设备/build_stopwatch.sh: line 11: pio: command not found

## 2. 检查 platformio.ini
[platformio]
default_envs = m5stack-stopwatch

[env:m5stack-stopwatch]
platform = espressif32 @ 6.12.0
board = esp32s3box
framework = arduino
board_build.partitions = default_16MB.csv
board_upload.flash_size = 16MB
board_upload.maximum_size = 16777216
board_build.arduino.memory_type = qio_opi
monitor_speed = 115200
upload_speed = 1500000
extra_scripts = pre:scripts/patch_m5gfx_amoled_sleep.py
lib_deps =
  M5Unified = https://github.com/m5stack/M5Unified.git#4fb444784c85791e0b0207701392b42be234b2e7
  M5GFX = https://github.com/m5stack/M5GFX.git#729297d6e3d657ddc1ec5189bac2f2ea68828085
  M5PM1 = https://github.com/m5stack/M5PM1.git#be9a5456c007c333e7ac963f33bfde1ffa5d82ee
  M5IOE1 = https://github.com/m5stack/M5IOE1.git#846eec7d05e25c09013be2acdb8804487f48a62e
  bblanchon/ArduinoJson @ ^6.21.5
build_flags =
  -DESP32S3
  -DBOARD_HAS_PSRAM
  -DCORE_DEBUG_LEVEL=1
  -DARDUINO_USB_CDC_ON_BOOT=1
  -DARDUINO_USB_MODE=1
[env:native-preview]
platform = native
build_type = release
lib_extra_dirs = .pio/libdeps/m5stack-stopwatch
lib_ignore = M5Unified, M5PM1, M5IOE1
build_src_filter = -<*> +<../simulator/preview_main.cpp>
build_flags =
  -std=c++17
  -Iinclude
  -I"${sysenv.HOMEBREW_PREFIX}/include/SDL2"
  -L"${sysenv.HOMEBREW_PREFIX}/lib"
  -lSDL2

## 3. 编译(代理走框架下载)
timeout: failed to run command ‘pio’: No such file or directory

## 4. 产物
结束: 2026-11-26 20:12:08
=== 重新编译 2026-11-26 20:12:39 ===
## PlatformIO: PlatformIO Core, version 6.2.0
********************************************************************************
If you like PlatformIO, please:
- star it on GitHub > https://github.com/platformio/platformio-core
- follow us on LinkedIn to stay up-to-date on the latest project news > https://www.linkedin.com/company/platformio/
- try PlatformIO IDE for embedded development > https://platformio.org/platformio-ide
********************************************************************************

Processing m5stack-stopwatch (platform: espressif32 @ 6.12.0; board: esp32s3box; framework: arduino)
--------------------------------------------------------------------------------
Platform Manager: Installing espressif32 @ 6.12.0
Downloading 0% 10% 20% 30% 40% 50% 60% 70% 80%
Unpacking 0% 10% 20% 30% 40% 50% 60% 70% 80% 90% 100%
Platform Manager: espressif32@6.12.0 has been installed!
Tool Manager: Installing espressif/toolchain-xtensa-esp32s3 @ 8.4.0+2021r2-patch5
Downloading 0% 10% 20% 30% 40% 50% 60% 70% 80% 90% 100%
Unpacking 0% 10% 20% 30% 40% 50% 60% 70% 80% 90% 100%
Tool Manager: toolchain-xtensa-esp32s3@8.4.0+2021r2-patch5 has been installed!
Tool Manager: Installing espressif/toolchain-riscv32-esp @ 8.4.0+2021r2-patch5
Downloading 0% 10% 20% 30% 40% 50% 60% 70% 80% 90% 100%
Unpacking 0% 10% 20% 30% 40% 50% 60% 70% 80% 90% 100%
Tool Manager: toolchain-riscv32-esp@8.4.0+2021r2-patch5 has been installed!
Tool Manager: Installing platformio/framework-arduinoespressif32 @ ~3.20017.0
Downloading 0% 10% 20% 30% 40% 50% 60% 70% 80% 90% 100%
Unpacking 0% 10% 20% 30% 40% 50% 60% 70% 80% 90% 100%
Tool Manager: framework-arduinoespressif32@3.20017.241212+sha.dcc1105b has been installed!
Tool Manager: Installing platformio/tool-esptoolpy @ ~2.40900.0

## 产物
结束: 2026-11-26 20:27:40
