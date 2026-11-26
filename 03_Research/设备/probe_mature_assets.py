#!/usr/bin/env python3
# 找成熟表盘资产：1) 重试 tinybit/5212 逐像素重建项目 2) Wikimedia 抓 6 款表正面高清盘面
import json, os, subprocess, urllib.request, urllib.parse

OUT = '/opt/data/workspace/03_Research/设备/成熟表盘资产探查'
os.makedirs(OUT, exist_ok=True)
proxy = 'http://127.0.0.1:7890'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({'http': proxy, 'https': proxy}))
opener.addheaders = [('User-Agent', 'Mozilla/5.0 watch-asset-research')]

print('=== 1. 重试 tinybit/5212 (多方式) ===')
repo = '/opt/data/workspace/03_Research/设备/stopwatch-src/tinybit5212'
for host in ['https://ghproxy.net/https://raw.githubusercontent.com/tinybit/5212/main/README.md',
             'https://raw.githubusercontent.com/tinybit/5212/main/README.md']:
    try:
        data = opener.open(host, timeout=25).read()
        print('OK', host, len(data), 'bytes')
        with open(os.path.join(OUT, 'tinybit5212_README.md'), 'wb') as f:
            f.write(data)
        break
    except Exception as e:
        print('FAIL', host, repr(e)[:80])

print('=== 2. Wikimedia 正面盘面图 ===')
queries = {
    '10_daytona': 'Rolex Cosmograph Daytona dial front',
    '09_speedmaster': 'Omega Speedmaster dial front',
    '07_royaloak': 'Audemars Piguet Royal Oak dial',
    '01_calatrava': 'Patek Philippe Calatrava dial',
    '03_grandmaster': 'Patek Philippe Grandmaster Chime dial',
    '05_lange': 'A Lange Sohne Tourbograph dial',
}
manifest = {}
for key, q in queries.items():
    params = {
        'action': 'query', 'generator': 'search', 'gsrsearch': q,
        'gsrnamespace': '6', 'gsrlimit': '8', 'prop': 'imageinfo',
        'iiprop': 'url|size|mime', 'iiurlwidth': '900', 'format': 'json',
    }
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)
    try:
        j = json.loads(opener.open(url, timeout=30).read().decode('utf-8'))
        pages = j.get('query', {}).get('pages', {})
        items = []
        for p in pages.values():
            ii = (p.get('imageinfo') or [{}])[0]
            if ii.get('mime', '').startswith('image/') and ii.get('width', 0) >= 600:
                items.append({'title': p.get('title'), 'w': ii.get('width'),
                              'h': ii.get('height'), 'thumb': ii.get('thumburl'),
                              'url': ii.get('url')})
        manifest[key] = items
        print(key, '候选', len(items))
        for it in items[:5]:
            print('   ', it['w'], 'x', it['h'], it['title'][:70])
    except Exception as e:
        manifest[key] = []
        print(key, 'FAIL', repr(e)[:80])

with open(os.path.join(OUT, 'manifest.json'), 'w') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print('清单:', os.path.join(OUT, 'manifest.json'))
print('DONE')
