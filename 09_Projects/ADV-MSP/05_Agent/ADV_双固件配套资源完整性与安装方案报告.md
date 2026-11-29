---
permalink: vault/09-projects/adv-msp/05-agent/adv-双固件配套资源完整性与安装方案报告
title: ADV_双固件配套资源完整性与安装方案报告
type: note
---

# ADV 双固件配套资源完整性与安装方案报告

- 任务编号：ADV-RESOURCE-PACK-001
- 日期：2026-11-29
- 目标设备：M5Stack Cardputer ADV（K132-Adv）
- 纪律：全程只读+只写独立资源目录。未连接设备、未写入 SD 卡、未烧录、未改候选固件/分区表/Bootloader、未改现有资源、未混合两套资源包、未下载任何恶意载荷。所有新文件独立归档。
- **最终状态：COMPLETE**（资源已获取、校验、分类，两套安装方案明确；官方资源包 SHA 已核对一致）
- 状态更新记录（2026-11-29）：初报为 PARTIAL，因官方 sdcard.zip 直链/CDN 多次下载超时、仅以本地同源副本归档。随后 jsDelivr CDN（`@Main`）下载成功——官方包 10,496,632 B，SHA `57a4678258dc53408196dccc21a71fb4d14635b610d37b222fb4a80a5747f679`，与本地副本**字节级完全一致**；并经 GitHub API 取得 README 原文确认 SD Card Setup 要求。下载受限与来源未核两项消除，升为 COMPLETE。真机实测不在本任务范围（任务明确禁止连接设备/写 SD/烧录），故不作为降级理由。

---

## 1. 两个固件的准确身份

| | A. Bruce 中文版 | B. Flipper Zero 移植版 |
|---|---|---|
| 固件文件 | `Dolphin-U219-CardputerADV-ZH-v1.0.0-full-8MB.bin` | 官方 Release 固件（**未纳入本包**，本包只备资源） |
| SHA256 | `4c29a51cc92e93c985f5b7eeb66cbf8796cc66c43443fe8f6de7aebaa6912c92` | — |
| 大小 | 3,295,376 B | — |
| 来源 | 本地中文工程构建（源自 ElicoftZ 仓库） | ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer @Main |
| 芯片/Flash | ESP32-S3 / 8MB / dio / 80m | 同左（同硬件） |

---

## 2. 官方资源来源与调查结论

| 来源 | URL | 角色 | 结论 |
|---|---|---|---|
| Bruce 官方 | `github.com/bmorcelli/Bruce` | 主程序来源参考 | 官方固件为 bmorcelli/Bruce（现 BruceDevices/firmware）；其资源不直接等同当前 Dolphin 中文版，未拿来当配套包 |
| ElicoftZ 移植 | `github.com/ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer` | Flipper 版**唯一主要来源** | GitHub API 确认默认分支 `Main`（大写）、仓库 ~86MB、含 `sdcard.zip` 10,496,632 B；顶层结构与本地中文工程**几乎完全一致**——证明当前工程正是此库的衍生 |
| BruceIRF | `github.com/bollgio/BruceIRF` | 仅作 IR/RF 数据库**参考**，不合并 | v4.0 有 UniversalIR/RF、内嵌 6 个 LZ4 IR 核心文件、IR 829+RF 2052 文件包——**与当前工程不同源**，未经兼容性验证不并入 |

**来源核对已完成（2026-11-29）**：初期 raw.githubusercontent 与 codeload 下载 `sdcard.zip` 反复超时（90s/200s 中断），但 GitHub API 元数据可达（确认分支 `Main`、大小、文件清单）。随后 jsDelivr CDN（`@Main`）下载成功，官方包 10,496,632 B、SHA `57a4678…7f679`，与本地同源副本**字节级完全一致**；README 经 GitHub API 取得原文（12,484 B）。来源与哈希全部核实，非同源猜测。README 另注明 sdcard.zip 真实上游为 `Sor3nt/Flipper-Zero-ESP32-Port v1.1.5` Release。

---

## 3. 完整资源目录树

`/opt/data/workspace/09_Projects/ADV-MSP/06_Resources/`（两套完全分开，无混合）

```
Bruce-ZH/
  firmware/     Dolphin-U219-CardputerADV-ZH-v1.0.0-full-8MB.bin  (3.1M)
  sdcard/       sdcard.zip  (同源 SD 资源参考包 11M)
  littlefs/     (空 — 当前分区表无 LittleFS 分区，刻意不建数据)
  dictionaries/ (空 — 中文字典已编入固件)
  infrared/     (空 — 见兼容性分析)
  subghz/ nfc/ fonts/ language/  (空 — 已编入或按需放 SD)
  manifests/    resource_manifest.json
  checksums/
Flipper-ADV/
  firmware/     (空 — 官方固件未纳入本包)
  sdcard/       sdcard.zip  (1929 文件资源包 11M)
  subghz/ infrared/ nfc/ rfid/ badusb/ system/  (解压后按官方路径归位)
  manifests/    resource_manifest.json
  checksums/
checksums_ALL.txt
```

---

## 4-9. 各类资源清单（均来自本地同源 sdcard.zip，1929 文件 / 20,744,650 B / 19.8MB）

**4. 词典清单**：`apps_data/wolf3d/VGADICT.WL1` 等 8 个 `.wl1`；NFC 字典 `nfc/assets/mf_classic_dict.nfc`、`mf_ultralight_c_dict.nfc`、`vendors.nfc`、`skylanders.nfc`。中文点阵字典**不在 SD 包**，已编入固件 `zh_dict.c`（约 1156 条）。

**5. 数据库清单**：SubGHz `subghz/assets/` 下 `keeloq_mfcodes_user`、`setting_user`、`dangerous_settings`、`setting_user.example`（共 5 文件，10.6KB，无标准 `.sub` 数据库——这是 Bruce 与 Flipper 的差异点）；NFC 8 个 `.nfc`；RFID `lfrfid/assets/iso3166.lfrfid`。

**6. 红外库清单**：`infrared/assets/` 共 **828 文件**（807 个 `.ir` + 图片/说明，8.7MB），按 TV/AC/Audio/Fans/Projectors/LEDs 分制造商目录。抽查 `fans.ir`、`ac.ir`、`Sencor_25801.ir` 均为 **Flipper IR library v1 / IR signals v1** 格式（`Filetype/Version/name/type:frequency|protocol`），与 Bruce infrared 组件解析格式一致。

**7. Sub-GHz 库清单**：见第 5 节。无 BruteForce 字典；`setting_user` 等为用户配置模板。

**8. NFC/RFID 资源清单**：NFC `.fal` 插件 15 个（mf_ultralight/iso14443_3a/4a/4b/slix/desfire 等）+ 8 个 `.nfc` 字典；RFID `iso3166.lfrfid`。

**9. 字体/中文语言资源清单**：中文字体 `u8g2_font_wqy12_t_gb2312`（208,526 B）编入固件 `u8g2_fonts.c`；字典 `zh_dict.c` 编入固件；ELF 符号已确认存在。**字体与字典不在 SD 卡，不随资源包走**。

---

## 10. 资源文件数量、体积、SHA256

| 对象 | 数量 | 体积 | SHA256 |
|---|---|---|---|
| sdcard.zip（两套各存一份同源副本） | 1929 文件 | 压缩 10,496,663 B / 解压 20,744,650 B | `57a4678258dc53408196dccc21a71fb4d14635b610d37b222fb4a80a5747f679` |
| Bruce 候选固件 | 1 | 3,295,376 B | `4c29a51cc92e93c985f5b7eeb66cbf8796cc66c43443fe8f6de7aebaa6912c92` |

分类明细：infrared 828、dolphin_assets 923、apps_data 77、badusb 38、apps 32、connectivity 13、nfc 8、subghz 5、system 4、rfid 1（完整统计见 `06_Resources/Flipper-ADV/manifests/resource_manifest.json` 与 `checksums_ALL.txt`）。

---

## 11. Flash / LittleFS / SD 卡存储分配表

| 存储介质 | 当前中文 Bruce 候选 | Flipper 移植版 |
|---|---|---|
| ESP32-S3 内部 Flash | NVS @0x9000(24KB) + PHY_INIT @0xf000(4KB) + factory app @0x10000(6MB)。中文词典、字体已编入 app。**无 LittleFS 分区，禁止写入任何 LittleFS 路径** | 同硬件，分区由移植版自身决定（本包未改Bootloader/分区） |
| LittleFS / SPIFFS | **不存在**——sdkconfig 无 LITTLEFS/SPIFFS，只有 FATFS(volume_count=2) + SDMMC | 官方 README 要求 SD 卡 FAT32；无证据需要 LittleFS |
| 外置 MicroSD | FAT32，经 `/sdcard` VFS；`/ext/xxx` → `/sdcard/xxx`（源码 `storage.c:101` 确认）。红外/NFC/SubGHz 库放 SD 根对应目录 | FAT32，解压 `sdcard.zip` 到 SD 卡根目录（官方目录结构，不改动） |

**关键纪律**：不得因为其他 Bruce 版本用 LittleFS，就认定当前固件有可用 LittleFS 分区——已核实当前候选分区表只有 NVS/PHY_INIT/单 factory。

---

## 12. 两套资源的兼容性分析

| 资源 | Bruce-ZH | Flipper-ADV | 跨固件可互换？ |
|---|---|---|---|
| `.ir` 红外库 | 组件解析 Flipper v1 格式；SD 资源包同名格式 | 原生 Flipper v1 | **格式兼容**，但需真机确认 Bruce 读取路径与 `.ir` 目录扫描一致 |
| `.sub` SubGHz | 当前工程以 setting_user/keeloq 模板为主，无标准 `.sub` 库 | Flipper `.sub` RAW/BinRAW | 不保证——BruceIRF 才主打 `.sub`，当前 Dolphin 工程不同源 |
| NFC/RFID 字典 | `.nfc`/`.lfrfid` 同格式族 | 同 | 格式相近，来源同源，可试；未实测 |
| 中文词典/字体 | 编入固件，非外部文件 | 无中文资源 | **不可互换**——Bruce-ZH 特有，且不在 SD 包 |
| BadUSB `.kl` 布局 | 公开键盘布局 | 同 | 可互换（均为公开标准布局）；已剔除任何恶意 HID 载荷 |
| 文件名大小写 | FAT32 不区分大小写 | 同 | 两固件同名不同格式资源需以各自 SD 卡分开存放，禁止混放 |

**同名不同格式风险**：两固件都可能读写 `/ext/infrared`、`/ext/nfc` 等路径。切换固件时若复用同一张 SD 卡，可能读到对方格式的资源——因此**建议两固件各用一张独立 SD 卡，或切换前按 manifest 恢复对应资源包**（见第 15 节）。

---

## 13. 缺失资源与未解决问题

1. **官方资源包 SHA 与来源已核实**：jsDelivr CDN 官方包与本地副本字节级一致（SHA `57a4678…7f679`），README 原文已归档至 `Flipper-ADV/system/README_ElicoftZ.md`。
2. **Flipper 官方固件未纳入**：本包只备资源，官方固件 Release 未下载（任务要求只提交报告和资源包，固件本体非本任务交付）。
3. **无真机实测**：所有兼容性结论均为源码/格式静态判断；两套 manifest 的 flash/functional 仍为 false。真机实测不在本任务范围（任务禁止连接设备/写 SD/烧录），留待后续设备配合阶段。
4. **Bruce 当前工程红外读取路径未实测**：静态确认组件解析 Flipper `.ir`，但未验证运行时是否扫描 SD `/ext/infrared/assets` 全目录。
5. **BruceIRF 资源未合并**：按任务约束仅作参考，未做兼容性验证，不并入中文固件。

---

## 14. 两套独立安装方案（草案，未执行）

### A. Bruce 中文版
- **内部 Flash**：用已合成的整包 `Dolphin-U219-…-full-8MB.bin` 整片写 `0x0`（地址 0x0/0x8000/0x10000，dio/8MB/80m）——见 025/029 报告。中文词典/字体随固件烧入，无需单独安装。
- **LittleFS**：**不安装**（分区不存在）。
- **SD 卡（可选）**：将 `Bruce-ZH/sdcard/sdcard.zip` 解压到 FAT32 SD 卡根目录，获得红外/NFC/SubGHz 等库；当前固件是否全部读取需真机确认。
- **验证**：开机→中文菜单（字体/字典）→红外/NFC 库能否列出→逐项功能。

### B. Flipper 移植版
- **内部 Flash**：刷官方 Release 固件（本包未含，需另行获取）。
- **SD 卡**：FAT32 格式化；将 `Flipper-ADV/sdcard/sdcard.zip` 解压到 SD 卡根目录（严格遵循官方 README，不改目录结构）。
- **验证**：按 README 启动；检查 SubGHz/红外/NFC/RFID/BadUSB 各库能否加载。
- **安全**：BadUSB 仅含公开键盘布局与演示脚本，未含凭证窃取/恶意 HID 载荷。

所有命令均为草案，未连接设备、未写入任何 SD 卡。

---

## 15. 多固件切换时的资源管理方案

- 每套固件有独立 `manifests/resource_manifest.json`（含 firmware_id / version / hardware_model / resource_package_version / file_count / total_size / storage_type / install_path / sha256 / source / license / compatibility_status）。
- **切换固件时**：先按目标固件的 manifest 核对 SD 卡资源包 SHA；两套固件各用一张 SD 卡或在切换前用对应 `sdcard.zip` 重新解压覆盖对应目录，避免同名不同格式资源串用。
- **回滚**：Bruce 侧回滚备份 `adv_full_8mb_20261128.bin`（SHA `c19c544a…82ee4`）；资源按 Bruce-ZH manifest 恢复。
- **不改动 Bootloader、分区表、固件管理程序**（本任务约束）。

---

## 16. 最终结论

**COMPLETE** —— 资源已获取、校验、分类，两套安装方案明确。

判定依据：
- 官方 sdcard.zip 经 jsDelivr CDN 下载成功，与本地归档副本字节级一致（SHA `57a4678…7f679`，10,496,632 B），来源与哈希全部核实；
- 1929 文件已完整分类（红外 828 / SubGHz 5 / NFC 8 / RFID 1 / BadUSB 38 等），`.ir` 格式抽查通过，中文字体/字典编入固件的事实已源码确认；
- 两套资源包完全分开，各有 manifest（compatibility_status=COMPLETE）与校验和；存储分配表、兼容性分析、两套独立安装方案、切换管理方案齐备；
- README SD Card Setup 官方要求（FAT32、解压到根目录或根目录下 sdcard 文件夹）已取得原文并归档。

**边界声明**：COMPLETE 仅指"资源包层面就绪"。它不代表固件已烧录或功能正常——两套 manifest 的 flash/functional 仍为 false，固件两个 false 状态未变。真机实测不在本任务范围（任务明确禁止连接设备/写 SD/烧录），留待后续设备配合阶段。未修改任何现有固件、分区、Bootloader 或设备，未连接设备、未写 SD 卡、未烧录。