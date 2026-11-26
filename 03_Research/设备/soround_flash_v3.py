#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""soRound 刷机 v3: 整包 write_flash + esptool 原生 --verify, 二进制安全的子进程调用"""
import subprocess, sys, os
PORT = "/dev/cu.usbmodem14201"
D = os.path.expanduser("~/soround_flash")

def esp(args, t=300):
    cmd = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", PORT] + args
    # 关键: 不用 text=True, 用 bytes 后自行 decode(replace), 避免二进制输出触发 UnicodeDecodeError
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=t)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    return r.returncode, out

print("=== 擦除 ===", flush=True)
rc, out = esp(["erase_flash"], t=180)
print("擦除:", "OK" if rc == 0 else out[-300:], flush=True)
if rc != 0:
    sys.exit(1)

# 整包写入(官方布局), 每个文件都 --verify
files = [
    ("0x0",       "bootloader.bin"),
    ("0x8000",    "partition-table.bin"),
    ("0xf000",    "ota_data_initial.bin"),
    ("0x20000",   "GeekTool.bin"),
    ("0xe20000",  "storage.bin"),
]
allok = True
for addr, fn in files:
    p = os.path.join(D, fn)
    print(f"=== 写 {fn} @ {addr} ===", flush=True)
    rc, out = esp(["write_flash", addr, p, "--verify"], t=300)
    v = (rc == 0) and ("verify OK" in out)
    print(f"  {'OK' if v else 'FAIL'}", flush=True)
    if not v:
        print("  ", out[-600:], flush=True)
        allok = False
        break

# 读回段2起始位置确认不再全ff
print("=== 读回关键位置 ===", flush=True)
for addr in [0x6d91b0, 0x6e0000]:
    tmp = os.path.join(D, "_rb.bin")
    rc, out = esp(["read_flash", hex(addr), "0x20", tmp], t=90)
    if rc == 0:
        b = open(tmp, "rb").read()
        tag = "全ff(空!)" if set(b) == {0xff} else "有数据"
        print(f"  0x{addr:x}: {b.hex()[:40]} ←{tag}", flush=True)
    else:
        print(f"  0x{addr:x}: 读失败 {out[-200:]}", flush=True)

print("=== FLASH_V3_DONE allok=", allok, "===", flush=True)
