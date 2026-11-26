#!/usr/bin/env python3
"""重刷 soRound 到 C152: 低波特率 + 逐文件 verify + 抓启动日志"""
import subprocess, sys, time, json, os

PORT = "/dev/cu.usbmodem14201"
D = os.path.expanduser("~/soround_flash")
FLASH = [("0x0","bootloader.bin"),("0x8000","partition-table.bin"),
         ("0xf000","ota_data_initial.bin"),("0x20000","GeekTool.bin"),("0xe20000","storage.bin")]

def run(args, timeout=300):
    cmd = [sys.executable,"-m","esptool","--chip","esp32s3","--port",PORT,
           "-b","230400","--before","default_reset","--after","hard_reset"] + args
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

print("=== [0] 擦除 ===", flush=True)
r = run(["erase_flash"])
print(r.stdout[-1200:], r.stderr[-500:], flush=True)

print("=== [1] 逐文件写入+校验 ===", flush=True)
allok = True
for addr, fn in FLASH:
    p = os.path.join(D, fn)
    r = run(["write_flash", addr, p, "--verify"])
    ok = r.returncode == 0 and "verify OK" in (r.stdout+r.stderr)
    allok &= ok
    tail = (r.stdout+r.stderr)
    print(f"  {fn:<22} {'OK' if ok else 'FAIL'}", flush=True)
    if not ok:
        print("   ", tail[-1200:], flush=True)
print("写校验总:", "OK" if allok else "FAIL", flush=True)

print("=== [2] 重启抓日志 25s ===", flush=True)
import serial
s = serial.Serial(PORT, 115200, timeout=1); s.dtr=False; s.rts=False; s.reset_input_buffer()
lines, t0 = [], time.time()
try:
    while time.time()-t0 < 25:
        raw = s.readline()
        if raw:
            ln = raw.decode("utf-8","replace").rstrip("\r\n")
            if ln: lines.append(ln); print("  |", ln, flush=True)
finally:
    s.close()

EXPECT = {"启动":["entry 0x","GeekTwin","STARTING"],"屏幕":["CO5300 panel ready","panel ready"],
          "触摸":["CST9217 touch ready","touch ready"],"传感器":["QMI8658"],"表盘":["Watch face","watchface","LVGL"]}
seen = {}
for ln in lines:
    for n,kws in EXPECT.items():
        if any(k.lower() in ln.lower() for k in kws): seen.setdefault(n,[]).append(ln)
img_err = [ln for ln in lines if "invalid segment" in ln.lower() or "not bootable" in ln.lower() or "invalid magic" in ln.lower()]
result = {"write_verify":allok,"image_error":img_err,"subsystems":{n:len(seen.get(n,[])) for n in EXPECT},
          "pass": allok and not img_err and bool(seen.get("屏幕")),"raw_tail":lines[-50:]}
out=os.path.expanduser("~/soround_flash/selftest2.json")
json.dump(result,open(out,"w"),ensure_ascii=False,indent=2)
print("\n=== 判定:", "PASS" if result["pass"] else "FAIL", "===", flush=True)
print("写校验:", allok, "| 镜像错误:", img_err[:3], flush=True)
for n,c in result["subsystems"].items(): print(f"  {n:<8} {'OK' if c else '--'} ({c})", flush=True)
print("=== REFLASH_DONE rc=", 0 if result["pass"] else 3, "===", flush=True)
