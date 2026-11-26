#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse, os

OUT = "/opt/data/workspace/03_Research/设备/ui-refs"
os.makedirs(OUT, exist_ok=True)
PROXY = "http://127.0.0.1:7890"

opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
opener.addheaders = [("User-Agent", "HermesWatchResearch/1.0 (personal use)")]
urllib.request.install_opener(opener)

queries = [
    ("Patek Philippe tourbillon dial", "patek-tourbillon"),
    ("Patek Philippe perpetual calendar moonphase", "patek-perpetual"),
    ("Vacheron Constantin tourbillon", "vc-tourbillon"),
    ("Vacheron Constantin minute repeater", "vc-repeater"),
    ("minute repeater pocket watch dial", "minute-repeater"),
    ("tourbillon watch dial grand complication", "grand-complication"),
    ("Geneva seal hallmarked watch dial", "geneva-hallmark"),
]

manifest = []
for q, tag in queries:
    params = {
        "action": "query", "generator": "search", "gsrsearch": q,
        "gsrnamespace": "6", "gsrlimit": "8", "prop": "imageinfo",
        "iiprop": "url", "iiurlwidth": "1000", "format": "json",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    try:
        data = json.load(opener.open(url, timeout=25))
    except Exception as e:
        print("FAIL search", q, repr(e), flush=True)
        continue
    pages = data.get("query", {}).get("pages", {})
    got = 0
    for pid, p in pages.items():
        ii = (p.get("imageinfo") or [{}])[0]
        imgurl = ii.get("thumburl") or ii.get("url")
        if not imgurl:
            continue
        title = p.get("title", "")
        fn = tag + "_" + str(pid) + ".jpg"
        try:
            raw = opener.open(imgurl, timeout=30).read()
            if len(raw) < 6000:
                continue
            with open(os.path.join(OUT, fn), "wb") as f:
                f.write(raw)
            manifest.append((tag, title, fn, len(raw)))
            print("OK", fn, len(raw), title[:70], flush=True)
            got += 1
        except Exception as e:
            print("DLFAIL", fn, repr(e), flush=True)
        if got >= 3:
            break
    print("-- done", tag, got, flush=True)

with open(os.path.join(OUT, "高级制表参考清单.txt"), "w", encoding="utf-8") as f:
    for tag, title, fn, n in manifest:
        f.write("%s | %s | %s | %d bytes\n" % (tag, title, fn, n))
print("TOTAL", len(manifest), flush=True)
