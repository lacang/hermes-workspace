#!/bin/bash
# 补抓关键名表图片，curl 带重试，规避 SSL 超时
OUT=/opt/data/workspace/03_Research/世界名表赏析/images
P=http://127.0.0.1:7890
mkdir -p "$OUT"

grab() {
  local tag="$1"; shift
  local q="$*"
  local enc=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$q")
  echo "=== $tag :: $q"
  local json
  json=$(curl -s --retry 4 --retry-delay 2 --retry-all-errors --max-time 60 -x $P \
    -H "User-Agent: HermesWatchMuseum/1.0" \
    "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=${enc}&gsrnamespace=6&gsrlimit=12&prop=imageinfo&iiprop=url&iiurlwidth=1200&format=json")
  echo "$json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
for pid,p in d.get('query',{}).get('pages',{}).items():
    ii=(p.get('imageinfo') or [{}])[0]
    u=ii.get('thumburl') or ii.get('url')
    t=p.get('title','')
    if u: print(pid+'\t'+u+'\t'+t)
" 2>/dev/null | head -8 | while IFS=$'\t' read -r pid url title; do
    low=$(echo "$title" | tr 'A-Z' 'a-z')
    case "$low" in *logo*|*svg*|*.pdf:*|*diagram*|*map*) continue;; esac
    fn="${tag}_${pid}.jpg"
    curl -s --retry 3 --retry-delay 1 --retry-all-errors --max-time 50 -x $P -H "User-Agent: HermesWatchMuseum/1.0" "$url" -o "$OUT/$fn"
    sz=$(stat -c%s "$OUT/$fn" 2>/dev/null || echo 0)
    if [ "$sz" -lt 8000 ]; then rm -f "$OUT/$fn"; else echo "  图 $fn $sz $title"; fi
  done
}

grab 01 "Patek Philippe Calibre 89 pocket watch"
grab 02 "Vacheron Constantin 57260 pocket watch"
grab 03 "Patek Philippe Grandmaster Chime 5175"
grab 05 "A. Lange Sohne Tourbograph tourbillon watch"
grab 06 "Girard Perregaux three bridges tourbillon"
echo "=== 完成 ==="
ls -lh "$OUT" | grep -E '0[12356]_' | tail -20
