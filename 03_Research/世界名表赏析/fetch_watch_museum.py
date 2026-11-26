#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取 10 块名表的权威资料 + 高清盘面图，作为腕上名表赏析固件的素材库。"""
import json, urllib.request, urllib.parse, os, time

OUT = "/opt/data/workspace/03_Research/世界名表赏析"
IMG = os.path.join(OUT, "images")
os.makedirs(IMG, exist_ok=True)
PROXY = "http://127.0.0.1:7890"
UA = "HermesWatchMuseum/1.0 (personal appreciation project)"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
opener.addheaders = [("User-Agent", UA)]
urllib.request.install_opener(opener)

# (编号, 中文名, 英文名, 维基搜索词, 一句话封神理由)
WATCHES = [
    (1, "百达翡丽 Calibre 89", "Patek Philippe Calibre 89", "Patek Philippe Calibre 89", "33项复杂功能，称霸最复杂机械表数十年"),
    (2, "江诗丹顿 57260", "Vacheron Constantin 57260", "Vacheron Constantin 57260", "57项功能，现存最复杂的机械表"),
    (3, "百达翡丽 Grandmaster Chime 6300", "Patek Philippe Grandmaster Chime", "Patek Philippe Grandmaster Chime", "大自鸣、三问、万年历集于一身"),
    (4, "宝玑 玛丽·安托瓦内特", "Breguet Marie Antoinette", "Breguet Marie Antoinette watch", "1783年的传奇怀表，制表史圣杯"),
    (5, "朗格 Tourbograph", "A. Lange & Söhne Tourbograph", "A. Lange Söhne tourbillon", "德国制表巅峰，芝麻链+陀飞轮+万年历"),
    (6, "芝柏三金桥陀飞轮", "Girard-Perregaux Three Gold Bridges", "Girard-Perregaux tourbillon three gold bridges", "三金桥陀飞轮，机械美学的图腾"),
    (7, "爱彼皇家橡树", "Audemars Piguet Royal Oak", "Audemars Piguet Royal Oak", "豪华运动表鼻祖，八角舷窗设计"),
    (8, "积家 Reverso", "Jaeger-LeCoultre Reverso", "Jaeger-LeCoultre Reverso", "翻转表，装饰艺术经典"),
    (9, "欧米茄超霸", "Omega Speedmaster", "Omega Speedmaster", "登月表，第一块戴上月球的手表"),
    (10, "劳力士迪通拿", "Rolex Daytona", "Rolex Daytona", "计时之王，赛道传奇"),
]

def wiki_extract(term):
    params = {
        "action": "query", "generator": "search", "gsrsearch": term,
        "gsrlimit": "1", "prop": "extracts", "exintro": "1",
        "explaintext": "1", "format": "json",
    }
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    try:
        data = json.load(opener.open(url, timeout=25))
        pages = data.get("query", {}).get("pages", {})
        for p in pages.values():
            return (p.get("title", ""), (p.get("extract", "") or "")[:900])
    except Exception as e:
        print("  摘要失败", repr(e), flush=True)
    return ("", "")

def grab_images(term, tag, n=3):
    params = {
        "action": "query", "generator": "search", "gsrsearch": term,
        "gsrnamespace": "6", "gsrlimit": "10", "prop": "imageinfo",
        "iiprop": "url", "iiurlwidth": "1200", "format": "json",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    got = []
    try:
        data = json.load(opener.open(url, timeout=25))
        pages = data.get("query", {}).get("pages", {})
        for pid, p in pages.items():
            ii = (p.get("imageinfo") or [{}])[0]
            iu = ii.get("thumburl") or ii.get("url")
            if not iu:
                continue
            title = p.get("title", "")
            low = title.lower()
            if any(s in low for s in [".svg", ".pdf", ".webm", ".ogv", "logo", "map", "diagram"]):
                continue
            fn = "%02d_%s_%s.jpg" % (tag[0], tag[1], pid)
            try:
                raw = opener.open(iu, timeout=30).read()
                if len(raw) < 8000:
                    continue
                with open(os.path.join(IMG, fn), "wb") as f:
                    f.write(raw)
                got.append((title, fn, len(raw)))
                print("  图", fn, len(raw), title[:50], flush=True)
            except Exception:
                pass
            if len(got) >= n:
                break
    except Exception as e:
        print("  图失败", repr(e), flush=True)
    return got

lines = [
    "# 腕上世界名表赏析 · 权威资料库",
    "",
    "> 用途：StopWatch C152 固件「名表赏析」内容的查证底稿。每块表一页：真实盘面 + 复杂功能动效 + 赏析文案。",
    "> 图片均为 Wikimedia Commons 公开图，存 images/。文案中「封神理由」为制作方概括，其余来自维基摘要，未逐条独立核实。",
    "",
]
for num, zh, en, term, why in WATCHES:
    print("==", num, zh, flush=True)
    title, extract = wiki_extract(term)
    imgs = grab_images(term, (num, "img"))
    lines += [
        "## %d. %s" % (num, zh),
        "",
        "- 英文名：%s" % en,
        "- 封神理由：%s" % why,
        "- 维基词条：%s" % (title or "未找到"),
        "",
        "**维基摘要（英文原文，供文案提炼）：**",
        "",
        extract or "（无摘要）",
        "",
        "**候选盘面图：**",
        "",
    ]
    for it, fn, sz in imgs:
        lines.append("- `images/%s` — %s (%d bytes)" % (fn, it, sz))
    if not imgs:
        lines.append("- （未抓到合适图片，需人工补）")
    lines.append("")
    time.sleep(1)

with open(os.path.join(OUT, "名表资料库.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("完成，共", len(WATCHES), "块表", flush=True)
