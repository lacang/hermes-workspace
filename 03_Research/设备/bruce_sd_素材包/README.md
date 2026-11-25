---
permalink: vault/03-research/设备/bruce-sd-素材包/readme
title: README
type: note
---

# Bruce SD 卡素材包（ADV / StickS3 通用）

结论：官方 `sd_files` 全套 + 官方没有的字典与 `.sub` 示例已补齐，可直接拷进 SD 卡根目录。素材 564 个文件、约 6.6 MB（笔记工具会自动给 `.md` 加 YAML 头，故逐文件 SHA-256 以 `素材清单.csv` 为准，落盘后已全量复核），另有 3 份中文说明/清单；逐文件来源见 `素材清单.csv`。**未做真机验证**（原因见第四节）。

## 一、怎么拷

1. SD 卡格式化为 FAT32（32GB 以内，别用 exFAT）。
2. 把本目录里的**内容**（不是本目录这一层文件夹）整体拷到卡的根目录，保持 `wordlists/`、`BruceRF/`、`BrucePCAP/`、`PortalTemplates/`、`BruceIR/`、`portals/`、`infrared/`、`scripts/`、`BruceJS/`、`themes/` 等目录位置不变。
3. 卡插回机器开机即可，Bruce 从 SD 根读这些路径；没插卡时部分功能回落到机身 LittleFS。

## 二、补齐后恢复的功能

| 素材 | 对应功能 | 缺了会怎样 |
|---|---|---|
| `ssid_list.txt`（15000 行） | WiFi → Karma Attack 的 Broadcast/Full 模式 | 只能广播内置少量默认名 |
| `wordlists/*.txt`（99,840 行口令 + 5 个短词典） | WiFi → WiFi Pass Recovery 握手包破解 | `/wordlists` 空，选不到字典，功能不可用 |
| `PortalTemplates/*.html`、`portals/{en,pt-br}/*.html` | Evil Portal / Karma 自动门户模板 | 只剩内置 Google、Router 两个模板 |
| `infrared/` + `BruceIR/`（218 个 `.ir`） | IR → Custom IR 按品牌机型发码 | 只剩内置 TV-B-Gone 通用码 |
| `BruceRF/*.sub`（11 个示例） | RF → Custom SubGhz 回放 | 无现成信号，只能现场先录再用 |
| `interpreter/` + `scripts/` + `BruceJS/` | JS 解释器示例脚本 | 解释器能跑但没现成示例 |
| `BrucePCAP/`、`Bruce/Terminal/` 等空目录 | 抓包/握手包/终端日志落盘点 | 固件会自建，先建好方便一次拷完 |
| `bruce.conf.example` | 配置模板 | 无模板，只能靠设备自动生成 |

两套目录并存是有意的：官方 `sd_files` 用 `infrared/`、`portals/`、`interpreter/`；当前 Bruce 主线（`custom_ir.cpp`、`karma_attack.cpp`、`interpreter.cpp`）实际从 `/BruceIR`、`/PortalTemplates`、`/scripts`、`/BruceJS` 读。两块板固件版本不同（ADV 1.17-zh / S3 1.16.1-cn），两套都放才不挑版本。

## 三、边界

- 字典仅用于**自己抓的握手包**；抓握手包只对自有 AP 做，测完即停。
- `.sub` 示例只对**自己家里的自有设备**试发射；433 MHz 国内 ISM 限 10 mW，不要打他人的门铃、遥控、道闸。
- 门户模板是固件自带示例；实际开热点用自己编的 SSID，不冒充附近真实商家名。
- T-files 仓库里的 Telegram 目录实际是 Linux 键盘记录/反弹壳工具，与 Bruce SD 无关且越界，**未纳入**。

## 四、验证状态与设备写入评估

- 素材包落盘后逐项核对：564 个素材文件、约 6.6 MB；`ssid_list.txt` 恰好 15000 行、`wordlists/100k-most-used-passwords-NCSC.txt` 99840 行；`素材清单.csv` 中每个文件的来源、字节数与 SHA-256 按落盘实际内容重新生成并全量复核通过。
- Mac 反向隧道在线（`ssh mac` 返回 `MAC_OK`），但串口枚举只有 `/dev/cu.BoseRevolveSoundLink` 和 `/dev/cu.Bluetooth-Incoming-Port`，**没有 `/dev/cu.usbmodem*`**——两块板当前没插 USB。因此无法读回设备文件列表，也无法经串口向 LittleFS/SD 写入，**未做真机验证**。
- 要真机验证时：插上板子的 USB（ADV 用机身 Type-C，就是烧录口），Mac 上按 `hardware-debug-over-ssh.md` 的闭环先 `python3 -c 'import glob; print(glob.glob("/dev/cu.*"))'` 找到端口，用 Bruce 串口命令读回根目录 `/` 的文件列表，再对 `wordlists/`、`BruceRF/`、`ssid_list.txt` 逐项确认；若走 LittleFS 则用串口写单文件，SD 卡仍建议拔卡用电脑拷。

## 五、来源

- 官方全套 273 文件：`https://github.com/BruceDevices/firmware/tree/main/sd_files`（复用本机已缓存源码包，未重复下载）。
- 口令表与 `.sub` 示例：`https://github.com/notyetaperson/T-files/tree/main`（`wordlists/`、`subghz/`）。
- 配置模板字段：`https://github.com/BruceDevices/firmware/blob/main/src/core/config.cpp` 的 `toJson()`；模板只含非敏感项，且命名为 `bruce.conf.example`，避免拷入后直接覆盖设备现有设置。