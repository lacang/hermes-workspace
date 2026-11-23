---
permalink: vault/03-research/设备/adv-sd-解锁功能-落地包
title: ADV-SD解锁功能-落地包
type: note
---

# ADV 固件：SD 卡解锁功能落地包（2026-11-23）

口径：只收"以前 Flash 装不下、插卡后新解锁"的功能；每个都过"真工具"验收（实时真值／结果能带走／真能改变什么）。已读过前三轮产出，AdvPet、Flipper-IRDB、awesome-gotchi-list、AMasetti、ESHome zhlt01 不再重复。基线工程 `/opt/data/firmware/adv_ui`（v0.4，17 页）。

## 1. 全量红外码库（irdb）
用户拿到什么：现有固件只塞得下格力/小米/志高三家，SD 放全库后按"品牌→机型→按键"选中就真发码，能开关自有电视空调。
来源：https://github.com/probonopd/irdb；许可为自定义（须在 GitHub 开 issue 告知、产品内置署名 "Contains irdb by Simon Peter and contributors"，条款还要求向项目方提供最多 3 台设备——个人自用满足署名即可，将来分发固件要重新评估）。
体积：全库 CSV 仓库约 1.4MB，展开后几 MB，全放 SD；Flash 只加解析器几 KB。以前装不下，现在解锁。
依赖：板载红外发射 + 现有 IRremote 发送，无新硬件。
集成：低-中。写 `tools/gen_irdb.py` 把 `codes/index` 转中文品牌索引存卡；`app_ir.cpp` 加文件选择列表，把 protocol/device/subdevice/function 用 MakeHex 算法转原始时序送现有发射函数；中文品牌名自建映射表。
真工具：过——发真实码，真能控制设备。

## 2. 离线密码本（加密保险库）
用户拿到什么：AES-128 加密的密码以文件存 SD，主密码解锁后当 USB 键盘把账号密码真打进电脑，全程不联网。
来源：https://github.com/geo-tp/Password-Manager；MIT；M5Burner 里本来就有 M5CARDPUTER 分区，等于适配过。备选 https://github.com/makepkg/SecureGen （MIT，T-Display-S3，TOTP+HID）。
体积：仓库约 483KB；Flash 增量是 AES+HID 几十 KB，SD 上每个库一个加密文件。以前没卡存不下多个库，现在解锁。
依赖：USB HID（v0.2 已打通 CFG_TUH_MSC/FS 路径）、SD、主密码输入（复用 app_ime.cpp）、TOTP 需时间源（可 WiFi 对时）。
集成：低-中。把 vault 读写＋AES＋HID typing 抽成模块挂"工具"页；注意 v0.4 工程里已有明文 WiFi 密码，别和保险库混存。
真工具：过——真解密、真键入，直接改变电脑登录状态。仅自有账号。

## 3. 无线勘察日志（WiFi/BT 扫描落盘 CSV）
用户拿到什么：把 WiFi 扫描／探测嗅探／蓝牙扫描看到的东西按时间写成 CSV，拔卡拷到电脑就是一份可查的真实清单。
来源：https://github.com/JosephHewitt/wardriver_rev3 （GPL-3.0，WiGLE CSV）；https://github.com/Hamspiced/piglet （CC BY-NC-SA 4.0，CSV 格式与 Web UI 参考）；https://github.com/cifertech/wardriver3000 （MIT，轻量参考）。
体积：代码十几 KB；一条几十字节，一张卡可存几十万条。纯 SD 解锁，Flash 几乎不涨。
依赖：现有射频扫描（单射频只能串行：扫完 WiFi 再扫 BT）、SD。要坐标需外挂 UART GPS（HY2.0-4P，约 ¥20–50）；不挂只有 BSSID/SSID/RSSI/时间。
集成：低。在 app_wifi／app_probe／app_btdev 回调里追加 `fprintf` 到 SD 文件（边扫边写、不攒内存），加"开始/停止记录"与条数显示。
真工具：过——文件可带走、可表格/Wireshark 打开；无 GPS 不能上传 WiGLE，别写成 wardriving。被动监听，合规。

## 4. 传感器波形记录（BMI270／麦克风 → CSV）
用户拿到什么：微震仪加速度、听声频谱幅度按固定采样率连续写 CSV，卡够大可录几十分钟，事后在电脑上画图。
来源：工程自有 app_motion.cpp／app_sound.cpp；格式参考 https://github.com/Vikas-Savakar/Embedded_DataLogger_Project2 （MIT，时间戳+SD CSV）。
体积：代码增量 <10KB；1kHz 三轴约 30KB/分钟。以前存不下长数据，现在解锁。
依赖：BMI270、麦克风、SD，全部板载，无新硬件。
集成：低。采样循环里固定节拍写缓冲，每 512 字节 flush 一次到 SD；加"采样率/时长"中文菜单。
真工具：过——带走的是真值不是动画。

## 5. 离线英汉词典（CC-CEDICT）
用户拿到什么：SD 上 12.5 万条汉英词条，汉字/拼音查词，完全离线。
来源：数据 https://www.mdbg.net/chinese/dictionary?page=cc-cedict （CC BY-SA 4.0，关于页署名，改过的词库同协议）；解析参考 https://github.com/mdsills/cccedict （MIT）。
体积：原始约 20–25MB、压缩后卡上约 8–10MB；Flash 只放检索代码，索引预生成。以前绝无可能，现在解锁。
依赖：SD、复用 app_ime.cpp 的 396 音节拼音索引；无新硬件。
集成：高。PC 脚本把词典转成「GB2312 有序词头＋偏移表」两个二进制文件；设备端二分查找＋seek 读释义，一次只读一条；中文界面与英文释义有张力，建议只显示中文词头/拼音，英文释义标注"英文释义"或不做。
真工具：过——查到的是真实词条数据。风险在"全中文界面"取舍。

## 6. 离线矢量地图（MapVec）
用户拿到什么：SD 上放几个城市的矢量底图，在 240x135 上平移缩放看真实街道，不联网。
来源：https://github.com/mchardysam/MapVec （MIT，38KB）；小区级底图约 150KB，零拷贝解析，4 个绘图函数指针接自己的 TFT。
体积：库 <50KB Flash；每区域 100–300KB 在 SD；无大 RAM 缓冲（专为 MCU 设计）。以前放不下，现在解锁。
依赖：SD、现有 TFT；要"我在哪"需外挂 GPS，否则只是离线地图册。
集成：中。PC 端 `tools/osm_to_vectors.py` 生成 .mapvec 放卡；设备端实现 4 个函数指针（画线/填充/标签/文字），复用 drawCN；左右键平移、OK 缩放；生僻地名会缺字。
真工具：过（真实地理数据；接 GPS 才是导航）。

## 7. SD 音乐播放器
用户拿到什么：MP3/WAV 从 SD 直接放，喇叭真出声，不再只能播合成音。
来源：https://github.com/alexus2033/ESP32-Audiokit-Multispeaker （MIT，SD-Player+libhelix）；https://github.com/HarryXiaoCN/esp32s3-nes-supermini （GPL-3.0，minimp3 实测 9.66x 实时、CPU 10%、流式不占整帧缓冲）。
体积：解码器几十 KB Flash；音乐全在 SD。以前装不下几首歌，现在解锁。
依赖：ES8311（板载，注意与示例 ES8388/MAX98357A 不同，要改板级音频配置）、SD。无新硬件。
集成：中。libhelix/minimp3 流式解码 → I2S → ES8311；文件浏览复用文件管理页；中文歌名用 drawCN。
真工具：过——真解码真出声。

## 8. NES 模拟器从 SD 读 ROM（高风险，仅技术验证后再排期）
用户拿到什么：ROM 放卡上，56 键当手柄，240x135 真跑红白机游戏。
来源：https://github.com/HarryXiaoCN/esp32s3-nes-supermini （GPL-3.0，nofrendo 内核、60+ mapper、流式 RGB565 不占整帧）。
体积：核心约 100–200KB Flash；ROM 每个 40KB 级全在 SD。
依赖与风险：原工程用 4MB Flash+2MB PSRAM 的 SuperMini；我们 8MB Flash 但无 PSRAM。只有照它"流式分块渲染"才可能跑，整帧缓冲方案必死；240x240 要改 240x135 裁剪。
集成：高。真工具：过——但要先把无 PSRAM 跑通再谈排期。

## 明确不加
- 电子宠物多套角色：cifertech/TamaFi（MIT）、marceld23/Pixel-Pets（MIT，M5Stack 原生）sprites 现成，"以前装不下"成立，但真工具验收不过（不显示实时真值、结果带不走、不改变任何东西），按第 4 条标掉。
- 离线 TTS：pixelEDI/esp32-p4-offline-tts（MIT，源自 jahrulnr/esp32-picoTTS）要 ESP32-P4，PicoTTS/Talkie 无中文语音包，ADV 无 PSRAM 也跑不动。替代：SD 放预录中文 WAV 做状态播报（不是 TTS，真出声），可放后续。
- 离线百科：everyday3d/esp32-cyd-survival-wiki（MIT，118 篇+陆军手册）内容英文/泰文，中文需自找授权源；静态文本过不了真工具验收。除非指定中文数据源，否则不做。
- 屏幕录制／十六进制查看：无成熟可直接用的件；UI 是脏矩形直绘没有帧缓冲，截图要加读回路径，风险高收益低。

## 优先级
马上进 v0.7：1 全量红外码库、2 离线密码本、3 无线勘察 CSV、4 传感器波形 CSV。共同点：零新硬件、增量全在 SD、真工具全过，且 1/2 分别复用现有红外页和 HID 页，改动面最小。
后续：5 离线词典（先解决释义中文化）、6 离线地图（外挂 GPS 才有定位）、7 SD 音乐（改 ES8311 板级）、8 NES（先做无 PSRAM 验证）。
不加：电子宠物、离线 TTS、离线百科、屏幕录制/hex。
合规：irdb 是自定义许可（开 issue＋署名，分发另谈）；勘察日志只做被动扫描，不写注入、不上传他人数据；密码本仅自有账号。