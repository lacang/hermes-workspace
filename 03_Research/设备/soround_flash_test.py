#!/usr/bin/env python3
"""soRound 表盘固件刷进 C152 + 自动化自检(在 Mac 上运行)"""
import subprocess, sys, time, json, os, glob

PORT = "/dev/cu.usbmodem14201"   # 已确认 VID 0x303a/PID 0x1001/SN CC:68:C7:8B:EC:74
D = os.path.expanduser("~/soround_flash")
# idf.py 给出的 5 文件烧录布局(16MB)
FLASH = [
    ("0x0",       "bootloader.bin"),
    ("0x8000",    "partition-table.bin"),
    ("0xf000",    "ota_data_initial.bin"),
    ("0x20000",   "GeekTool.bin"),
    ("0xe20000",  "storage.bin"),
]
# soRound 真实吐出的判活标签
EXPECT = {
    "启动":       ["entry 0x", "GeekTwin", "STARTING", "app_main"],
    "屏幕CO5300": ["CO5300 panel ready", "panel ready", "CO5300"],
    "触摸CST9217": ["CST9217 touch ready", "touch ready", "CST9217"],
    "传感器QMI8658": ["QMI8658 ready", "QMI8658"],
    "表盘引擎":   ["Watch face", "Watchfaces", "watchface", "LVGL", "lvgl"],
    "存储NVS":    ["nvs", "NVS", "storage", "SPIFFS"],
}
FAIL_MARK = "Startup check failed"


def esp(args, timeout=300):
    cmd = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", PORT,
           "-b", "460800", "--before", "default_reset", "--after", "hard_reset"] + args
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


print("=== [1] 刷机 ===", flush=True)
args = ["write_flash", "--flash_mode", "dio", "--flash_size", "16MB", "--flash_freq", "80m"]
for addr, fn in FLASH:
    p = os.path.join(D, fn)
    if not os.path.exists(p):
        print("缺文件:", p, flush=True); sys.exit(2)
    args += [addr, p]
r = esp(args)
print(r.stdout[-2500:], flush=True)
print(r.stderr[-800:], flush=True)
flash_ok = r.returncode == 0
print("刷机:", "OK" if flash_ok else "FAIL", flush=True)

print("=== [2] 重启后抓日志 30s ===", flush=True)
import serial
s = serial.Serial(PORT, 115200, timeout=1)
s.dtr = False
s.rts = False
s.reset_input_buffer()
lines, t0 = [], time.time()
try:
    while time.time() - t0 < 30:
        raw = s.readline()
        if raw:
            ln = raw.decode("utf-8", "replace").rstrip("\r\n")
            if ln:
                lines.append(ln)
                print("  |", ln, flush=True)
finally:
    s.close()

seen = {}
for ln in lines:
    for name, kws in EXPECT.items():
        if any(k.lower() in ln.lower() for k in kws):
            seen.setdefault(name, []).append(ln)
fails = [ln for ln in lines if FAIL_MARK.lower() in ln.lower()]
result = {
    "port": PORT, "flash_ok": flash_ok, "duration_s": 30, "log_lines": len(lines),
    "subsystems": {n: {"hits": len(seen.get(n, [])), "sample": seen.get(n, [])[:2]} for n in EXPECT},
    "fail_lines": fails,
    "pass": flash_ok and len(fails) == 0 and bool(seen.get("启动")) and bool(seen.get("屏幕CO5300")),
    "raw_tail": lines[-50:],
}
out = os.path.expanduser("~/soround_flash/selftest_result.json")
with open(out, "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("\n=== 判定:", "PASS" if result["pass"] else "FAIL", "===", flush=True)
for n, v in result["subsystems"].items():
    print(f"  {n:<16} {'OK' if v['hits'] else '--'} ({v['hits']})", flush=True)
if fails:
    print("失败行:", flush=True)
    for x in fails:
        print("   ", x, flush=True)
print("结果:", out, flush=True)
print("=== FLASH_TEST_DONE rc=", 0 if result["pass"] else 3, "===", flush=True)
