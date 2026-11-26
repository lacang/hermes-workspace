#!/bin/bash
# 名表博物馆第一页：素材盘点 + iris 页面架构探查（内部技术报告，非交付文档）
set -u
IMG=/opt/data/workspace/03_Research/世界名表赏析/images
SRC=/opt/data/workspace/03_Research/设备/stopwatch-src/iris
OUT=/opt/data/workspace/03_Research/设备/名表博物馆-第一页方案.md
{
echo "# 名表博物馆 第一页 技术探查"
echo "目标6块: 1百达翡丽Calibre89 / 3百达翡丽GrandmasterChime6300 / 5朗格Tourbograph / 7爱彼皇家橡树 / 9欧米茄超霸 / 10劳力士迪通拿"
echo "批次1优先: 1 3 5 7 9 10（盘面清晰/动效好做/辨识度高）"
echo ""
echo "## 1. 素材盘点"
echo "images 总数:"; ls -1 "$IMG" 2>/dev/null | wc -l
for n in 01 03 05 07 09 10; do
  echo "--- 前缀 $n ---"
  ls -lh "$IMG"/${n}_* 2>/dev/null | awk '{print $5, $9}' || echo "无"
done
echo ""
echo "## 2. iris 页面架构"
echo "--- 文件树 src/apps + src/screens ---"
find "$SRC/src/apps" "$SRC/src/screens" -type f 2>/dev/null | sort
echo "--- include 头 ---"
find "$SRC/include" -type f 2>/dev/null | sort
echo ""
echo "--- WatchApp.cpp ---"
sed -n '1,160p' "$SRC/src/apps/watch/WatchApp.cpp" 2>/dev/null
echo ""
echo "--- App.cpp (注册入口) ---"
sed -n '1,140p' "$SRC/src/App.cpp" 2>/dev/null
echo ""
echo "## 3. M5GFX 图片/动效线索"
grep -rhnE 'drawJpeg|drawPng|drawBmp|JPEG|LGFX_Sprite|TFT|pushSprite|drawImage' "$SRC/src" "$SRC/include" 2>/dev/null | head -40
} > "$OUT" 2>&1
echo "方案已写: $OUT"
wc -l "$OUT"
