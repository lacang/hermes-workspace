#!/usr/bin/env python3
"""
StopWatch C152 刷机 + 自动化测试一条龙
用法:
  python3 c152_autotest.py flash   --port /dev/cu.usbmodemXXXX --pkg <包目录>
  python3 c152_autotest.py test    --port /dev/cu.usbmodemXXXX --seconds 20
  python3 c152_autotest.py all     --port /dev/cu.usbmodemXXXX --pkg <包目录>
  python3 c152_autotest.py rollback --port /dev/cu.usbmodemXXXX --bin <回滚固件>

设计原则: 固件端只需按约定格式 Serial.printf, 主机端解析标签判 pass/fail。
将来接传感器: 固件自检里多打一行 SENSOR <名>=<值>, 本脚本自动收录, 不用改脚本。
"""
import argparse, hashlib, json, os, subprocess, sys, time, glob

# C152 = ESP32-S3, 16MB flash 标准地址
FLASH_MAP = [("bootloader.bin", "0x0"), ("partitions.bin", "0x8000"), ("firmware.bin", "0x10000")]
# 判活标签: 按设备真实吐出的字符串匹配(来自 codex-micro-stopwatch 实测日志)
# 每个子系统配一组关键词,命中任意一个即算该子系统上报过
EXPECT_TAGS = {
    "BOOT":     ["Iris starting", "entry 0x", "[BOOT]"],
    "SELFTEST": ["Iris RTC", "Iris time", "setup", "init"],
    "DISPLAY":  ["display", "Display", "screen", "Screen", "AMOLED", "LCD"],
    "TOUCH":    ["touch", "Touch", "TOUCH", "swipe", "Swipe"],
    "POWER":    ["M5PM1", "[StatusLight]", "PM1", "battery", "Battery"],
    "AGENT":    ["[BLE]", "Advertising", "HID service", "Ragnar"],
    "SENSOR":   ["IMU", "accel", "gyro", "sensor", "Sensor", "Orientation"],
}
FAIL_MARK = "SELFFAIL"


def esptool(port, args, timeout=180):
    cmd = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", port] + args
    print("$", " ".join(cmd))
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def do_flash(port, pkg):
    print(f"=== 刷机包: {pkg} ===")
    for fn, _ in FLASH_MAP:
        p = os.path.join(pkg, fn)
        if not os.path.exists(p):
            print(f"缺文件: {p}"); return False
        print(f"  {fn} md5={md5(p)}")
    args = ["write_flash"]
    for fn, addr in FLASH_MAP:
        args += [addr, os.path.join(pkg, fn)]
    args += ["--verify"]
    r = esptool(port, args, timeout=240)
    print(r.stdout[-2000:]); print(r.stderr[-1000:])
    return r.returncode == 0 and "verify OK" in (r.stdout + r.stderr)


def do_rollback(port, binpath):
    r = esptool(port, ["write_flash", "0x10000", binpath, "--verify"], timeout=240)
    print(r.stdout[-1500:]); print(r.stderr[-800:])
    return r.returncode == 0


def open_serial(port, baud=115200):
    import serial
    s = serial.Serial(port, baud, timeout=1)
    # 不碰 DTR/RTS, 避免像 Bruce 那样被拽进下载模式
    s.dtr = False
    s.rts = False
    return s


def do_test(port, seconds=20, out=None):
    if out is None:
        import os as _os
        out = _os.path.join(_os.path.expanduser("~"), "c152_autotest", "c152_autotest_result.json")
    print(f"=== 抓日志 {seconds}s (期望 {port}) ===")
    s = open_serial(port)
    s.reset_input_buffer()
    lines, t0 = [], time.time()
    try:
        while time.time() - t0 < seconds:
            raw = s.readline()
            if raw:
                line = raw.decode("utf-8", "replace").rstrip("\r\n")
                if line:
                    lines.append(line)
                    print("  |", line)
    finally:
        s.close()

    SUBSYS_NAME = {"BOOT":"启动","SELFTEST":"上电自检","DISPLAY":"屏幕","TOUCH":"触摸",
                   "POWER":"电源/电池","AGENT":"对讲/助手","SENSOR":"传感器"}
    seen = {}
    for ln in lines:
        for tag, kws in EXPECT_TAGS.items():
            if any(kw in ln for kw in kws):
                seen.setdefault(tag, []).append(ln)
    fails = [ln for ln in lines if FAIL_MARK in ln]
    result = {
        "port": port,
        "duration_s": seconds,
        "log_lines": len(lines),
        "subsystems": {t: {"name": SUBSYS_NAME[t], "hits": len(seen.get(t, []))} for t in EXPECT_TAGS},
        "fail_lines": fails,
        # 核心判活: BOOT 或 AGENT 命中即认为 app 起来; 无 FAIL 标记
        "pass": len(fails) == 0 and (bool(seen.get("BOOT")) or bool(seen.get("AGENT"))),
        "raw_tail": lines[-40:],
    }
    with open(out, "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n=== 判定: {'PASS' if result['pass'] else 'FAIL'} ===")
    for t, v in result["subsystems"].items():
        print(f"  {v['name']:<10} {'OK' if v['hits'] else '--'} ({v['hits']})")
    if fails:
        print("  失败行:"); [print("   ", x) for x in fails]
    print(f"结果已写: {out}")
    return result["pass"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["flash", "test", "all", "rollback"])
    ap.add_argument("--port", required=True)
    ap.add_argument("--pkg")
    ap.add_argument("--bin")
    ap.add_argument("--seconds", type=int, default=20)
    a = ap.parse_args()
    ok = True
    if a.action in ("flash", "all"):
        ok = do_flash(a.port, a.pkg)
    if ok and a.action in ("test", "all"):
        time.sleep(3)  # 等 app 启动
        ok = do_test(a.port, a.seconds)
    if a.action == "rollback":
        ok = do_rollback(a.port, a.bin)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
