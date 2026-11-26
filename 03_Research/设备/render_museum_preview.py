#!/usr/bin/env python3
# 按 WatchMuseumScreen.cpp 的绘图逻辑，离线渲染 C152 表盘预览（等价视觉效果）
from PIL import Image, ImageDraw, ImageFont
import math

SIZE = 466
CX, CY = 233, 214
FACE_R = 150

def rgb565(h):
    r = ((h >> 11) & 0x1F) << 3
    g = ((h >> 5) & 0x3F) << 2
    b = (h & 0x1F) << 3
    return (r, g, b)

kDialBg = rgb565(0x0000)
kDialRing = rgb565(0xC608)
kGold = rgb565(0xF9A0)
kLume = rgb565(0xF71F)
kSubBg = rgb565(0x1042)
kAccent = rgb565(0xFD20)

def font(sz, bold=False):
    for p in (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else []) + [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            pass
    return ImageFont.load_default()

def polar(cx, cy, r, angDeg):
    a = math.radians(angDeg)
    return (cx + r*math.sin(a), cy - r*math.cos(a))

img = Image.new('RGB', (SIZE, SIZE), (0,0,0))
d = ImageDraw.Draw(img)

# 外圈
for r, c in [(FACE_R+12, kDialRing), (FACE_R+9, kGold), (FACE_R, kDialRing),
             (FACE_R-2, kDialRing)]:
    d.ellipse([CX-r, CY-r, CX+r, CY+r], outline=c, width=2)

# 测速刻度
for i in range(60):
    a = i*6.0
    major = (i % 5 == 0)
    p1 = polar(CX, CY, FACE_R+10, a)
    p2 = polar(CX, CY, FACE_R+(3 if major else 6), a)
    d.line([p1, p2], fill=kGold if major else kDialRing, width=2 if major else 1)

f9 = font(15); f11 = font(18); fb = font(20, True); fsub = font(14)
marks = ["400","300","240","200","160","140","120","100","80","60"]
for i, m in enumerate(marks):
    x, y = polar(CX, CY, FACE_R+20, i*36.0)
    d.text((x, y), m, font=f9, fill=kLume, anchor='mm')

# 时标
for i in range(12):
    if i in (3,6,9): continue
    a = i*30.0
    p1 = polar(CX, CY, FACE_R-8, a)
    p2 = polar(CX, CY, FACE_R-30, a)
    col = kLume if i==0 else kGold
    d.line([p1,p2], fill=col, width=6 if i==0 else 4)
    if i==0:
        d.line([(p1[0]+4,p1[1]),(p2[0]+4,p2[1])], fill=kLume, width=3)
        d.line([(p1[0]-4,p1[1]),(p2[0]-4,p2[1])], fill=kLume, width=3)

def subdial(cx, cy, r, label, sweep):
    d.ellipse([cx-r,cy-r,cx+r,cy+r], fill=kSubBg, outline=kDialRing, width=2)
    d.ellipse([cx-r+3,cy-r+3,cx+r-3,cy+r-3], outline=rgb565(0x4208), width=1)
    for i in range(12):
        a=i*30.0
        p1=polar(cx,cy,r-4,a); p2=polar(cx,cy,r-(10 if i%3==0 else 7),a)
        d.line([p1,p2], fill=kGold, width=1)
    hx,hy=polar(cx,cy,r-12,sweep*360.0)
    d.line([(cx,cy),(hx,hy)], fill=kAccent, width=2)
    d.ellipse([cx-2,cy-2,cx+2,cy+2], fill=kGold)
    d.text((cx,cy+6), label, font=fsub, fill=kGold, anchor='mm')

subR=34
subdial(CX+78, CY, subR, "30", 0.35)
subdial(CX, CY+78, subR, "12", 0.12)
subdial(CX-78, CY, subR, "60", 0.72)

# 品牌
d.text((CX, CY-62), "ROLEX", font=fb, fill=kLume, anchor='mm')
d.text((CX, CY-40), "COSMOGRAPH", font=fsub, fill=kGold, anchor='mm')
d.text((CX, CY+52), "DAYTONA", font=fsub, fill=kGold, anchor='mm')
# 指针（演示时间 10:10:30）
def hands(hour, minute, second):
    ha = (hour%12)*30 + minute*0.5
    ma = minute*6 + second*0.1
    sa = second*6
    hx,hy = polar(CX,CY,62,ha); d.line([(CX,CY),(hx,hy)], fill=kLume, width=7)
    d.line([(CX,CY-1),(hx,hy-1)], fill=kGold, width=2)
    mx,my = polar(CX,CY,96,ma); d.line([(CX,CY),(mx,my)], fill=kLume, width=5)
    d.line([(CX+1,CY),(mx+1,my)], fill=kGold, width=2)
    sx,sy = polar(CX,CY,112,sa); tx,ty = polar(CX,CY,-18,sa)
    d.line([(tx,ty),(sx,sy)], fill=kAccent, width=2)
    d.ellipse([CX-5,CY-5,CX+5,CY+5], fill=kGold)
    d.ellipse([CX-2,CY-2,CX+2,CY+2], fill=kAccent)
hands(10,10,30)

# 底部赏析
d.text((CX, 440), "Cosmograph Daytona", font=f11, fill=kLume, anchor='mm')
d.text((CX, 458), "The King of Chronographs", font=f9, fill=kGold, anchor='mm')

out = '/opt/data/workspace/03_Research/设备/名表预览-daytona.png'
img.save(out)
print("预览图:", out)
