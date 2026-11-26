#!/usr/bin/env python3
"""诊断 soRound 镜像 vs flash: md5/镜像头/读回对比"""
import subprocess, sys, os, hashlib
D=os.path.expanduser("~/soround_flash"); PORT="/dev/cu.usbmodem14201"
FILES=["bootloader.bin","partition-table.bin","ota_data_initial.bin","GeekTool.bin","storage.bin"]
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(65536),b''): h.update(b)
    return h.hexdigest()
def esp(args,t=120):
    cmd=[sys.executable,"-m","esptool","--chip","esp32s3","--port",PORT,"-b","230400"]+args
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=t)
    return r

print("=== [1] Mac 端 5 个文件 md5 ===",flush=True)
for fn in FILES:
    print(f"  {fn:<22} {md5(os.path.join(D,fn))}",flush=True)

b=open(os.path.join(D,"GeekTool.bin"),'rb').read(128)
print("\n=== [2] GeekTool.bin 镜像头(前 64 字节) ===",flush=True)
print("  hex:",b[:64].hex(),flush=True)
print(f"  magic=0x{b[0]:02x} seg_count={b[1]} flash_mode={b[2]&3} size_enc={(b[2]>>4)&15} freq={b[2]>>6} entry=0x{int.from_bytes(b[4:8],'little'):08x}",flush=True)
# 段结构解析
off=24; segs=[]
for i in range(b[1]):
    if off+8>len(b): break
    addr=int.from_bytes(b[off:off+4],'little'); ln=int.from_bytes(b[off+4:off+8],'little')
    segs.append((addr,ln)); off+=8+ln
print("  段(前几段,含推测):",segs[:5],flush=True)

print("\n=== [3] 单独写 GeekTool.bin + 完整 verify 输出 ===",flush=True)
r=esp(["write_flash","0x20000",os.path.join(D,"GeekTool.bin"),"--verify"],t=200)
print("  RC:",r.returncode,flush=True)
print("  STDOUT尾:\n",r.stdout[-2500:],flush=True)
print("  STDERR尾:\n",r.stderr[-1000:],flush=True)

print("\n=== [4] 读回 flash 关键位置对比 ===",flush=True)
# 镜像头应在 0x20000
for addr,label in [("0x20000","镜像头"),("0x20020","段0数据"),("0x4d91b0","段2头推测")]:
    tmp=os.path.join(D,"_rb.bin")
    r=esp(["read_flash",addr,"16",tmp],t=60)
    if r.returncode==0:
        print(f"  {label:<12} @{addr}: {open(tmp,'rb').read(16).hex()}",flush=True)
    else:
        print(f"  {label:<12} @{addr}: 读失败 {r.returncode}",flush=True)
print("\n=== DIAG_DONE ===",flush=True)
