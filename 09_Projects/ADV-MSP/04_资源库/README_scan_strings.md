---
permalink: vault/09-projects/adv-msp/04-资源库/readme-scan-strings
title: README_scan_strings
type: note
---

# 汉化扫描工具 scan_strings.py

2026-11-28 ｜ 已实测于 Bruce 1.17 与 Flipper 移植版源码快照

> 第二轮（2026-11-28）：工具已升级，产出拆成 ui / menu 两套清单，带上下文、动态串、宽度风险标注。结论和用法见《第二轮说明.md》。下方是第一轮方法记录，保留供对比。

## 为什么不用「扫全部字符串」

第一版我扫了全量字面量并按特征过滤，Bruce 得 6712 条「UI 候选」，抽检发现一半是噪音：协议名（`Ford V0`）、设备名（`Netgear`、`ipad`）、MAC 片段（`C4:AE:12`）、技术串（`USB CDC`、`spi_ss`）。这些翻成中文毫无意义，还会污染词表。

## 现在按渲染调用点定位

改判据：一个字面量只有在**同一行出现 UI 渲染调用**时才算界面文字。覆盖 Bruce 的 `display.` / `tft.` / `canvas.` / `setCursor` / `drawCentreString`，Flipper 的 `canvas_draw_str` / `widget_add_string_element` / `dialog_message` / `elements_multiline_text` / `submenu_add_item` / `menu_add_item` 等。

抽检结果：命中项基本都是真界面文字（`Booting`、`Press any key to continue`、`Click=Select ESC=Back`、`-=Information=-`、`Battery low!`），可翻译率高。

## 实测数据

Bruce 1.17（`src/`，560 个源文件）
- ui 模式：477 个渲染行，去重 **272 条**可翻文案
- all 模式：去重 6712 条 ui 候选 + 595 条格式串

Flipper 移植 ElicoftZ（`applications/`，1503 个源文件）
- ui 模式：446 个渲染行，去重 **359 条**
- all 模式：去重 7601 条 ui 候选 + 1390 条格式串

## 两种模式怎么用

- `--mode ui`（默认）：拿到的是高置信、可直接进翻译表的文案。做汉化主表用这个。
- `--mode all`：拿到「可能相关」的广谱清单，用于估总量和找漏网的菜单数组（写在结构体里、没跟渲染调用同行的那种）。需要人工过一遍。

真实汉化工作量在两者之间：ui 模式会漏掉结构体数组里的菜单项，all 模式会把数据常量卷进来。

## 用法

```
python3 scan_strings.py <源码根目录> [-o out.json] [--mode ui|all] [--min-len N]
```

输出 JSON：`root` / `mode` / `files_scanned` / `ui_lines` / `unique` / `strings[]`，每条含 `file`（相对路径）、`line`、`text`、`dup`。`dup=true` 表示同一条文案在别处已出现过，翻译一次即可。

## 已产出的清单

- `bruce_ui.json`（272 条）、`bruce_strings.json`（全量）
- `flipper_ui.json`（359 条）、`flipper_strings.json`（全量）

## 已知局限

1. **结构体数组里的菜单项抓不到**——`{"Option A", cbA}` 这种没有渲染调用同行。要补，得加「结构体初始化列表」识别。
2. **多行拼接的字符串会漏**——`"aaa" "bbb"` 跨行拼接只取到片段。
3. **Bruce 的中文版参考**：上游无中文包，`sunshinexk/Bruce-Cardputer-zh` 这类独立 fork 有现成译法，正式翻译前应先对照它，避免重造。
4. 只读工具，不修改源码；扫描不写设备。