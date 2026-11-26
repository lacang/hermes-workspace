#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""soRound 刷机 v4: 带重试的握手 + 整包写入 + 原生verify, 应对复位循环"""
import subprocess, sys, os, time
PORT = "/dev/cu.usbmodem14201"
D = os.path.expanduser("~/soround_flash")

def esp(args, t=180):
    cmd = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", PORT,
           "--before", "default_reset", "--after", "hard_reset"] + args
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=t)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    return r.returncode, out

def esp_erase_retry(n=4):
    for i in range(n):
        print(f"  擦除尝试 {i+1}/{n}...", flush=True)
        try:
            rc, out = esp(["erase_flash"], t=90)
            if rc == 0:
                print("  擦除 OK", flush=True)
                return True
            print("   ", out[-200:], flush=True)
        except subprocess.TimeoutExpired:
            print("   超时,重试", flush=True)
        time.sleep(2)
    return False

if not esp_erase_retry():
    print("擦除最终失败,退出", flush=True)
    sys.exit(1)

files = [
    ("0x0",       "bootloader.bin"),
    ("0x8000",    "partition-table.bin"),
    ("0xf000",    "ota_data_initial.bin"),
    ("0x20000",   "GeekTool.bin"),
    ("0xe20000",  "storage.bin"),
]
allok = True
for addr, fn in files:
    print(f"=== 写 {fn} @ {addr} ===", flush=True)
    ok = False
    for i in range(2):
        try:
            rc, out = esp(["write_flash", addr, os.path.join(D, fn), "--verify"], t=240)
            if rc == 0 and "verify OK" in out:
                ok = True
                break
            print("   ", out[-300:], flush=True)
        except subprocess.TimeoutExpired:
            print("   写超时,重试", flush=True)
        time.sleep(1)
    print(f"  {'OK' if ok else 'FAIL'}", flush=True)
    if not ok:
        allok = False
        break

for addr in [0x6d91b0, 0x6e0000]:
    tmp = os.path.join(D, "_rb.bin")
    try:
        rc, out = esp(["read_flash", hex(addr), "0x20", tmp], t=90)
        if rc == 0:
            b = open(tmp, "rb").read()
            tag = "全ff(空!)" if set(b) == {0xff} else "有数据"
            print(f"  0x{addr:x}: {b.hex()[:40]} ←{tag}", flush=True)
    except subprocess.TimeoutExpired:
        print(f"  0x{addr:x}: 读超时", flush=True)

print("=== FLASH_V4_DONE allok=", allok, "===", flush=True)
