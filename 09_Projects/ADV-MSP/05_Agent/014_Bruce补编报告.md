---
permalink: vault/09-projects/adv-msp/05-agent/014-bruce-补编报告
title: 014_Bruce补编报告
type: note
---

=== Bruce m5stack-cardputer 串行补编 Sun Nov 29 11:28:36 CST 2026 ===
起始磁盘: 9.6G
内存: 3.7Gi/7.5GiBUILD_RC=0
RAM:   [====      ]  39.5% (used 129396 bytes from 327680 bytes)
Flash: [=====     ]  53.6% (used 4500432 bytes from 8388608 bytes)
======================== [SUCCESS] Took 209.26 seconds ========================
m5stack-cardputer  SUCCESS   00:03:29.258
结束磁盘: 9.3G
=== 结束 Sun Nov 29 11:32:08 CST 2026 ===

## 收尾：merge + 可复现验证（11:32 补做）
- firmware.bin 实际在 `.pio/build_m5stack-cardputer/m5stack-cardputer/` 子目录，脚本首轮路径判断漏了这层，merge 未自动执行；已手动补做。
- merge 成功：`Bruce-m5stack-cardputer-rebuild.bin`，Wrote 0x45adf0 bytes，4.4M。
- SHA256 逐字节一致：`115fd8fd7a161cc49592de776972473de24ff85bc453d25143225cd778d7f957`（原版与重编版相同）——**可复现构建验证通过**。
- 注：此 SHA 与早期入库记录的 `01f4d48a...` 不同，因为这次编译用了新拉取的 toolchain-xtensa-esp-elf 14.2.0+20260121；当前磁盘上 Bruce-m5stack-cardputer.bin 已是 115fd8fd 版本，两版内容一致。
