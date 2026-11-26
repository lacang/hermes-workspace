#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""soRound 刷机 v5: GeekTool.bin 切256KB块, 每块独立esptool会话+verify, 对抗USB长写掉线"""
import subprocess, sys, os, time
PORT = "/dev/cu.usbmodem14201"
D = os.path.expanduser("~/soround_flash")

def esp(args, t=120):
    cmd = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", PORT,
           "--before", "default_reset", "--after", "hard_reset"] + args
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=t)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

def erase_retry(n=4):
    for i in range(n):
        try:
            rc, out = esp(["erase_flash"], t=90)
            if rc == 0:
                print("擦除 OK", flush=True); return True
        except subprocess.TimeoutExpired:
            pass
        print(f"擦除重试 {i+1}", flush=True); time.sleep(2)
    return False

if not erase_retry():
    sys.exit("擦除失败")

# 先写4个小文件
for addr, fn in [("0x0","bootloader.bin"),("0x8000","partition-table.bin"),
                 ("0xf000","ota_data_initial.bin")]:
    rc, out = esp(["write_flash", addr, os.path.join(D, fn), "--verify"], t=120)
    print(f"{fn}: {'OK' if rc==0 and 'verify OK' in out else 'FAIL'}", flush=True)

# GeekTool.bin 切块, 每块独立会话
data = open(os.path.join(D, "GeekTool.bin"), "rb").read()
CH = 0x40000  # 256KB
BASE = 0x20000
allok = True
chunks = [(off, data[off:off+CH]) for off in range(0, len(data), CH)]
print(f"GeekTool 切 {len(chunks)} 块, 每块 {CH//1024}KB", flush=True)
tmp = os.path.join(D, "_chunk.bin")
for idx, (off, chunk) in enumerate(chunks):
    open(tmp, "wb").write(chunk)
    addr = BASE + off
    ok = False
    for attempt in range(3):
        try:
            rc, out = esp(["write_flash", hex(addr), tmp, "--verify"], t=120)
            if rc == 0 and "verify OK" in out:
                ok = True
                break
        except subprocess.TimeoutExpired:
            pass
        time.sleep(1)
    print(f"  [{idx+1:02d}/{len(chunks)}] 0x{addr:x} {len(chunk)//1024}KB {'OK' if ok else 'FAIL'}", flush=True)
    if not ok:
        print("    ", out[-300:], flush=True)
        allok = False
        break

# storage.bin
if allok:
    rc, out = esp(["write_flash", "0xe20000", os.path.join(D, "storage.bin"), "--verify"], t=180)
    print(f"storage.bin: {'OK' if rc==0 and 'verify OK' in out else 'FAIL'}", flush=True)
    if not (rc == 0 and "verify OK" in out):
        allok = False

# 读回段2起始位置
for addr in [0x6d91b0]:
    tmpb = os.path.join(D, "_rb.bin")
    try:
        rc, out = esp(["read_flash", hex(addr), "0x20", tmpb], t=90)
        if rc == 0:
            b = open(tmpb, "rb").read()
            print(f"读回 0x{addr:x}: {'全ff(空!)' if set(b)=={0xff} else '有数据 '+b.hex()[:32]}", flush=True)
    except subprocess.TimeoutExpired:
        print(f"读回 0x{addr:x}: 超时", flush=True)

print("=== FLASH_V5_DONE allok=", allok, "===", flush=True)
