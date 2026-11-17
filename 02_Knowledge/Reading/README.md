---
type: 入口
tags:
- 阅读
- 系统说明
updated: 2026-11-16
audience: 人
permalink: vault/02-knowledge/reading/readme
---

# 每日阅读 · 入口

> 手机入口：<http://120.53.91.20/vault/> → 「阅读书架（每日一段）」
> 全部东西都在这个目录里，没有第二个地方。

## 一句话说明

书用 iPhone 自带「图书」App 看（EPUB 直接下载导入，进度 iCloud 自己同步）；
每天我推一段 + 问一句，你随口回，我负责记成笔记。

## 目录

| 位置 | 是什么 |
|---|---|
| `书架.md` | 首批 5 本 + 下载链接 + 每本一句“为什么现在读” |
| `books/` | EPUB 原文件（本地留档，已 gitignore） |
| `books/src/` | 从 EPUB 抽出的纯文本（推送切片用，已 gitignore） |
| `books.json` | 书目、切片方式、问题库、起始位置 |
| `每日/YYYY-MM-DD.md` | 每天推的那一段 + 你回的话 |
| `笔记/<书名>.md` | 同一本书的回答按日期累积 |
| `.state.json` | 每本读到哪了（机器读，不用管） |

## 每天怎么跑（手动，还没上定时）

```bash
# 推今天的一段（默认《菜根谭》，写笔记 + 推进度）
python3 /opt/data/scripts/reading/reading_daily.py

# 换书
python3 /opt/data/scripts/reading/reading_daily.py --book lunyu

# 只看会推什么，不写文件、不推进度
python3 /opt/data/scripts/reading/reading_daily.py --preview

# 看书单进度
python3 /opt/data/scripts/reading/reading_daily.py --list

# 你回了话，记下来
python3 /opt/data/scripts/reading/reading_record.py --last --text "回的原话"
```

## 三条设计原则

1. **不制造作业感**：一段 200–400 字，一个问题，回一句就够；不想回发「跳过」，不算欠账。
2. **不追连续天数**：断更不惩罚，进度只往前走，不排名、不打卡。
3. **笔记归你**：所有回答落在本目录，删除只需删文件，不涉及任何外部账号。

## 相关

- 决策与对比过程：`03_Research/每日阅读系统.md`
- 书源全部为公版（Project Gutenberg），无盗版源。