from PIL import Image, ImageFilter, ImageDraw
import os

SRC = '/opt/data/cache/documents/native-inputs/e392afafd222f1dcb0be0b64b6cda6cef8091586fb5513e35620929cb70c21e5/img_047fe631251c.jpg'
OUT = 'frames'
CANVAS = 468
FIGURE = 0.88  # 人物放大到 88%

os.makedirs(OUT, exist_ok=True)
src = Image.open(SRC).convert('RGB')
W, H = src.size
cw, ch = W // 4, H // 2


def corner_color(cell):
    """采样四角平均色，得到干净的深蓝背景色。"""
    w, h = cell.size
    s = 24
    patches = [
        cell.crop((0, 0, s, s)),
        cell.crop((w - s, 0, w, s)),
        cell.crop((0, h - s, s, h)),
        cell.crop((w - s, h - s, w, h)),
    ]
    rs = gs = bs = 0
    for p in patches:
        stat = ImageStat(p)
        rs += stat[0]; gs += stat[1]; bs += stat[2]
    n = len(patches)
    return (int(rs / n), int(gs / n), int(bs / n))


def ImageStat(img):
    """返回 RGB 三通道均值。"""
    from PIL import ImageStat as IS
    st = IS.Stat(img).mean
    return st[0], st[1], st[2]


def soft_mask(size, feather):
    m = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rectangle([feather, feather, size - feather, size - feather], fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather * 0.6))


for i in range(8):
    r, c = divmod(i, 4)
    cell = src.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))

    # 纯深蓝背景：采样原格四角色，无模糊人物 → 无重影光晕
    color = corner_color(cell)
    bg = Image.new('RGB', (CANVAS, CANVAS), color)

    # 人物放大到 88%，居中，极窄羽化融入纯色背景
    fg_size = int(CANVAS * FIGURE)
    fg = cell.resize((fg_size, fg_size), Image.LANCZOS)
    mask = soft_mask(fg_size, feather=int(fg_size * 0.03))
    off = (CANVAS - fg_size) // 2

    bg.paste(fg, (off, off), mask)
    bg.save(f'{OUT}/frame_{i+1}.jpg', quality=91, optimize=True)

sizes = [os.path.getsize(f'{OUT}/frame_{i+1}.jpg') for i in range(8)]
print('重切完成(人物88%+纯色背景无光晕): 8 帧', CANVAS, 'x', CANVAS, '总', sum(sizes), 'bytes')
