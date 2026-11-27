---
permalink: vault/03-research/设备/watch-verify-kit/readme
title: README
type: note
---

# C152 真机验证脚本包

在 Linux 容器内通过反向隧道操作 Mac 上的 C152（ESP32-S3 / USB-C＝USB-Serial-JTAG）。
本目录只有三个可执行脚本和本说明，无方案文档。

- 链路：本机 `ssh mac` → 跳板 `root@120.53.91.20` → `127.0.0.1:2222`（Mac 上 `ssh -R 2222:localhost:22` 建立）→ Mac 的 22 端口。
- SSH 配置固定用 `/opt/data/.ssh/config`（容器 HOME 下没有该配置，脚本显式 `-F`）；Mac 用户 `xuanbo`，密钥 `/opt/data/.ssh/mac_ed25519`，跳板密钥 `/opt/data/.ssh/id_vault`。可用 `SSH_CONFIG` / `SSH_HOST` 环境变量覆盖。
- 隧道若不通，在 Mac 上重建自愈隧道（先让 Mac 连回正常 WiFi，别停在 `ADV_PORTAL_TEST`）：
  ```bash
  caffeinate -i bash -c 'while true; do ssh -R 2222:localhost:22 -N tunnel@120.53.91.20; sleep 3; done' </dev/null >/tmp/tunnel.log 2>&1 & disown
  ```

## 1. probe_mac_tunnel.sh —— 探测隧道

```bash
./probe_mac_tunnel.sh                 # 打印 TUNNEL_OK host=... user=... 或 TUNNEL_FAIL + 排查提示
./probe_mac_tunnel.sh -q              # 静默成功，只看 exit code
./probe_mac_tunnel.sh -t 15           # 连接超时改为 15 秒（默认 8 秒）
```

exit code：`0` 隧道通；`1` 隧道不通（stderr 给出错误原文和重建命令）；`2` 参数/配置错误。
典型故障 `Connection timed out during banner exchange` 表示半死隧道：跳板 2222 有监听，但到 Mac 的连接僵死，需按上面的命令在 Mac 侧重连（或杀掉跳板上僵死的 tunnel sshd 会话触发自愈）。

## 2. list_mac_serial.sh —— 列出 Mac 侧 USB 串口

先自动探测隧道；不通则不枚举直接退出。stdout 每行一个 `/dev/cu.usbmodem*`（可直接被脚本消费），提示信息走 stderr。

```bash
./list_mac_serial.sh                  # 输出示例: /dev/cu.usbmodem14201
./list_mac_serial.sh --detail         # 追加在 stderr 打印 ls -l 和 USB VID/PID
PORT=$(./list_mac_serial.sh | head -1)
```

exit code：`0` 找到端口；`1` 隧道不通或 ssh 失败；`2` Mac 上没有 `/dev/cu.usbmodem*`（USB 未插/未识别）或参数错误。
注意：C152 的 USB-Serial-JTAG 应为 VID `303a` / PID `1001`；历史上曾把 LG 显示器控制口误当串口，**不要只按名字前缀猜设备**，用 `--detail` 核对身份；多个端口时用 `flash_c152.sh --port` 明确指定。

## 3. flash_c152.sh —— 刷机（带确认，可执行）

流程：探测隧道 → 确定串口 → 校验本地镜像 → `scp` 到 Mac `/tmp/c152_flash`（保持 build 相对路径）→ 在 Mac 上执行 `python3 -m esptool ... write_flash`。

```bash
./flash_c152.sh --dry-run                             # 只打印 esptool 命令，不连 Mac、不刷机
./list_mac_serial.sh --detail                          # 先确认真实端口
./flash_c152.sh --port /dev/cu.usbmodem14201           # 交互输入 YES 后刷机（默认 921600）
./flash_c152.sh --port /dev/cu.usbmodem14201 --baud 460800 --yes   # 自动化/非交互
```

选项：`--port`、`--baud`、`--build-dir`、`--remote-dir`、`--yes`、`--dry-run`、`--skip-probe`、`--help`；环境变量 `C152_PORT` / `C152_BAUD` / `C152_BUILD_DIR` / `C152_REMOTE_DIR` 可代替常用参数。
不传 `--port` 时，仅当枚举到**唯一**一个 `/dev/cu.usbmodem*` 才自动使用；多个端口一律要求显式指定。
前提：Mac 上 `python3 -m esptool` 可用（`python3 -m pip install --user esptool`），否则脚本在复制前报错退出。

## 刷机命令（照 idf.py build 输出，可直接复制）

构建产物目录（Linux 侧）：

```
/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF/build/
```

`idf.py build` 生成的 `build/flash_args` 原文：

```
--flash_mode dio --flash_freq 80m --flash_size 16MB
0x0 bootloader/bootloader.bin
0x20000 GeekTool.bin
0x8000 partition_table/partition-table.bin
0xf000 ota_data_initial.bin
0xe20000 storage.bin
```

| 偏移 | 镜像 | 说明 |
| --- | --- | --- |
| `0x0` | `bootloader/bootloader.bin` | bootloader |
| `0x8000` | `partition_table/partition-table.bin` | 分区表 |
| `0xf000` | `ota_data_initial.bin` | OTA 启动选择数据 |
| `0x20000` | `GeekTool.bin` | 应用（app） |
| `0xe20000` | `storage.bin` | 存储分区 |

镜像先在 Mac 的 `$REMOTE_DIR`（默认 `/tmp/c152_flash`）内按上表相对路径放好，然后在 Mac 上执行完整刷机命令（与 `flash_c152.sh` 生成的一致）：

```bash
cd /tmp/c152_flash
python3 -m esptool --chip esp32s3 --port /dev/cu.usbmodem14201 --baud 921600 \
  --before default_reset --after hard_reset write_flash \
  --flash_mode dio --flash_freq 80m --flash_size 16MB \
  0x0 bootloader/bootloader.bin \
  0x20000 GeekTool.bin \
  0x8000 partition_table/partition-table.bin \
  0xf000 ota_data_initial.bin \
  0xe20000 storage.bin
```

只刷单项时照 `build/*-flash_args` 取同一组 flash 参数（app：`0x20000 GeekTool.bin`；bootloader：`0x0 bootloader/bootloader.bin`；分区表：`0x8000 partition_table/partition-table.bin`；otadata：`0xf000 ota_data_initial.bin`；storage：`0xe20000 storage.bin`），例如只更新 app：

```bash
python3 -m esptool --chip esp32s3 --port /dev/cu.usbmodem14201 --baud 921600 \
  --before default_reset --after hard_reset write_flash \
  --flash_mode dio --flash_freq 80m --flash_size 16MB 0x20000 GeekTool.bin
```

要点：
- `--flash_mode dio --flash_freq 80m --flash_size 16MB` 以及各偏移均来自 `flasher_args.json` / `flash_args`，不是猜的；C152 是 16MB Flash，不要照抄别的项目 8MB/16MB 混合参数。
- 波特率 `921600` 为默认值；USB-Serial-JTAG 不稳时可降到 `460800`（脚本 `--baud`）。
- C152 上 `--after hard_reset`（USJ 复位）无法让芯片从下载模式退出；若刷完串口仍打印 `boot:0x3 (DOWNLOAD)`，需物理断电/重新上电才会跑 app。
- 刷机前确认端口确属 C152（`--detail` 看 VID/PID），镜像以 build 目录当前产物为准；不要用旧批次 bin 混刷。