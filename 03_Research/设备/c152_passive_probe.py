import serial, time, sys
port=sys.argv[1]; sec=float(sys.argv[2]) if len(sys.argv)>2 else 8
s=serial.Serial(port,115200,timeout=0.5)
s.dtr=False; s.rts=False   # 不拽进下载模式
s.reset_input_buffer()
t0=time.time(); data=b""
while time.time()-t0<sec:
    b=s.read(4096)
    if b:
        data+=b
        print(b.decode("utf-8","replace"),end="",flush=True)
s.close()
print("\n=== bytes=%d in %.1fs ==="%(len(data),sec))
