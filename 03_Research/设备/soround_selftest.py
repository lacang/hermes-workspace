#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓 soRound 启动日志判活: 复位后抓30秒, 按已知标签判定各子系统"""
import serial, time
PORT = "/dev/cu.usbmodem14201"

TAGS = {
    "启动":       ["entry 0x", "GeekTwin", "STARTING", "app_main"],
    "屏幕CO5300": ["CO5300 panel ready", "panel ready", "CO5300"],
    "触摸CST9217": ["CST9217 touch ready", "touch ready", "CST9217"],
    "传感器QMI8658": ["QMI8658 ready", "QMI8658"],
    "LVGL表盘":   ["lv_", "LVGL", "watchface", "dial"],
}
ERR = ["invalid segment", "not bootable", "No bootable", "assert", "Guru Meditation",
       "LoadProhibited", "Backtrace", "abort()"]

print("=== 抓启动日志(复位后30秒) ===", flush=True)
s = serial.Serial(PORT, 115200, timeout=1)
s.dtr = False
s.rts = False
s.reset_input_buffer()
lines = []
t0 = time.time()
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

joined = "\n".join(lines)
seen = {k: any(any(t in ln for t in ts) for ln in lines) for k, ts in TAGS.items()}
errs = [ln for ln in lines if any(e.lower() in ln.lower() for e in ERR)]

print("\n=== 判定明细 ===", flush=True)
for k, v in seen.items():
    print(f"  {k}: {'OK' if v else '未检出'}", flush=True)
print(f"  错误行: {len(errs)}", flush=True)
for e in errs[:5]:
    print("    !", e, flush=True)

# PASS 标准: 启动+屏幕 都要有, 且无致命镜像/崩溃错误
fatal = [e for e in errs if any(x in e.lower() for x in ["invalid segment", "not bootable", "guru meditation", "loadprohibited", "assert"])]
passed = seen["启动"] and seen["屏幕CO5300"] and not fatal
print("\n=== 自检:", "PASS" if passed else "FAIL", "===", flush=True)
print("=== SELFTEST_DONE ===", flush=True)
