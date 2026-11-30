from PIL import Image, ImageFilter, ImageDraw
import os

BASE = '/opt/data/cache/scratch/c152-swim/C152/assets/character'
OUT = '/opt/data/cache/scratch/greenfield/frames_loops'
GROUPS = ['swim-loop-12', 'greeting-loop-12', 'talking-loop-12', 'sleeping-loop-12']
CANVAS = 468
FIGURE = 0.90  # 竖版立绘，人物放大到 90% 高度

os.makedirs(OUT, exist_ok=True)


def corner_color(img):
    w, h = img.size
    s = 16
    patches = [img.crop((0, 0, s, s)), img.crop((w-s, 0, w, s)),
               img.crop((0, h-s, s, h)), img.crop((w-s, h-s, w, h))]
    rs = gs = bs = 0
    from PIL import ImageStat as IS
    for p in patches:
        m = IS.Stat(p).mean
        rs += m[0]; gs += m[1]; bs += m[2]
    n = len(patches)
    return (int(rs/n), int(gs/n), int(bs/n))


def soft_mask(w, h, feather):
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rectangle([feather, feather, w-feather, h-feather], fill=255)
    return m.filter(ImageFilter.GaussianBlur(feather * 0.6))


manifest = []
for gi, g in enumerate(GROUPS):
    for fi in range(12):
        src_path = f'{BASE}/{g}/frame_{fi:02d}.png'
        im = Image.open(src_path).convert('RGB')
        # 按高度缩放到 FIGURE*CANVAS，保持纵横比
        target_h = int(CANVAS * FIGURE)
        ratio = target_h / im.height
        target_w = int(im.width * ratio)
        fg = im.resize((target_w, target_h), Image.LANCZOS)

        # 纯色背景 + 居中 + 极窄羽化
        color = corner_color(im)
        bg = Image.new('RGB', (CANVAS, CANVAS), color)
        mask = soft_mask(target_w, target_h, feather=int(min(target_w, target_h) * 0.03))
        off_x = (CANVAS - target_w) // 2
        off_y = (CANVAS - target_h) // 2
        bg.paste(fg, (off_x, off_y), mask)

        out_name = f'g{gi}_f{fi:02d}.jpg'
        bg.save(f'{OUT}/{out_name}', quality=91, optimize=True)  # baseline，禁用progressive(屏幕解码器不支持会黑屏)
        manifest.append((gi, fi, out_name))

sizes = [os.path.getsize(f'{OUT}/{n}') for _,_,n in manifest]
print('处理完成:', len(manifest), '帧, 总', sum(sizes), 'bytes, 平均', sum(sizes)//len(sizes))
print('各组:', {g: sum(s for (gg,_,_),s in zip(manifest,sizes) if gg==i) for i,g in enumerate(GROUPS)})
with open(f'{OUT}/manifest.txt','w') as f:
    for gi,fi,n in manifest:
        f.write(f'{gi} {fi} {n}\n')
