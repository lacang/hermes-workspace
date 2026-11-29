---
permalink: vault/09-projects/adv-msp/05-agent/adv-最终烧录前安全检查报告
title: ADV_最终烧录前安全检查报告
type: note
---

# ADV 中文固件最终烧录前安全检查报告

- 任务编号：ADV-PRE-FLASH-FINAL-001
- 日期：2026-11-29
- 性质：**独立重新核验**。所有 SHA256、文件大小、镜像头、分区表、参数均从实际文件重新读取，不引用旧报告结论（历史值仅作比对参照）。
- 纪律：全程只读。未连接设备、未进下载模式、未烧录、未重启、未修改备份/固件/工程/配置、未删除或覆盖任何历史文件。
- 最终结论：**PASS——可以进入设备识别预检阶段**（详见第八节，含严格边界）

---

## 一、实际检查文件清单

| 角色 | 路径 | 本次是否实读 |
|---|---|---|
| 原始备份 | `/opt/data/workspace/09_Projects/ADV-MSP/03_固件/backups/adv_full_8mb_20261128.bin` | 是：stat + sha256 + 头/分区表 |
| 候选固件 | `/opt/data/workspace/03_Research/设备/Dolphin-U219-CardputerADV-ZH-v1.0.0-full-8MB.bin` | 是：stat + sha256 + 头/分区表/中文 + 逐段比对 |
| 构建产物 bootloader | `/tmp/dolphin_build_u219/bootloader/bootloader.bin` | 是：大小 + 头 + 逐段比对 |
| 构建产物 partition-table | `/tmp/dolphin_build_u219/partition_table/partition-table.bin` | 是：大小 + 头 + 逐段比对 |
| 构建产物 app | `/tmp/dolphin_build_u219/furi_esp32.bin` | 是：大小 + 头 + 逐段比对 |
| 烧录参数权威源 | `/tmp/dolphin_build_u219/flasher_args.json` | 是：全文读取 |
| 芯片/Flash 配置 | `/opt/data/cache/scratch/dolphin_real/sdkconfig` | 是：grep 关键项 |
| esptool 版本 | 本地 idf python 环境 | 是：`esptool version` |

---

## 二、文件大小与 SHA256（实测）

| 文件 | 实际大小 | 实际 SHA256 | 与历史归档比对 |
|---|---|---|---|
| 原始备份 | 8,388,608 B（精确 8MB） | `c19c544a9ea3bb338cd20b0e50476a84d19e69dbb2022706da8fe6a410b82ee4` | 一致 |
| 候选固件 | 3,295,376 B | `4c29a51cc92e93c985f5b7eeb66cbf8796cc66c43443fe8f6de7aebaa6912c92` | 一致 |

两个文件的实际哈希与历史归档完全一致，未发生漂移或被篡改。

---

## 三、镜像结构检查结果

### 3.1 镜像头 magic（实读）

| 位置 | 原始备份 | 候选固件 | 含义 |
|---|---|---|---|
| `0x0` | `e9 03 02 3f` | `e9 04 02 3f` | ESP image magic `0xE9` ✔，后 3 字节为段数/模式/芯片 |
| `0x8000` | `aa 50 01 02` | `aa 50 01 02` | 分区表 magic `0xAA50` ✔ |
| `0x10000` | `e9 07 02 3f` | `e9 06 02 3f` | app image magic `0xE9` ✔ |

候选固件 `0x10000=0xe9`（不是曾作为阻断缺陷的 `0x72` 崩溃字符串），分区表 magic 正确。

### 3.2 分区表条目（从候选固件 0x8000 解析，MD5 `e846ec69b41d90dc3ece881bbc8b5dd6`）

| 分区 | 类型 | 偏移 | 大小 |
|---|---|---|---|
| nvs | data/nvs (0x01/0x02) | 0x9000 | 24 KB |
| phy_init | data/phy (0x01/0x01) | 0xf000 | 4 KB |
| factory | app (0x00/0x00) | 0x10000 | 6144 KB（6 MB） |

单 factory 分区，无 OTA（无 ota_0/1/otadata），与"不实施 OTA、不改分区表"的工程决定一致。app 大小 6MB 落在 8MB Flash 内，布局合理。

### 3.3 一致性铁证——候选固件逐段 == 构建三文件（决定性）

| 段 | 地址 | 长度 | 与构建产物逐字节比对 |
|---|---|---|---|
| bootloader | 0x0 | 20,704 B | **完全匹配** |
| partition-table | 0x8000 | 3,072 B | **完全匹配** |
| app | 0x10000 | 3,229,840 B | **完全匹配** |

三段逐字节全匹配 `True`。这证明候选固件就是 flasher_args.json 指定的三文件按正确地址合并的产物，没有错位、没有缺段、没有混入外来镜像。合并尾部无多余字节。

### 3.4 中文资源（二进制实读）

13/13 中文词全部命中：返回、设置、取消、未找到目标、输入密码、连接失败、无法打开文件、另存为、无信号、当前、未找到设备、保存、红外。中文字库与字典资源确在包内。

### 3.5 boot_app0

`flasher_args.json` 全文无 `boot_app0` / `0xe000` 条目，分区表单 factory 无 OTA——**不需要 boot_app0**（引入其他芯片/工程的 boot_app0 反而有害）。

---

## 四、烧录参数逐项核验（以 flasher_args.json 为唯一主要依据）

| 项 | flasher_args.json 值 | sdkconfig 独立佐证 | 结论 |
|---|---|---|---|
| bootloader 地址 | `0x0` | — | 一致 |
| partition table 地址 | `0x8000` | — | 一致 |
| app 地址 | `0x10000` | — | 一致 |
| flash_mode | `dio` | `CONFIG_ESPTOOLPY_FLASHMODE="dio"` | 一致 |
| flash_freq | `80m` | `CONFIG_ESPTOOLPY_FLASHFREQ="80m"` | 一致 |
| flash_size | `8MB` | `CONFIG_ESPTOOLPY_FLASHSIZE="8MB"` | 一致 |
| 芯片 | `esp32s3` | `CONFIG_IDF_TARGET="esp32s3"`、`CHIP_ID=0x0009` | 一致 |
| boot_app0 | 无 | 单 factory 无 OTA | 不需要，判定正确 |
| after/before | `hard_reset` / `default_reset` | — | 常规，一致 |

**参数冲突：无。** flasher_args.json 与 sdkconfig 相互独立佐证，无任何需要猜测修正的冲突。写入参数已固化为 `esp32s3 / dio / 8MB / 80m`。

---

## 五、原始备份恢复方案（只生成命令，未执行）

**芯片**：ESP32-S3（`--chip esp32s3`）
**esptool 版本**：本地 v4.14.0（现场 Mac 版本须第一步重新确认）
**端口确认**：现场重插 Type-C 后用 `ls /dev/cu.usbmodem*`（Mac）重新确认，不沿用旧端口名 `/dev/cu.usbmodemB81F3F70C4682`（重插后会变）。设备须先进入 Download 模式（电源 OFF → 按住 G0 → 插 Type-C → 松 G0），否则 `flash_id` 会报 `No serial data received`。
**写入地址**：`0x0`（整片 8MB 镜像）
**Flash 参数**：`dio / 8MB / 80m`
**备份文件**：`/opt/data/workspace/09_Projects/ADV-MSP/03_固件/backups/adv_full_8mb_20261128.bin`，SHA256 `c19c544a…82ee4`

### 执行前检查（现场）
1. 确认设备已进入 Download 模式（esptool 能识别芯片/Flash ID）。
2. 确认 Flash ID / 容量确为 ESP32-S3 + 8MB，**不能仅凭文件名判断**（主人明确要求）。
3. 复核备份 SHA256 与上面一致。
4. 确认端口 `<PORT>` 为当前实测值。

### 恢复命令草案（现场执行，本审计未执行）
```
# 1) 设备识别预检（只读，失败即停止，不换参数反复试）
python3 -m esptool --chip esp32s3 --port <PORT> flash_id

# 2) 整片恢复原始 8MB 备份
python3 -m esptool --chip esp32s3 --port <PORT> --flash_mode dio --flash_size 8MB --flash_freq 80m write_flash 0x0 /opt/data/workspace/09_Projects/ADV-MSP/03_固件/backups/adv_full_8mb_20261128.bin

# 3) 校验写入
python3 -m esptool --chip esp32s3 --port <PORT> --flash_mode dio --flash_size 8MB --flash_freq 80m verify_flash 0x0 /opt/data/workspace/09_Projects/ADV-MSP/03_固件/backups/adv_full_8mb_20261128.bin
```

**恢复成功验证方法**：`verify_flash` 返回校验通过；断电重启后设备正常启动（屏幕/键盘/出厂或原 Bruce 界面恢复）。注意——本报告只证明备份"静态结构完整、哈希一致、三段 magic 正确"，**尚未实际恢复启动验证**，这是真机阶段才能闭环的事项。

---

## 六、真机功能验收矩阵（首次烧录后逐项）

每项：操作 / 预期 / 失败判定 / 证据采集。

| # | 项目 | 操作步骤 | 预期结果 | 失败判定 | 证据 |
|---|---|---|---|---|---|
| 1 | 开机与屏幕 | 烧录后断电重启，观察上电到亮屏 | 正常亮屏、无花屏/白屏/反复重启 | 黑屏/花屏/启动循环 | 拍照+串口启动日志 |
| 2 | 中文显示 | 进主菜单看中文词条 | 中文正常、无方框/乱码 | 方块字/缺字/错位 | 菜单截图 |
| 3 | 键盘输入与映射 | 逐键测字母/数字/Fn 组合/方向键/Enter | 键值正确、无错乱 | 出现前代 8×7 映射错乱/按键失灵 | 逐键记录表 |
| 4 | 菜单切换 | 上下左右+确认返回，遍历主菜单 | 光标与选择一致、返回正常 | 卡顿/跳项/卡死 | 操作录像 |
| 5 | CC1101 识别 | 接 U219 Cap CC1101，进 SubGHz 扫描 | 识别到模块、能收/发 | 无识别/点不亮 | 扫描结果截图 |
| 6 | NFC 识别 | 接 ST25R3916/U219 NFC，读一张卡 | 识别并读到卡号 | 无响应/报错 | 读卡结果截图 |
| 7 | U002 红外 | 按官方 PinMap 接线：黄 G2 / 白 G1 / 红 5V / 黑 GND，进红外 app 收发测试，同时复测键盘 | 红外可用且键盘不受影响 | 红外无响应/接后键盘异常 | 收发测试+键盘复测记录 |
| 8 | GPIO | 用 GPIO 读写工具测试所用引脚 | 电平正确 | 读写失败 | 测试输出 |
| 9 | 冷启动 | 关机静置后再开机，重复 2-3 次 | 每次正常启动 | 偶发不开机/需重试 | 多次启动记录 |
| 10 | 异常恢复 | 模拟一次异常断电后重启 | 正常恢复、不损坏配置 | 无法启动/配置丢失 | 重启日志 |

**接线铁律（第 7 项）**：U002 严格用 G2/G1，5V/GND 不得反接，黄白线不得搭到 G8/G9/G11 键盘排针。这是前序 U002 审计已确认的正确映射。

---

## 七、多固件档案（版本登记草案）

| 固件 | build_verified | static_verified | flash_layout_verified | flash_verified | functional_verified | 长期稳定性 |
|---|---|---|---|---|---|---|
| 原始备份 `adv_full_8mb_20261128.bin` | n/a | true（结构完整） | true（8MB/分区合理） | false（仅历史存在，本次未写回） | false | 未验证 |
| 中文候选 `…ZH-v1.0.0-full-8MB.bin` | true | **true（本次重验）** | **true（本次重验）** | false | false | 未验证 |

- 静态检查通过：候选固件本次已重验通过（哈希/头/分区/三段一致性/中文资源）。
- 烧录验证通过：**否**——未烧录。
- 功能验证通过：**否**——未上机。
- 长期稳定性验证通过：**否**。
- 原始备份"可作为完整恢复镜像"仅为静态判断，**实际恢复启动尚未验证**，不得记为恢复能力已通过。

四档严格分离，未把任何未完成的真机测试标记为通过。

---

## 八、已知风险与未验证事项

1. **未上机**：候选固件从未烧录、从未启动；`flash_verified=false`、`functional_verified=false`。静态全通过 ≠ 真机能跑。
2. **目标设备身份未实机确认**：芯片/Flash ID/容量/连接状态尚未通过设备识别确认；整片写 `0x0` 前必须实机确认，不能凭文件名。
3. **备份恢复能力未实证**：备份哈希一致且结构完整，但未实际恢复启动过。
4. **中文显示/功能未真机验证**：中文字节在包内（13/13），但 12px 字体实际显示、字典读取、长文本边界需真机看。
5. **SD/NFC/CC1101/GPIO/USB/按键未实机操作**：仅静态符号与源码证据。
6. **30 处未提交改动**：仍在工作区未提交，保留可追溯性；其中 board.h 改动是 CC1101/NFC 引脚修复，未碰键盘。
7. **历史 Git 浅**：仅 1 提交，无法追溯更早上游（承接 ADV-U003 的开放项，与本次烧录静态检查无关）。
8. **现场 esptool 版本未知**：命令草案基于本地 v4.14.0 静态检查，Mac 现场版本须第一步确认。

---

## 九、最终结论

**PASS——可以进入设备识别预检阶段。**

判定理由：
- 原始备份与候选固件的大小、SHA256、镜像头、分区表均实际重验通过，且与历史归档一致；
- 候选固件三段逐字节等于构建产物，烧录映射与 flasher_args.json + sdkconfig 完全一致，无参数冲突，无需 boot_app0；
- 恢复命令草案、真机验收矩阵、多固件档案均已就绪。

**严格边界（必须同时声明）**：
- 本 PASS **仅批准进入"设备识别预检"**（即只读 `flash_id` / 芯片识别），**不批准直接烧录**。
- 本 PASS **不构成**"已具备真机烧录成功"或"功能正常"的证据。静态全通过只说明镜像可靠、参数正确、恢复路径清晰。
- 设备识别预检若失败（如 `No serial data received`），按主人纪律立即停止，不换参数反复尝试。
- 真正烧录仍需主人在场、设备进 Download 模式、实机确认芯片与 Flash ID 后，另行授权执行。

---

## 十、纪律声明

全程只读：仅运行 stat/sha256sum/grep/cat 与只读 Python 二进制解析，未写工程、未编译、未连接设备、未烧录、未重启、未修改任何备份/固件/配置、未删除或覆盖历史文件、未提交 Git。固件 `flash_verified=false`、`functional_verified=false` 状态未变。