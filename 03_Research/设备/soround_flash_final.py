#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""soRound 可靠刷机: 分块写+esptool自带verify, 写完读回段2起始位置确认"""
import subprocess, sys, os, time
PORT = "/dev/cu.usbmodem14201"
D = os.path.expanduser("~/soround_flash")
BAUD = "115200"

def esp(args, t=180):
    cmd = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", PORT, "-b", BAUD] + args
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=t)
    return r

print("=== 1. 擦除 ===", flush=True)
r = esp(["erase_flash"], t=60)
print("擦除:", "OK" if r.returncode == 0 else r.stderr[-300:], flush=True)
if r.returncode != 0:
    sys.exit(1)

data = open(os.path.join(D, "GeekTool.bin"), "rb").read()
print(f"镜像 {len(data)} 字节", flush=True)

# 分块写, 每块带 verify
CH = 0x80000  # 512KB
BASE = 0x20000
allok = True
for off in range(0, len(data), CH):
    chunk = data[off:off+CH]
    tmp = os.path.join(D, "_w_chunk.bin")
    open(tmp, "wb").write(chunk)
    addr = BASE + off
    r = esp(["write_flash", hex(addr), tmp, "--verify"], t=180)
    v = "verify OK" in (r.stdout + r.stderr)
    print(f"  写 0x{addr:x} {len(chunk):>7}B {'OK' if v else 'FAIL'}", flush=True)
    if not v:
        print("    ", (r.stdout + r.stderr)[-400:], flush=True)
        allok = False
        break
print("分块写入+verify:", "OK" if allok else "FAIL", flush=True)

# 其余 4 个文件
print("=== 2. 其余文件 ===", flush=True)
for addr, fn in [("0x0","bootloader.bin"),("0x8000","partition-table.bin"),
                 ("0xf000","ota_data_initial.bin"),("0xe20000","storage.bin")]:
    p = os.path.join(D, fn)
    r = esp(["write_flash", addr, p, "--verify"], t=180)
    v = "verify OK" in (r.stdout + r.stderr)
    print(f"  {fn:<22} {'OK' if v else 'FAIL'}", flush=True)
    if not v:
        print("    ", (r.stdout+r.stderr)[-400:], flush=True)
        allok = False

# 读回段2起始位置(文件偏移0x4d91b0 -> flash 0x6d91b0)确认不再全ff
print("=== 3. 读回关键位置 ===", flush=True)
for addr in [0x6d91b0, 0x6e0000]:
    tmp = os.path.join(D, "_rb_key.bin")
    r = esp(["read_flash", hex(addr), "0x20", tmp], t=60)
    if r.returncode == 0:
        b = open(tmp, "rb").read()
        print(f"  flash 0x{addr:x}: {b.hex()[:48]} {'←全ff(空!)' if set(b)=={0xff} else '←有数据'}", flush=True)
    else:
        print(f"  flash 0x{addr:x}: 读失败", flush=True)

print("=== FLASH_DONE allok=", allok, "===", flush=True)
