---
permalink: vault/02-knowledge/tools/grkit-ricoh-gr-胶片模拟与宽画幅
title: GRKit-RICOH GR 胶片模拟与宽画幅
type: note
---

# GRKit — 给 RICOH GR 加胶片色和 XPan 宽画幅

**一句话**：免费开源的 SD 卡插件，让 GR III / IIIx / IV 直接拍出 24+ 种胶片味和多画幅构图，不刷机、不拆机、拔卡即还原。

存档时间：2026-11-17　抓取版本：v1.6.3

## 关键事实

- 官网 https://grkit.app　GitHub https://github.com/ahonn/grkit　MIT 协议，免费，不要账号
- 支持 GR III、GR IIIx、GR IV（含 HDF 版）；GR IV Monochrome 不支持胶片色，只支持构图
- 更早的 GR / GR II 不支持
- 原理：文件放 SD 卡，开机后 1–2 秒加载，**不动固件**

## 能干什么

**胶片色**：Portra 400、Kodachrome 64、Velvia 100、Eterna 500T、Tri-X 400 等 24 种，可显示实时预览
**画幅**：XPan 65:24、2.35:1、16:9、4:3、5:4、7:6、1:1、3:4，画框外屏幕变暗
**辅助线**：三分、中心、黄金比、对角、黄金螺旋、动态对称
**自定义**：导入自己的 .cube LUT 或 Lightroom 预设当胶片色
**配方**：把参数组合存成 recipes，一键切换

## 怎么装 / 怎么退

装：官网 Install 页下载 GRKit.zip，把文件拷到 SD 卡根目录；或安装页直接写卡
退：删掉卡上的 `GRKIT` 和 `SCRIPT` 两个文件夹，照片不受影响；或直接拔卡

## 为什么值得看一眼

GR 本来就是随身街拍机，这个工具把它变成「口袋里的胶片机 + XPan」。拍短视频素材、拍片头空镜、拍人像封面，不用再买富士或哈苏 XPAN。

## 链接

- 官网 https://grkit.app
- 安装页 https://grkit.app/install/
- 快速启动说明 https://grkit.app/fastboot/
- 源码与版本 https://github.com/ahonn/grkit
- 最新 release https://github.com/ahonn/grkit/releases

## 原貌存档

![[attachments/grkit-2026-11-17.png]]