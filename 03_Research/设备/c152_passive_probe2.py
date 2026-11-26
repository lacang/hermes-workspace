import serial, time, sys
port=sys.argv[1]; sec=float(sys.argv[2]) if len(sys.argv)>2 else 15
s=serial.Serial(port,115200,timeout=0.3)
s.dtr=False; s.rts=False
s.reset_input_buffer()
t0=time.time(); total=0
while time.time()-t0<sec:
    try:
        b=s.read(4096)
        if b:
            total+=len(b)
            print(b.decode("utf-8","replace"),end="",flush=True)
    except Exception as e:
        # 设备重启瞬间断链，重开继续读
        time.sleep(0.3)
        try: s.close()
        except: pass
        try:
            s=serial.Serial(port,115200,timeout=0.3); s.dtr=False; s.rts=False
        except: pass
s.close()
print("\n=== bytes=%d in %.1fs ==="%(total,sec))
