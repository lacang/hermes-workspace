import os

frames = []
for i in range(1, 9):
    p = f'frames/frame_{i}.jpg'
    frames.append(open(p, 'rb').read())

out = []
out.append('// 8-frame idle animation generated from character reference sheet')
out.append('#pragma once')
out.append('#include <cstddef>')
out.append('')
for i, data in enumerate(frames):
    out.append(f'static const unsigned char idle_frame_{i+1}[] PROGMEM = {{')
    for j in range(0, len(data), 20):
        out.append('  ' + ','.join(f'0x{b:02x}' for b in data[j:j+20]) + ',')
    out.append('};')
    out.append('')

out.append('struct IdleFrame { const unsigned char* data; size_t len; };')
out.append('static const IdleFrame idle_frames[] PROGMEM = {')
for i, data in enumerate(frames):
    out.append(f'  {{ idle_frame_{i+1}, {len(data)} }},')
out.append('};')
out.append('static const int idle_frame_count = 8;')
out.append('')

open('src/idle_frames.h', 'w').write('\n'.join(out))
print('生成 src/idle_frames.h', os.path.getsize('src/idle_frames.h'), 'bytes, 8 frames')
