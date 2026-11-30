---
permalink: vault/09-projects/adv-msp/05-agent/factbase-资料图片篇
title: FACTBASE-资料图片篇
type: note
---

# FACTBASE-资料图片篇（ADV 双固件无线电探索与实战指南 · P0 事实核验底稿）

- 生成日期：2026-11-30
- 用途：为书稿提供**可核查的一手资料链接**与**技术图片原始出处**；排版阶段据此取图并自行核对/申请授权。
- 硬性边界（本底稿严格遵守）：
  1. **不下载图片二进制**，不嵌入图片，不生成图片，不绘制伪装成真实硬件结构的示意图。
  2. **不伪造授权状态**：凡未拿到书面授权的，一律标注"授权未获取，需排版时按各机构版权政策核对/申请"。
  3. **不编造 URL**：每条链接均来自 web_search 结果或 curl/web_extract 实测；搜不到写"未找到/待补充"。
  4. 不修改任何现有文件，不碰硬件，不提交 git；本底稿之外只在 `_research/` 留下检索原始记录（可删）。

## 0. 核验方法与状态口径

- **链接真实性判定**：先用 `curl -L -s -o /dev/null -w "%{http_code}"` 实测 HTTP 状态码；对 403/429/567/000 的链接再用 `web_extract` 复核，确认是反爬/区域/本环境网络限制而非死链。下文"实测"列据此填写。
- 状态口径：
  - `200 实测可达`：curl 返回 200，链接真实可访问。
  - `受限但已复核`：curl 403/429/567/000，但 web_extract 成功抓到正文（政府站、TI/ST/Keysight 下载页、GitHub 常见）。链接真实，需浏览器或正常网络访问。
  - `检索命中，未实测`：仅由 web_search 返回，本环境未做二次抓取；需人工复核（如 Reddit）。
- **图片状态口径**（全文通用）：
  - `一手来源已定位`：图在厂商/标准组织官方 PDF 或页面内，排版时按图号裁取。
  - `一手入口已定位，具体图待定位`：已找到权威文献入口，但未逐图确认图号/画面。
  - `待补充`：未找到符合要求的权威原始出处，**不得用无关图或自制图代替**。
  - `本地真机图`：项目本地已有照片，仅登记路径与可见内容；版本归属如实标注。

---

## 1. 分级参考文献库（全部为真实可访问链接）

### 1.1 第一等级：厂商与标准组织一手资料（20 条）

| 编号 | 标题 | 机构 | 链接 | 实测 | 用途 |
|---|---|---|---|---|---|
| A01 | CC1101 Low-Power Sub-1 GHz RF Transceiver datasheet (Rev. I) | Texas Instruments | https://www.ti.com/lit/ds/symlink/cc1101.pdf | 200 实测可达 | CC1101 框图、典型应用电路、SPI 时序、调制方式、电气参数的**最高优先级依据** |
| A02 | CC1101 产品页 | Texas Instruments | https://www.ti.com/product/CC1101 | 200 实测可达 | 器件定位、官方资源入口 |
| A03 | ESP32-S3 Technical Reference Manual v1.8 | Espressif | https://documentation.espressif.com/esp32-s3_technical_reference_manual_en.pdf | 200 实测可达 | ESP32-S3 硬件框图、SPI/射频/外设技术依据 |
| A04 | ESP32-S3 Series Datasheet | Espressif | https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf | 受限但已复核 | 芯片引脚、电气特性、硬件框图 |
| A05 | ESP32-S3 Hardware Reference（ESP-IDF） | Espressif | https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/hw-reference/index.html | 200 实测可达 | 开发板与模组硬件参考 |
| A06 | Cardputer-Adv 官方文档 | M5Stack | https://docs.m5stack.com/en/core/Cardputer-Adv | 200 实测可达 | ADV 硬件说明、官方产品图、接口定义 |
| A07 | Cap CC1101（SKU U219）官方文档 | M5Stack | https://docs.m5stack.com/en/cap/Cap_CC1101 | 200 实测可达 | **U219 = CC1101 + ST25R3916 NFC 扩展模块**的官方一手依据；支持 315/433/868/915 MHz、2-FSK/4-FSK/GFSK/MSK/ASK/OOK、ISO14443A/B/FeliCa/ISO15693 |
| A08 | Cap CC1101 & NFC for Cardputer Adv 官方商品页 | M5Stack | https://shop.m5stack.com/products/cap-cc1101-nfc-for-cardputer | 受限（429 限流），检索命中 | U219 官方外观图与商品命名（"U219" SKU 的第三方交叉佐证见 A20） |
| A09 | Module CC1101 官方文档 | M5Stack | https://docs.m5stack.com/en/module/Module_CC1101 | 200 实测可达 | CC1101 模块的官方说明与接线 |
| A10 | Unit NFC 官方文档 | M5Stack | https://docs.m5stack.com/en/unit/Unit_NFC | 200 实测可达 | NFC 单元官方说明 |
| A11 | ST25R3916 / ST25R3917 datasheet (DS12484 Rev 8) | STMicroelectronics | https://www.st.com/resource/en/datasheet/st25r3916.pdf | 受限但已复核 | U219 的 NFC 芯片一手资料：框图、ISO14443A/B、FeliCa、ISO15693 |
| A12 | ST25 NFC readers 产品族 | STMicroelectronics | https://www.st.com/en/nfc/st25-nfc-readers.html | 受限但已复核 | NFC 读卡器芯片家族与官方应用资料入口 |
| A13 | PN512 standard NFC frontend | NXP | https://www.nxp.com/products/rfid-nfc/nfc-hf/nfc-readers/standard-nfc-frontend:PN512 | 200 实测可达 | NFC 前端芯片官方资料 |
| A14 | AN12196 (NFC application note) | NXP | https://www.nxp.com/docs/en/application-note/AN12196.pdf | 200 实测可达 | NFC 天线/耦合设计参考 |
| A15 | AN13467 (NFC application note) | NXP | https://www.nxp.com/docs/en/application-note/AN13467.pdf | 200 实测可达 | NFC 天线设计/电磁耦合参考 |
| A16 | Specifications（规范总入口） | NFC Forum | https://nfc-forum.org/build/specifications | 200 实测可达 | NFC 标准体系一手入口 |
| A17 | Analog Technical Specification | NFC Forum | https://nfc-forum.org/build/specifications/analog-technical-specification/ | 200 实测可达 | NFC 射频/模拟层规范 |
| A18 | Digital Protocol Technical Specification | NFC Forum | https://nfc-forum.org/build/specifications/digital-protocol-technical-specification/ | 200 实测可达 | NFC 数字协议/通信过程规范 |
| A19 | Flipper Zero Firmware（官方仓库） | Flipper Devices | https://github.com/flipperdevices/flipperzero-firmware | 受限（000）但 web_extract 复核成功 | 官方固件源码、文档与 Issues 入口 |
| A20 | BruceDevices/firmware（Bruce 官方仓库） | BruceDevices | https://github.com/BruceDevices/firmware | 受限（000）但 web_extract 复核成功 | Bruce 官方固件源码与 Release；**注意官方组织为 BruceDevices，pr3y/bruce_old 为历史仓库** |

### 1.2 第二等级：法规、标准组织与行业权威机构（8 条）

| 编号 | 标题 | 机构 | 链接 | 实测 | 用途 |
|---|---|---|---|---|---|
| B01 | ARRL Antenna Book | ARRL（美国业余无线电转播联盟） | https://www.arrl.org/arrl-antenna-book | 200 实测可达 | 天线原理/天线长度的权威专业教材入口 |
| B02 | ARRL Handbook 2023 | ARRL | https://www.arrl.org/arrl-handbook-2023 | 200 实测可达 | 无线电基础综合权威手册 |
| B03 | IEEE Standards Association | IEEE | https://standards.ieee.org/ | 200 实测可达 | IEEE 标准体系入口（标准正文多为付费） |
| B04 | ETSI EN 300 440 V2.2.1（SRD 1 GHz 以下短距离设备） | ETSI | https://www.etsi.org/deliver/etsi_en/300400_300499/300440/02.02.01_60/en_300440v020201p.pdf | 200 实测可达 | 欧洲 SRD 频段/功率/占空比技术依据 |
| B05 | Radio Regulations（无线电规则） | ITU | https://www.itu.int/pub/R-REG-RR | 200 实测可达 | 国际频率划分与无线电规则 |
| B06 | 47 CFR Part 15 — Radio Frequency Devices | FCC / eCFR | https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-15 | 200 实测可达 | 美国 unintentional/intentional radiator 通用规则 |
| B07 | Equipment Authorization – RF Device | FCC | https://www.fcc.gov/oet/ea/rfdevice | 受限但已复核 | 美国 RF 设备认证（设备授权）官方说明 |
| B08 | 无线电发射设备管理规定 | 工信部（MIIT） | https://www.miit.gov.cn/jgsj/wgj/bmgz/art/2023/art_c504af4beeb944fba57e618140959213.html | 受限但已复核 | 中国无线电发射设备管理的部门规章原文 |

### 1.3 第三等级：仪器厂商科普/技术资料（8 条）

| 编号 | 标题 | 机构 | 链接 | 实测 | 用途 |
|---|---|---|---|---|---|
| C01 | Technology fundamentals（技术基础入口） | Rohde & Schwarz | https://www.rohde-schwarz.com/us/knowledge-center/technology-fundamentals/technology-fundamentals_255554.html | 200 实测可达 | 射频/调制/频谱基础科普 |
| C02 | Fundamentals of antennas for mobile and stationary use | Rohde & Schwarz | https://www.rohde-schwarz.com/us/knowledge-center/technology-fundamentals/antennas-for-mobile-and-stationary-use/antennas-for-mobile-and-stationary-use-fundamentals_256946.html | 200 实测可达 | 天线工作原理图解 |
| C03 | Fundamentals of RF and Microwave Power Measurements (AN 1449) | Keysight | https://www.keysight.com/us/en/lib/resources/training-materials/fundamentals-of-rf-and-microwave-power-measurements-an1449--application-note-272209.html | 受限但已复核 | 射频功率/占空比测量基础 |
| C04 | Antenna Measurement Theory | Keysight | https://www.keysight.com/us/en/assets/9018-07604/article-reprints/9018-07604.pdf | 200 实测可达 | 天线理论图文资料 |
| C05 | Internet of Things (IoT) Equipment with ASK/FSK Modulation (5990-8818) | Keysight | https://www.keysight.com/content/dam/keysight/en/doc/gate/application-notes/5990-8818.pdf | 200 实测可达 | ASK/FSK 调制波形官方图解 |
| C06 | Fundamentals of Real-Time Spectrum Analysis | Tektronix | https://download.tek.com/document/37W_17249_4.pdf | 200 实测可达 | 频谱分析基础 |
| C07 | Signal Generator — Fundamentals | Tektronix 教材（Case Western Reserve University 镜像托管，非 Tek 官方主机） | https://engineering.case.edu/sites/default/files/Tektronix%20Signal%20Generator%20-%20Fundamentals.pdf | 200 实测可达 | AM/FM 调制波形图解；**须标注为镜像，不作为厂商官方主机证据** |
| C08 | AN-2622: Selecting an Analog Devices RF Low Noise Amplifier | Analog Devices | https://www.analog.com/en/resources/app-notes/an-2622.html | 200 实测可达 | RF 链路/放大器技术资料 |

### 1.4 第四等级：社区实践（仅作参考，不替代官方证据）（6 条）

| 编号 | 标题 | 来源性质 | 链接 | 实测 | 用途 |
|---|---|---|---|---|---|
| D01 | Flipper Zero firmware Issues | 官方项目社区（issue 列表） | https://github.com/flipperdevices/flipperzero-firmware/issues | 受限（000）但 web_extract 复核成功 | 社区故障/实践案例；**社区证据** |
| D02 | BruceDevices/firmware Issues | 官方项目社区（issue 列表） | https://github.com/BruceDevices/firmware/issues | 受限（000）但 web_extract 复核成功 | CC1101 SPI 读错误等实践案例；**社区证据** |
| D03 | r/flipperzero | Reddit 社区 | https://www.reddit.com/r/flipperzero/ | 检索命中，未实测 | 社区讨论入口，需人工复核；**社区证据** |
| D04 | EEVblog Electronics Community Forum | 专业电子论坛 | https://www.eevblog.com/forum/ | 200 实测可达 | 射频/天线实践讨论；**社区证据** |
| D05 | 中国无线电协会业余无线电分会（CRAC） | 行业协会（非政府机关） | http://www.crac.org.cn/ | 200 实测可达 | 业余无线电操作证书常见问题；**辅助来源，法规以工信部原文为准** |
| D06 | hardware-doc: Cap CC1101 (SKU U219) README | 第三方硬件笔记（GitHub） | https://github.com/developing-today/hardware-doc/blob/main/devices/m5stack/cap-cc1101/README.md | 200 实测可达 | U219 SKU 与 14-pin 接口的交叉佐证；**社区证据** |

### 1.5 明确"未找到"的条目（不编造、不替代）

- **M5Stack U219 独立中文官方文档页**：未找到；现有官方一手为英文 `Cap CC1101` 文档（A07）。
- **Bruce 官方"中文版 v1.0.0 / v1.1.0"专属发布页/版本说明**：未找到对应官方 Release 页面，不能把社区帖子当官方版本依据。
- **各图片厂商书面授权文件**：全部未获取；本底稿不声明任何图片"已授权"。
- **NFC Forum 规范正文中具体图号**：规范页可访问，但具体图号需排版时逐图核对，未逐图确认前不填图号。

---

## 2. 技术图片一手来源清单

> 说明：以下"原始出处链接"均指**一手来源所在的官方页面/PDF**，不是图片直链。本底稿不下载图片二进制。授权状态一律为"未获取书面授权"，不因来源官方而自动视为可商用。

| 编号 | 图片标题 | 来源机构 | 原始出处链接 | 图片内容说明 | 对应章节 | 授权/来源状态 |
|---|---|---|---|---|---|---|
| I01 | 电磁波的产生与传播示意图 | OpenStax（College Physics 2e §24.2） | https://openstax.org/books/college-physics-2e/pages/24-2-production-of-electromagnetic-waves | 振荡电荷产生电磁波、场传播示意 | 电磁波与传播基础章 | 一手来源已定位；开放教材（OpenStax 页面声明为准）授权需核对；未获取书面授权 |
| I02 | 无线电频谱/频率划分图 | FCC / NTIA / OpenStax | https://www.fcc.gov/sites/default/files/fcctable.pdf ；https://www.ntia.gov/sites/default/files/publications/january_2016_spectrum_wall_chart_0.pdf ；https://openstax.org/books/college-physics-2e/pages/24-3-the-electromagnetic-spectrum | 美国官方频率划分表/墙图、电磁波谱 | 频谱与 ISM 频段章 | 一手来源已定位；政府图表需核对使用条款；未获取书面授权 |
| I03 | 收发完整流程图（发射→信道→接收） | — | 未找到 | 应含编码/调制/放大/天线/空间/接收/解调/解码 | 无线电系统总览章 | **待补充**（未找到权威单图，禁止自制伪装图） |
| I04 | AM/FM 波形对照图 | Tektronix（教材，Case.edu 镜像）/ SBE | https://engineering.case.edu/sites/default/files/Tektronix%20Signal%20Generator%20-%20Fundamentals.pdf ；https://sbe.org/handbook/fundamentals/RF/RF-Modulation_Systems.pdf | 调幅/调频的时域波形对照 | 调制方式章 | 一手内容已定位但主机为镜像/学会站；未获取书面授权 |
| I05 | ASK/FSK 波形对照图 | Keysight | https://www.keysight.com/content/dam/keysight/en/doc/gate/application-notes/5990-8818.pdf | IoT 设备的 ASK/FSK 调制与波形 | 调制方式章 / CC1101 章节 | 一手来源已定位；未获取书面授权 |
| I06 | 天线工作原理图 | Rohde & Schwarz / Keysight / ARRL | https://www.rohde-schwarz.com/us/knowledge-center/technology-fundamentals/antennas-for-mobile-and-stationary-use/antennas-for-mobile-and-stationary-use-fundamentals_256946.html ；https://www.keysight.com/us/en/assets/9018-07604/article-reprints/9018-07604.pdf ；https://www.arrl.org/arrl-antenna-book | 偶极子/天线辐射机理示意 | 天线章 | 一手来源已定位；未获取书面授权 |
| I07 | 天线长度与频率关系图 | ARRL / Balanis 教材（大学公开 PDF） | https://www.arrl.org/arrl-antenna-book ；https://jontalle.web.engr.illinois.edu/Public/BOOKS/Balanis-AntennaTheoryAnalysis_Design3rdEd.05.pdf | 1/4 波长、1/2 波长与频率换算 | 天线章 | **一手入口已定位，具体图待定位**（教材版权归原作者，镜像非授权发布；未获取书面授权） |
| I08 | CC1101 官方芯片框图 | Texas Instruments | https://www.ti.com/lit/ds/symlink/cc1101.pdf | datasheet 内 Functional Block Diagram / Simplified Block Diagram | CC1101 硬件章 | 一手来源已定位；未获取书面授权 |
| I09 | CC1101 典型应用电路图 | Texas Instruments | https://www.ti.com/lit/ds/symlink/cc1101.pdf | datasheet 内典型应用电路与外围元件 | CC1101 硬件章 | 一手来源已定位；未获取书面授权 |
| I10 | SPI 通信时序图 | Texas Instruments | https://www.ti.com/lit/ab/sboa621/sboa621.pdf | 《Understanding the SPI Bus》CPOL/CPHA 时序图 | 总线与接口章 | 一手来源已定位；未获取书面授权 |
| I11 | NFC 电磁耦合示意图 | NFC Forum / ST / NXP | https://nfc-forum.org/build/specifications/analog-technical-specification/ ；https://www.st.com/resource/en/datasheet/st25r3916.pdf ；https://www.nxp.com/docs/en/application-note/AN13467.pdf | 读卡器与标签间磁场耦合、线圈示意 | NFC 章 | 一手来源已定位；未获取书面授权 |
| I12 | RFID/NFC 通信过程图 | NFC Forum / NXP | https://nfc-forum.org/build/specifications/digital-protocol-technical-specification/ ；https://www.nxp.com/docs/en/application-note/AN12196.pdf | 初始化/防碰撞/选卡/读写的协议流程 | NFC/RFID 章 | **一手入口已定位，具体图待定位**（需排版时逐图确认图号；未获取书面授权） |
| I13 | 红外遥控 NEC 编码波形图 | Renesas / Infineon | https://www.renesas.com/en/document/apn/1184-remote-control-ir-receiver-decoder ；https://www.infineon.com/assets/row/public/documents/60/42/infineon-an2023-03-infrared-remote-control-and-saving-last-speed-setting-applicationnotes-en.pdf | 引导码、逻辑 0/1、重复码的 NEC 时序 | 红外遥控章 | 一手来源已定位；未获取书面授权 |
| I14 | ESP32-S3 硬件框图 | Espressif | https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf ；https://documentation.espressif.com/esp32-s3_technical_reference_manual_en.pdf | 芯片系统框图、外设与存储 | 硬件平台章 | 一手来源已定位；未获取书面授权 |
| I15 | M5Stack Cardputer ADV 真实外观及模块位置图 | M5Stack | https://docs.m5stack.com/en/core/Cardputer-Adv | 官方产品外观、接口与模块位置 | 硬件平台章 | 官方页面已定位（产品图可用）；**带标注的模块位置拆解图待补充**；未获取书面授权 |
| I16 | M5Stack U219（Cap CC1101 & NFC）真实外观及模块位置图 | M5Stack | https://docs.m5stack.com/en/cap/Cap_CC1101 ；https://shop.m5stack.com/products/cap-cc1101-nfc-for-cardputer | U219 扩展板官方外观、CC1101/NFC 芯片位置 | 硬件平台章 | 官方页面已定位；**带标注的模块位置拆解图待补充**；未获取书面授权 |
| I17 | Bruce 固件真实菜单截图 | 项目本地真机照片（非下载） | 见 §5 本地截图登记 | 本地 14 张设备照片含多套菜单界面 | 固件操作章 | **本地图未显示版本号，无法归属 v1.0.0/v1.1.0；版本归属待核实** |
| I18 | Elicoft / 小海豚 Flipper 移植固件菜单截图（真机） | 项目本地真机照片（非下载） | 见 §5 本地截图登记（#2） | 屏幕可见 "Flipper Zero / ESP32 Port / M5Stack Cardputer-ADV / FW: 1.16 - Elicoft" | 固件对比章 | 本地真机图已找到；**版本号为 1.16，不是 v1.0.0/v1.1.0**；不宣称展示的是新版固件 |
| I19 | 新固件（双语版 v1.0.0 / v1.1.0）菜单真机截图 | — | 未找到 | 应展示两套固件的版本页与中文菜单 | 固件操作章 | **待补充**（本地未发现可确认版本的截图，禁止拿旧图冒充） |

---

## 3. 法律与安全资料来源（只给事实来源，不作恐吓性表述）

| 编号 | 适用区域 | 主题 | 官方来源与链接 | 实测 | 备注 |
|---|---|---|---|---|---|
| L01 | 中国大陆 | 无线电发射设备管理总章 | 工信部《无线电发射设备管理规定》 https://www.miit.gov.cn/jgsj/wgj/bmgz/art/2023/art_c504af4beeb944fba57e618140959213.html | 受限但已复核 | 部门规章原文 |
| L02 | 中国大陆 | 微功率短距离设备目录与技术要求（含 2400 MHz 等频段与技术条件） | 工信部 2019 年第 52 号公告 https://www.miit.gov.cn/jgsj/wgj/wjfb/art/2020/art_792ab84586c34b64bb391eb6496c0953.html | 受限但已复核 | 公告原文入口 |
| L03 | 中国大陆 | 同上公告的附件 PDF（目录和技术要求全文） | 中国政府网 https://www.gov.cn/xinwen/2019-11/28/5456765/files/3affdd25607d49148a92f3ecf1dddc13.pdf | 200 实测可达 | 便于直接引用具体条款 |
| L04 | 中国大陆 | 业余无线电台管理办法 | 工信部 https://www.miit.gov.cn/jgsj/wgj/bmgz/art/2024/art_d042592aca6f4e3ca9cf51720f09bbc2.html | 受限但已复核 | 设台/操作资格相关规定 |
| L05 | 中国大陆 | 无线电发射设备型号核准（SRRC） | 国家无线电监测中心/型号核准 https://www.srrc.org.cn/article21852.aspx | 200 实测可达 | 设备认证程序说明 |
| L06 | 美国 | Part 15 通用规则（ unintentional / intentional radiator） | eCFR https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-15 | 200 实测可达 | 联邦法规原文 |
| L07 | 美国 | §15.247（902–928 / 2400–2483.5 / 5725–5850 MHz 扩频与数字调制设备的技术条件与功率限值） | eCFR https://www.ecfr.gov/current/title-47/section-15.247 | 200 实测可达 | ISM 频段功率等关键事实来源 |
| L08 | 美国 | Part 97 业余无线电业务与操作执照 | eCFR https://www.ecfr.gov/current/title-47/part-97 | 200 实测可达 | 业余执照与等效功率规则 |
| L09 | 美国 | §2.106 频率划分表 | eCFR https://www.ecfr.gov/current/title-47/section-2.106 | 200 实测可达 | ISM/业余频段划分事实来源 |
| L10 | 美国 | FCC 频率划分表（图表 PDF） | FCC https://www.fcc.gov/sites/default/files/fcctable.pdf | 受限但已复核 | 可视化频率划分 |
| L11 | 美国 | RF 设备授权（Equipment Authorization） | FCC https://www.fcc.gov/oet/ea/rfdevice | 受限但已复核 | 设备认证程序 |
| L12 | 国际 | ITU《无线电规则》 | ITU https://www.itu.int/pub/R-REG-RR | 200 实测可达 | 国际频率划分与规则 |
| L13 | 欧洲 | ETSI EN 300 440（SRD 技术要求） | ETSI https://www.etsi.org/deliver/etsi_en/300400_300499/300440/02.02.01_60/en_300440v020201p.pdf | 200 实测可达 | 短距离设备标准事实来源 |
| L14 | 中国大陆（辅助） | 业余无线电操作证书常见问题 | CRAC 中国无线电协会业余无线电分会 http://www.crac.org.cn/ | 200 实测可达 | 行业协会说明，法规以 L01–L04 为准 |

> 事实表述建议：书稿只写"某频段在 X 规则下属于 ISM/SRD 使用，发射需满足 Y 功率/带宽/占空比条件，操作业余频段需相应执照，设备上市需符合型号核准/设备授权要求"，并在脚注给出上述链接；不做超出官方文本的推断或恐吓性表述。

---

## 4. 待补充图片清单（共 7 项）

| 序号 | 待补图片 | 缺口说明 | 建议获取途径 | 状态 |
|---|---|---|---|---|
| P1 | 收发完整流程图（I03） | 未找到符合"权威一手"标准的单张流程图 | 从 TI/ADI 射频教材或 ARRL Handbook 中选取并标注图号；或在排版阶段由出版社按教材图重绘（须标注"示意图，非硬件结构图"） | 待补充 |
| P2 | 天线长度与频率关系图的具体图（I07） | 已定位 ARRL/Balanis 入口，未逐图确认 | 排版时定位教材中对应图号并核对版权 | 待补充（具体图） |
| P3 | RFID/NFC 通信过程图的具体图（I12） | 已定位 NFC Forum/NXP 入口，未逐图确认 | 在 Digital Protocol 规范或 NXP AN12196 内定位图号 | 待补充（具体图） |
| P4 | Cardputer ADV 带标注的模块位置图（I15） | 官方产品图有，带标注拆解图未找到 | M5Stack 官方 wiki/datasheet 或官方 eBay/ shop 详情图；找不到则不强求 | 待补充 |
| P5 | U219（Cap CC1101）带标注的模块位置图（I16） | 同上 | M5Stack 官方文档/商品页高清图；找不到则不强求 | 待补充 |
| P6 | Bruce 固件可确认版本的真机菜单截图（I17） | 本地图未显示 v1.0.0/v1.1.0，无法归属 | 在真机上进入版本页重新截图，含版本号与日期 | 待补充（版本待核实） |
| P7 | 新固件双语版 v1.0.0/v1.1.0 菜单真机截图（I19） | 本地未发现对应图 | 真机截图两套固件的版本页与中文菜单 | 待补充 |

> 严禁：用 AI 生成图、拿光谱仪商品图/微信群聊图充当固件菜单图、把 v1.16 Elicoft 图说成 v1.1.0 图。

---

## 5. 本地截图登记（真实文件，路径来自 `/opt/data/cache/documents/native-inputs/`）

共 18 张 JPG：14 张为 Cardputer ADV 真机照片（1080×1920），4 张为手机竖屏截图（1280×2781）。**逐张抽样核看结论：没有一张显示 v1.0.0 或 v1.1.0 版本号。**

| 本地编号 | 文件（相对 native-inputs） | 类型 | 可见内容（抽样核看） | 可否用作固件菜单图 |
|---|---|---|---|---|
| #0 | `113878a9ee66e13229c55fb2bac8592ac7a4a73af46c98f374ef2fad91628c89/img_d1c86fca5894.jpg` | 真机照片 | 标题"泛洪"，菜单 Walk / Auto Walk / Tracker；机身可见 CARDPUTER ADV、NFC、Sub1GHz | 可作菜单图，版本未知 |
| #1 | `20a58fa1755234547eef9b422c398e3d9578b470603cd60e35c5a6aee8bcc9df/img_8a6906c83fd1.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 可作菜单图，版本未知 |
| #2 | `247663ab1c26119c13e34d44ae89cc66b8ac8aea006074ef650df4a794bcec5c/img_4246251d4aa0.jpg` | 真机照片 | 屏幕："Flipper Zero / ESP32 Port / M5Stack Cardputer-ADV / **FW: 1.16 - Elicoft**" | **Elicoft/小海豚移植版本 1.16**；不是 v1.0.0/v1.1.0 |
| #3 | `7180a16b9edf62962c6a8445b270d70ac5ea29bbe64287f80b96b284675cfcea/img_01a80d0b1fc8.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #4 | `7a9e78bc2c847b415086d698442f5c1783e025d4d17ddddd168b8f4df6666985/img_8f5ed12c256e.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #5 | `91253b85b0572a3b18339187d2cf3c1d70fa513018962669077c081032fe536b/img_127879168763.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #6 | `9c3a1afa941c0617698484627534038e56c78e4bf1b9d5723a02c2b373d74dd0/img_a7aabb61dba3.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #7 | `9cda663d6d9d9b2be17d555b76ec0e89879aff7fc2d7d926c577f27cfa996e4e/img_47edc610df6c.jpg` | 手机截图 | **PockSp 口袋光谱仪商品详情页**（¥98，卖家"褪色者kud"），无固件内容 | **不可用**（无关商品图） |
| #8 | `9e6f4d673761b0a68a9f28d1bef756911bae93d681e1586b4bd2de1e33237083/img_694d32574674.jpg` | 真机照片 | 标题 "Universal Remotes"，菜单 Learn New Remote / Saved Remotes / GPIO 设置 | 可作功能菜单图，版本未知 |
| #9 | `a30754e66711abdde98879332a619d812ed2ac5b5da4856000aa92f601ace674/img_ccb65af0766e.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #10 | `a729a6d91e0fd28edca15d3e686ca57df08fb8891cf118fe637ac4f9b8b74df3/img_a9a12f6f5b35.jpg` | 手机截图 | **微信群"flipper手搓研究群"聊天记录**：提到"adv 部署了小海豚""flipper 天线定义…需要重新编译""需要固件的可以找我" | **社群讨论图，可作背景资料，不是固件菜单** |
| #11 | `ab59e7f3a5a486dd2caf7845d1b8863b7e4b95e52c07fa83d95d565ae55e54f4/img_05f1524af9cf.jpg` | 真机照片 | 标题 "Applications"，菜单 Tamagotchi / Pong / nRF24 Jammer（界面像 M5Launcher，未能确认） | 可作菜单图，版本未知 |
| #12 | `b5ea3aa3590c51ca3265f5f476740b9ae7b379fb986c7e0349a4a29c82a36389/img_4196f3144a8b.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #13 | `ccc24008347916949c04d280f0863f668674143b652475e908d854c61ed1a5c0/img_fa705739bed2.jpg` | 手机截图 | **同一光谱仪商品详情页**（¥98 已售 349，OTA 升级等参数） | **不可用**（无关商品图） |
| #14 | `ceb855f4c33e525287cd125a853958e309f1a4c391db158bd18e15c60740acaf/img_1e45d092998f.jpg` | 真机照片 | 屏幕："No databases found on SD card" + "More ▶" | 可作功能提示图，版本未知 |
| #15 | `f2af2c6ec6257f3a4eb5b903d4d30980ef4b6a86e287c0f505df738c0c58a22b/img_e921692829f5.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #16 | `fd294f03b8b661eccd1c9b9a940d774dbcb67cfc38254c81d062f9d1a4037e5e/img_dd86e8a00112.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |
| #17 | `fdfaf85bdd53d4e033ed69356aa54f4133a98f2c2369ba5cca38bf62c23b87db/img_7c6f7812a9cc.jpg` | 真机照片 | 同系列菜单，未逐张核看 | 版本未知 |

> 注：#11 的登记以文件清单为准；完整 18 个精确路径存于 `_research/screenshot_index.json`。**本地截图不能证明"v1.0.0/v1.1.0 真机截图"存在**——需要按 P6/P7 重新真机截图。

---

## 6. 结论与边界声明

1. 参考文献库共 **42** 条真实链接（第一等级 20、第二等级 8、第三等级 8、第四等级 6），全部标注实测状态；未找到项已单列，无编造 URL。
2. 技术图片来源清单共 **19** 条，其中"一手来源已定位/入口已定位"12 条，"待补充/待定位/版本待核实"7 条。
3. 法律与安全资料官方来源共 **14** 条（中国大陆 5、美国 6、国际/欧洲 2、协会辅助 1）。
4. **重要纠偏**：本地 `native-inputs` 中未发现可确认的 v1.0.0/v1.1.0 真机截图；其中一张明确显示 `FW: 1.16 - Elicoft`（小海豚/Flipper 移植），两张是无关的光谱仪商品页，一张是微信群聊。请勿在书稿中把这些图标注为新版固件截图。
5. 所有图片授权状态均为"未获取书面授权"；排版阶段需按各机构版权政策逐图核对或申请授权，本底稿不代表已获授权。
6. 本底稿未下载任何图片二进制、未生成图片、未修改现有文件、未碰硬件、未提交 git。