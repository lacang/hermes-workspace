---
permalink: vault/09-projects/adv-msp/01-调研/e-sw1-驱动来源
title: E_SW1驱动来源
type: note
---

# SW1 驱动来源追踪（P1，已定案）

2026-11-28 ｜ 结论：SW1 不是 ESP32 的 GPIO，是 CC1101 自己的 GDO2，经 IOCFG2 寄存器强制高低。双源交叉确认。

## 一、结论

U219 帽的 RF 通路有两个 SP3T 开关（U4、U5，均为 BGS13SN8E6327XTSA1），控制端是 RF_SW0 与 RF_SW1。

- **RF_SW0** = ESP32 的 GPIO13，直接由 MCU 驱动
- **RF_SW1** = **CC1101 的 GDO2 引脚（pin 3）**，经 R4 330Ω 串到开关的 V1 端。**这颗脚没有连到 ESP32**，只能通过写 CC1101 的 `IOCFG2` 寄存器把它强制拉高或拉低

所以「SW1 的驱动来源」这个问题的答案是：**它不需要额外 GPIO，CC1101 自己就能驱动它**。任何固件只要能写 CC1101 寄存器，就能切全部频段。

## 二、两个独立证据

**证据一：原理图（PDF 文字层坐标）**

`SCH_Cap_CC1101_SCH_V0.3_20260528.pdf` 第 3 页：
- U3 = CC1101RGPR，其 pin 3 = GDO2
- R4（330Ω）一端接 U3 的 GDO 区，另一端网络名 `CC1101_RF_SW1`
- U4、U5 的 V1 端都标 `CC1101_RF_SW1`，V2 端标 `CC1101_RF_SW0`
- 第 1 页 Cardputer-Adv PIN MAP 只有 `CC1101_RF_SW0` 在 G13，**没有 SW1 的地方脚**——这与「SW1 不接 MCU」一致

**证据二：Bruce 源码，且作者自己写明了**

`src/modules/rf/rf_utils.cpp:432-451`：
```
// M5Stack Cap CC1101 antenna path: the SP3T switches are driven by RF_SW0 (a GPIO) and
// RF_SW1, which is the CC1101's own GDO2 pin - not routed to the ESP32, so it is forced
// high/low through IOCFG2. Written on every call because Init() resets IOCFG2.
...
uint8_t band = frequency < 374 ? 0 : (frequency < 650.5 ? 1 : 2); // 315 / 433 / 868-915
pinMode(CAP_CC1101_SW0_PIN, OUTPUT);
digitalWrite(CAP_CC1101_SW0_PIN, band == 0 ? LOW : HIGH);
// 0x2F = GDO2 forced low, 0x6F = same with the output inverted, i.e. forced high.
ELECHOUSE_cc1101.SpiWriteReg(CC1101_IOCFG2, band == 1 ? 0x2F : 0x6F);
```

## 三、真实切换逻辑（Bruce 已实现，与官方真值表吻合）

| 频段 | SW0 (G13) | SW1 (GDO2/IOCFG2) | 官方真值表 |
|---|---|---|---|
| 315（<374MHz） | 低 | 高（0x6F） | 0,1 → 315 ✓ |
| 433（374–650MHz） | 高 | 低（0x2F） | 1,0 → 433 ✓ |
| 868/915（>650MHz） | 高 | 高（0x6F） | 1,1 → 868/915 ✓ |

Bruce 用 10ms 结算延时，且因 `Init()` 会重置 IOCFG2，所以**每次设频都重写**——这个细节说明作者踩过坑。

## 四、两个已确认的坑

**坑一：`rf_jammer` 绕过切换逻辑。** 源码注释自己写明：`rf_jammer` 直接调 `ELECHOUSE_cc1101.setMHZ()`，跳过了这个 wrapper，所以**跨频段跳频时天线路径不跟着切**，结果是跨频段干扰收不到。要修就得让 `rf_jammer` 也走 wrapper。这是 Bruce 的上游缺陷，不是我们引入的。

**坑二：官方文档真值表与官方驱动可能不一致。** 源码注释写「Truth table taken from M5's driver (uiflow libs/cap/cc1101.py); the docs' table lists different SW0/SW1 values for 315/433 MHz - if one band comes out deaf, swap them here」。我核对下来 Bruce 的实现与文档页真值表是一致的，所以这句注释要么指早期文档版本，要么作者记混了。**但这条提醒有价值：真机若某频段收不到，优先怀疑 SW0/SW1 组合而不是射频硬件。**

## 五、等级判定（按 P1 能力分级规范）

- SW1 驱动来源：**L1（知识确认）**，双源交叉：原理图 + 上游源码注释。证据强度高，但仍无运行证据。
- Bruce 多频段切换：**L1**。代码路径清楚，未上机。
- 要升到 L2：上机读 CC1101 的 PARTNUM/VERSION 寄存器（应为 0x00/0x14）。
- 要升到 L3：在 315/433/868 各收一条真实信号，且换频段后仍能收到。
- 要升到 L4：连续切换 100 次无一次收不到，跨频段干扰验证通过（需先修 `rf_jammer`）。

## 六、对项目的直接结论

1. **不需要为 SW1 做任何硬件改动或额外接线**，软件写寄存器即可。
2. 任何新固件接 U219，只要实现「设频段 → 写 SW0 电平 + 写 IOCFG2」两件事就能全频段工作。这条应写进 manifest 的能力声明与测试项。
3. 测试框架的 `subghz-band-switch` 测试项设计明确了：不是测「能不能发」，是测「切频段后还能不能收」，因为前者不依赖天线路径、后者才依赖。