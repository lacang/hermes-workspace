---
permalink: vault/09-projects/adv-msp/05-agent/adv-u002-红外模块与键盘冲突审计
title: ADV_U002红外模块与键盘冲突审计
type: note
---

# ADV U002 红外模块与键盘冲突专项审计

- 日期：2026-11-29
- 审计对象：当前中文 Bruce 工程（`/opt/data/cache/scratch/dolphin_real`）+ 当前中文候选固件的红外/键盘配置
- 审计性质：**纯静态只读审计**。未修改代码、未刷机、未连接硬件、未上电任何设备。
- 候选固件：`Dolphin-U219-CardputerADV-ZH-v1.0.0-full-8MB.bin`，SHA256 `4c29a51cc92e93c985f5b7eeb66cbf8796cc66c43443fe8f6de7aebaa6912c92`，`flash_verified=false`、`functional_verified=false`

---

## 一、四个明确结论（先看这里）

1. **是否发现 G8/G9 冲突：未发现。** 【源码】当前工程里红外收发与键盘在物理引脚和总线两个层面都完全分离：红外走 Grove(QWIIC) 的 G2/G1，键盘走 I²C 的 G8/G9/G11。红外 HAL 只操作 RMT 与 GPIO，**不初始化、不重配 I²C 总线**；git 全历史中没有任何把红外配到 G8/G9 的代码。用户给出的官方正确映射（IR_TX=G2、IR_RX=G1）与工程实际配置逐位吻合。

2. **是否存在硬件损伤证据：审计无法证明，也没有发现。** 【尚未验证】本次为纯静态审计，没有任何实测、诊断或硬件检测数据。引脚既然不冲突，若真机上确实出现过键盘异常，最可能是**接线错误**或**电气损伤**（见第五节三可能性区分），但两者都缺乏证据，均不能下结论，必须真机排查后才能定性。

3. **中文候选固件是否需要修复：就红外/键盘冲突而言，不需要。** 【源码】当前候选固件的红外配置（G2/G1）与键盘配置（G8/G9/G11）都正确，不存在冲突，没有为这个问题改固件的理由。这是接线/电气层面的问题，不是固件 bug。**不要为此改动或重编固件。**

4. **真机如何安全恢复和验证键盘：见第六节。** 先物理断开红外模块再断电重启做 A/B 对照；键盘恢复即证明问题在接线或模块；不恢复再走固件回滚验证与电气检查。

> 一句话：工程代码无冲突、固件无需改；问题大概率在"怎么接的线"或"电气层面"，需要真机用 A/B 法定位，静态审计到此为止。

---

## 二、引脚映射对照（核心证据）

来源：`components/furi_hal/boards/board_m5stack_cardputer_adv.h`、`components/furi_hal/furi_hal_infrared.c`

| 功能 | 信号 | 引脚 | 总线/外设 | 证据行 |
|---|---|---|---|---|
| 键盘 TCA8418 | SDA | **G8** | I²C_NUM_0 | board.h:66 `KB_PIN_SDA 8` |
| 键盘 TCA8418 | SCL | **G9** | I²C_NUM_0 | board.h:67 `KB_PIN_SCL 9` |
| 键盘 TCA8418 | INT | **G11** | GPIO 中断 | board.h:68 `KB_PIN_INT 11` |
| 键盘 TCA8418 | I²C 地址 | 0x34 | — | board.h:69 `KB_I2C_ADDR 0x34` |
| Grove(QWIIC) | SDA | **G2** | GPIO/RMT | board.h:207 `BOARD_PIN_QWIIC_SDA 2` |
| Grove(QWIIC) | SCL | **G1** | GPIO/RMT | board.h:208 `BOARD_PIN_QWIIC_SCL 1` |
| 红外内部发射 | TX | G44 | RMT | furi_hal_infrared.c:28（注释"internal LED is on G44"） |
| 红外内部接收 | RX | G1 | RMT | 同上注释（与 Grove SCL 共用 G1） |
| 红外外接模块(U002) | TX | **G2** | RMT/GPIO | .c:39 `IR_GROVE_TX_GPIO = BOARD_PIN_QWIIC_SDA` |
| 红外外接模块(U002) | RX | **G1** | RMT/GPIO | .c:40 `IR_GROVE_RX_GPIO = BOARD_PIN_QWIIC_SCL` |

**与用户给的官方前提逐项核对：**

- 键盘 G8=SDA / G9=SCL / G11=INT → 工程一致 ✔
- Grove G2 / G1 → 工程一致 ✔
- 正确映射 IR_TX=G2 / IR_RX=G1 → 工程 `IR_GROVE_TX=G2`、`IR_GROVE_RX=G1` 一致 ✔
- Unit IR 黄=TX、白=RX、红=5V、黑=GND → 硬件接线规范，见第六、七节

**关键分离结论**：键盘占 G8/G9/G11 且独占 I²C_NUM_0；红外占 G2/G1 且只用 RMT+GPIO。二者无任何引脚或总线交集。

---

## 三、逐条任务对应证据

### 任务1 检查当前中文工程及历史红外代码
【源码】红外相关实现集中在 `components/furi_hal/furi_hal_infrared.c/.h`；应用层红外在 `lib/infrared/`、`applications_user/flipper_xremote/infrared/`、`applications_user/protopirate/`。均为信号编解码与 RMT 收发，无板级 I²C 引脚配置。

### 任务2 搜索所有 Unit IR / IR_TX / IR_RX / GPIO8/9/1/2 配置
【源码】全树 grep 结果：
- `IR_TX_GPIO/IR_RX_GPIO` = `gpio_ir_tx.pin`/`gpio_ir_rx.pin`（板级定义，内部 G44/G1）；
- `IR_GROVE_TX_GPIO/IR_GROVE_RX_GPIO` = QWIIC_SDA(G2)/QWIIC_SCL(G1)；
- G8/G9 仅出现在键盘 TCA8418 与电量计（见任务5 旁注），**没有任何红外代码引用 G8/G9**。

### 任务3 是否存在把红外配到 G8/G9 的代码
【源码】否。`git grep` 覆盖全部历史提交（`git rev-list --all`），红外相关命中均为协议常量（如 `INFRARED_COMMON_CARRIER_FREQUENCY`）或文本，无一处将红外 TX/RX 绑定到 GPIO8/GPIO9。

### 任务4 红外初始化是否会重新配置键盘 I²C 总线
【源码】不会。对 `furi_hal_infrared.c` 全文检索 `i2c` 关键字**零命中**；红外只用 RMT（`rmt_config`/`rmt_driver_install`）与 GPIO（`gpio_config`/`gpio_set_level`/`gpio_get_level`）。其自动探测回环逻辑（约 550-595 行）只对 `IR_GROVE_TX_GPIO`(G2) 输出、`IR_GROVE_RX_GPIO`(G1) 读入，不触碰 I²C 外设，更不会调用 `i2c_param_config`/`i2c_driver_install`。

### 任务5 键盘 TCA8418 初始化、I²C 地址、SDA/SCL、INT
【源码】`targets/m5stack_cardputer_adv/target_input.c`：
- 独占 `I2C_NUM_0`：446 行 `i2c_param_config(KB_I2C_PORT, &conf)`、451 行 `i2c_driver_install(KB_I2C_PORT, ...)`；
- 地址 `0x34`（board.h:69），SDA=G8/SCL=G9（board.h:66-72），INT=G11；
- 上电后写配置寄存器使 TCA8418 退出睡眠（约 334 行 `tca8418_hw_init`），否则不上报按键。

### 任务6 红外模块是否可能造成软件层键盘失效
【源码 + 推断】就当前代码，**不会**：红外不碰 I²C_NUM_0、不碰 G8/G9/G11，因此不会造成软件层键盘失效。
【日志】但本项目**确实发生过**软件层键盘失效的先例——根因是电源 HAL（`furi_hal_power`）抢占 I²C_NUM_0，board.h:237-238 留下注释："Without this, furi_hal_power seizes I2C_NUM_0 with the wrong pins and the keyboard's i2c_driver_install fails (dead keys)"，已用 `BQ_I2C_SDA/SCL = UINT16_MAX`（board.h:233-234）禁用修复。另有旁证：`furi_hal_bq27220.c:36` 老电量计 `BQ_I2C_SDA 8` 也用到 G8，但 ADV 板已屏蔽此路径。**这说明软件层键盘失效在本工程有先例，但根因是 I²C_NUM_0 抢占，与红外无关。** 【推断】若历史那次键盘异常是软件层问题，更可能来自这类 I²C 占用，而非红外模块。

### 任务7 区分软件 GPIO 冲突 / 接线错误 / 电气损伤
见第五节。

### 任务8 正确的 ADV 专用 Unit IR 配置
见第七节。

### 任务9 不改代码、不刷机、不连硬件
【源码】本审计全程只对工程目录做 `grep`/`sed`/`git grep` 只读查询；未写文件到工程、未编译、未刷机、未连接设备。唯一写入是本报告（落在 `05_Agent/` 文档区，非代码树）。

---

## 四、能力分级与验证闸门（按工程纪律）

- 本次审计属**静态分析**，能力等级维持 **L1（built-only）**，不因审计而提升。
- 当前中文候选固件：`build_verified=true`、`static_verified=true`、`flash_layout_verified=true`、`flash_verified=false`、`functional_verified=false`。
- 红外/键盘是否正常属 **functional_verified=false**：未经真机操作，不得声称"红外接上没问题"或"键盘一定正常"。
- 审计结论措辞严格区分：源码层"无冲突"≠真机"无异常"。

证据分档标注：【源码】= 本次读取的工程源码/注释；【日志】= 项目内历史注释与文档记录；【推断】= 基于源码的推理；【实测】= 本次审计无任何实测；【尚未验证】= 需真机确认。

---

## 五、三种可能性区分（用户键盘异常的根因排查）

| 可能性 | 机制 | 本审计判断 | 证据等级 |
|---|---|---|---|
| A. 软件 GPIO/I²C 冲突 | 红外代码占用 G8/G9 或抢占 I²C_NUM_0 使 TCA8418 驱动装不上 | **当前工程排除**。红外不碰 I²C/G8/G9；git 全历史无此配置 | 【源码】强证据 |
| B. 接线错误 | 把 Unit IR 四根线插错 Grove 口或排针：红 5V/黑 GND 反接，或黄/白线误搭到键盘 G8/G9/G11 排针，把 I²C 线拉高/拉低 | **最可能**，但无法静态确认 | 【推断】需真机 A/B 验证 |
| C. 电气损伤 | 5V 误接信号脚、GND 反接、短路导致 G8/G9/G11 或 TCA8418 受损 | **不能排除**，无证据 | 【尚未验证】需真机/仪表检测 |

**判断逻辑**：既然软件层（A）已排除，若真机确实出现键盘异常，根因大概率落在 B（接线）——U002 是 4Pin Grove，红 5V/黑 GND 必须对应，黄 TX 接 G2、白 RX 接 G1；一旦把模块插到非 Grove 的排针、或 5V/GND 反接，就可能把 5V 灌入或短接键盘所用的 G8/G9/G11，造成"接上红外后键盘失灵"的表象。C（电气损伤）只有在纠正接线后键盘仍不恢复时才考虑。

---

## 六、真机安全恢复和验证键盘（供主人现场执行，本审计未执行）

**A/B 对照法，按序操作，每步观察：**

1. **完全断电**：机身电源拨 OFF，拔掉 Type-C。
2. **物理断开 Unit IR**：把 U002 模块从 Grove 口拔下（这一步是关键变量隔离）。
3. **仅接 Type-C 供电、不开红外 app，上电**，测试键盘：任意字母键、Fn 组合键、方向键是否都能输入。
   - 若键盘**恢复正常** → 问题在接线/模块（可能性 B）。重新按第七节正确接线再试；若重接后又失灵，即为接线错误坐实。
   - 若键盘**仍异常** → 进入第 4 步。
4. **固件对照验证**：用原始备份 `adv_full_8mb_20261128.bin`（SHA256 `c19c544a9ea3bb338cd20b0e50476a84d19e69dbb2022706da8fe6a410b82ee4`）刷回，上电测键盘。
   - 备份下键盘正常 → 问题在当前中文候选固件（但本审计已证明红外/键盘配置无误，可能性极低，需另行查 I²C 抢占类问题）。
   - 备份下键盘也异常 → 硬件/电气层面（可能性 C），检查 G8/G9/G11 是否受损，必要时检修。
5. **红外功能单独验证**（键盘确认正常后）：按第七节正确接好 U002，进红外 app 做发射/接收测试，同时再测键盘，确认二者不互相影响。

**纪律**：以上任何刷写/断电操作都需主人在场并确认；识别失败立即停止，不换参数反复试；备份仅作对照，覆盖写入前再次确认目标设备。

---

## 七、正确的 ADV 专用 Unit IR 接线与配置

**硬件接线（M5Stack 官方 Unit IR / U002，4Pin Grove）：**

| U002 线色 | 信号 | 接到 ADV Grove | GPIO |
|---|---|---|---|
| 黄 | IR_TX | Grove SDA | **G2** |
| 白 | IR_RX | Grove SCL | **G1** |
| 红 | 5V | Grove 5V | 5V |
| 黑 | GND | Grove GND | GND |

**固件侧配置（当前工程已正确，无需改动）：**
- 外接模块 TX：`IR_GROVE_TX_GPIO = BOARD_PIN_QWIIC_SDA = G2`
- 外接模块 RX：`IR_GROVE_RX_GPIO = BOARD_PIN_QWIIC_SCL = G1`
- 红外走 RMT+GPIO，与键盘 I²C_NUM_0（G8/G9/G11）互不干涉
- 键盘保持 `KB_PIN_SDA=8 / KB_PIN_SCL=9 / KB_PIN_INT=11 / ADDR=0x34 / PORT=I2C_NUM_0`

**注意**：内部红外 RX 与 Grove SCL 共用 G1（源码注释已说明）。若同时用内部接收与外部模块接收，会共用同一 RX 引脚——这是设计取舍，不是键盘冲突，但使用时要清楚。

---

## 八、审计边界与纪律声明

- 本报告结论仅覆盖"当前工程源码 + 当前候选固件配置"。用户背景中"曾接红外后键盘异常"那一历史事件所用的**固件版本未知**，无法审计；若非本工程固件，其结论不适用。标注【尚未验证】。
- 未修改任何代码，未重新编译，未刷机，未连接或上电任何硬件。
- 未改变固件状态：`flash_verified=false`、`functional_verified=false` 保持不变。
- 未触及 30 处未提交改动，未提交 Git。
- 未发现 G8/G9 冲突 ≠ 证明真机无键盘异常；真机验证是唯一闭环手段。