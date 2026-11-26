#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""soRound 刷机 v6: 动态分块, 保证每块首字节 != 0x3a(避开esptool误判HEX), 独立会话+verify"""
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

for addr, fn in [("0x0","bootloader.bin"),("0x8000","partition-table.bin"),
                 ("0xf000","ota_data_initial.bin")]:
    rc, out = esp(["write_flash", addr, os.path.join(D, fn), "--verify"], t=120)
    print(f"{fn}: {'OK' if rc==0 and 'verify OK' in out else 'FAIL'}", flush=True)

data = open(os.path.join(D, "GeekTool.bin"), "rb").read()
BASE = 0x20000
CH = 0x40000  # 256KB
# 找首字节为 0x3a 的绝对偏移
bad_offsets = [off for off in range(0, len(data), CH) if data[off] == 0x3a]
print(f"镜像内以0x3a开头的块边界: {[hex(x) for x in bad_offsets]}", flush=True)
# 若存在, 用 CH-1 重新分块使这些位置不再落在块首
if bad_offsets:
    CH = 0x3F000
    bad2 = [off for off in range(0, len(data), CH) if data[off] == 0x3a]
    # 若仍有, 再微调
    while bad2:
        CH -= 1
        bad2 = [off for off in range(0, len(data), CH) if data[off] == 0x3a]
    print(f"调整块大小为 {CH} (0x{CH:x}) 以避开", flush=True)

chunks = [(off, data[off:off+CH]) for off in range(0, len(data), CH)]
assert all(c[0] != 0x3a for _, c in chunks), "仍有块首字节0x3a!"
print(f"GeekTool 切 {len(chunks)} 块, 每块 {CH}B", flush=True)

allok = True
tmp = os.path.join(D, "_chunk.bin")
for idx, (off, chunk) in enumerate(chunks):
    open(tmp, "wb").write(chunk)
    addr = BASE + off
    ok = False
    for attempt in range(3):
        try:
            rc, out = esp(["write_flash", hex(addr), tmp, "--verify"], t=120)
            if rc == 0 and "verify OK" in out:
                ok = True; break
        except subprocess.TimeoutExpired:
            pass
        time.sleep(1)
    print(f"  [{idx+1:02d}/{len(chunks)}] 0x{addr:x} {'OK' if ok else 'FAIL'}", flush=True)
    if not ok:
        print("    ", out[-300:], flush=True)
        allok = False; break

if allok:
    rc, out = esp(["write_flash", "0xe20000", os.path.join(D, "storage.bin"), "--verify"], t=180)
    print(f"storage.bin: {'OK' if rc==0 and 'verify OK' in out else 'FAIL'}", flush=True)
    if not (rc == 0 and "verify OK" in out):
        allok = False

for addr in [0x6d91b0]:
    try:
        rc, out = esp(["read_flash", hex(addr), "0x20", os.path.join(D, "_rb.bin")], t=90)
        if rc == 0:
            b = open(os.path.join(D, "_rb.bin"), "rb").read()
            print(f"读回 0x{addr:x}: {'全ff(空!)' if set(b)=={0xff} else '有数据 '+b.hex()[:32]}", flush=True)
    except subprocess.TimeoutExpired:
        print(f"读回 0x{addr:x}: 超时", flush=True)

print("=== FLASH_V6_DONE allok=", allok, "===", flush=True)
