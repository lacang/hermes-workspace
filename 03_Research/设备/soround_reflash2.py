#!/usr/bin/env python3
"""高可靠重刷 GeekTool.bin: 低波特率 + 写后逐段读回对比"""
import subprocess, sys, os, time
PORT="/dev/cu.usbmodem14201"; D=os.path.expanduser("~/soround_flash")
def esp(args, t=200):
    cmd=[sys.executable,"-m","esptool","--chip","esp32s3","--port",PORT,"-b","115200"]+args
    return subprocess.run(cmd,capture_output=True,text=True,timeout=t)

print("=== 擦除 ===",flush=True)
r=esp(["erase_flash"]); print(r.returncode, r.stderr[-300:],flush=True)

data=open(os.path.join(D,"GeekTool.bin"),'rb').read()
print(f"镜像总长 {len(data)}",flush=True)

# 分块 512KB 写, 每块写后读回比对
CH=0x80000; BASE=0x20000
ok=True
for off in range(0,len(data),CH):
    chunk=data[off:off+CH]
    tmp=os.path.join(D,"_chunk.bin"); open(tmp,'wb').write(chunk)
    addr=BASE+off
    r=esp(["write_flash",hex(addr),tmp],t=120)
    if r.returncode!=0:
        print(f"  写 @{hex(addr)} FAIL",r.stderr[-300:],flush=True); ok=False; break
    # 读回比对
    rb=os.path.join(D,"_rb.bin")
    r=esp(["read_flash",hex(addr),hex(len(chunk)),rb],t=120)
    if r.returncode!=0:
        print(f"  读 @{hex(addr)} FAIL",flush=True); ok=False; break
    back=open(rb,'rb').read()
    match = back==chunk
    print(f"  @{hex(addr)} {len(chunk):>7}B {'OK' if match else 'MISMATCH'}",flush=True)
    if not match:
        # 找第一个不同字节
        for i,(a,b) in enumerate(zip(chunk,back)):
            if a!=b: print(f"    首个不同 @+{i}: 期望0x{a:02x} 实得0x{b:02x}",flush=True); break
        ok=False; break
print("分块写校验:", "OK" if ok else "FAIL",flush=True)

# 其余文件
for addr,fn in [("0x0","bootloader.bin"),("0x8000","partition-table.bin"),("0xf000","ota_data_initial.bin"),("0xe20000","storage.bin")]:
    p=os.path.join(D,fn)
    r=esp(["write_flash",addr,p,"--verify"],t=120)
    v = "verify OK" in (r.stdout+r.stderr)
    print(f"  {fn:<22} {'OK' if v else 'FAIL'}",flush=True)
    if not v: ok=False

print("=== 重启抓日志 ===",flush=True)
import serial
s=serial.Serial(PORT,115200,timeout=1); s.dtr=False; s.rts=False; s.reset_input_buffer()
lines,t0=[],time.time()
try:
    while time.time()-t0<25:
        raw=s.readline()
        if raw:
            ln=raw.decode('utf-8','replace').rstrip('\r\n')
            if ln: lines.append(ln); print("  |",ln,flush=True)
finally: s.close()
imgerr=[l for l in lines if 'invalid segment' in l.lower() or 'not bootable' in l.lower()]
panel=any('CO5300' in l or 'panel ready' in l for l in lines)
print("\n=== 判定:", "PASS" if ok and not imgerr and panel else "FAIL","===",flush=True)
print("镜像错误:",imgerr[:2],"| 屏幕:",panel,flush=True)
print("=== REFLASH2_DONE ===",flush=True)
