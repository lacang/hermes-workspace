#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读诊断: 读回 flash 全镜像与 GeekTool.bin 逐字节对比, 精确定位未写入范围"""
import subprocess, sys, os, time
PORT = "/dev/cu.usbmodem14201"
D = os.path.expanduser("~/soround_flash")

def esp(args, t=150):
    cmd = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", PORT, "-b", "115200"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=t)

print("=== 只读诊断开始 ===", flush=True)
data = open(os.path.join(D, "GeekTool.bin"), "rb").read()
print(f"镜像长度 {len(data)} (0x{len(data):x})", flush=True)
BASE = 0x20000
CH = 0x100000  # 1MB 每块读回
bad = []
for off in range(0, len(data), CH):
    chunk = data[off:off+CH]
    tmp = os.path.join(D, "_v_chunk.bin")
    r = esp(["read_flash", hex(BASE+off), hex(len(chunk)), tmp])
    if r.returncode != 0:
        print(f"  读失败 @{hex(BASE+off)}: {r.stderr[-200:]}", flush=True)
        bad.append((off, "READFAIL"))
        continue
    back = open(tmp, "rb").read()
    if back == chunk:
        print(f"  OK   文件+0x{off:x} ({len(chunk)}B)", flush=True)
    else:
        first = next((i for i, (a, b) in enumerate(zip(chunk, back)) if a != b), min(len(chunk), len(back)))
        print(f"  不匹配 文件+0x{off:x} 首个差异 +0x{first:x} 期望0x{chunk[first]:02x} 实得0x{back[first]:02x}", flush=True)
        bad.append((off, first))
# 关键段头位置
print("=== 关键位置字节 ===", flush=True)
for addr in [0x20000, 0x20010, 0x6d91b0, 0x4f91b0]:
    tmp = os.path.join(D, "_v_key.bin")
    r = esp(["read_flash", hex(addr), "0x20", tmp])
    if r.returncode == 0:
        print(f"  flash 0x{addr:x}: {open(tmp,'rb').read().hex()[:48]}", flush=True)
# 文件对应位置
for off in [0x4d91b0]:
    print(f"  文件 +0x{off:x}: {data[off:off+16].hex()}", flush=True)
print("BAD_RANGES:", bad, flush=True)
print("VERIFY_DONE", flush=True)
