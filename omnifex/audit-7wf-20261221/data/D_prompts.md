# D：WF1 题面 x-for-y 核查（2026-12-21，独立审计员 D_prompts，Opus 5）

> 本文由子 agent 撰写，因工具层限制它自己写不进盘，由主会话原样存档。数据在同目录：`fail_fate_sample.csv`、`m02_info_sample.csv`、`g05_findings_by_snapshot.json`、`trial_invalidating_changes.json`、只读探针 `probe_g05.py`。
>
> 时点：2026-12-21 00:30 前后盘面；审计期间题库仍在被改动。

## (a) 344 条 FAIL 怎么没的——不是靠改题面

101 道报 FAIL 的题里 67 道（175 条、51%）当天根本没动 `task.md`。抽样 90 条逐条在现行盘上复算 AST 作用域／豁免／文档命中：

| 去向 | M01(30) | M02(40) | M03(20) | 合计 |
|---|---:|---:|---:|---:|
| 题面或材料现在写了这个值（真修） | 21 | 11 | — | 32 (36%) |
| **改 source_tag 到 G05 直接跳过的 4 个标签** | 7 | 19 | — | **26 (29%)** |
| 接地 expr 链覆盖 | 2 | 5 | — | 7 (8%) |
| 判分器里不再是必过 | — | 2 | — | 2 |
| M03：作用域或 TS 措辞改了 | — | — | 19 | 19 |
| 条目整条消失 | — | — | 1 | 1 |
| 复算仍报缺口（经查是探针没调 `_is_derivable_from_public_doc`，三条都可推导） | — | 3 | — | 3 |

阈值数值改动 **0/90**。标签流向：24/26 改成 `technical_guard`（`project_budget→` 9、`task_contract→` 7、`physics_derivation→` 5、`feasibility_scan→` 3）。

**豁免通道无校验。** `g05._is_exempt_guard:994` 见到 `technical_guard`/`upstream_artifact`/`normative_standard`/`vendor_datasheet` 直接 `return True`，不看代码怎么用。该管这事的 `G02 T05` 实测：**对这 24 条一条都不报**（16 条连"数值护栏"措辞都不需要，键名表就不匹配 `PHASE_OCP_TEST_A`、`BUS_UVP_INJECT_MV`、`ZERO_TORQUE_MAX_A`、`T0_NOISE_K`、`CONVERTER_EFFICIENCY`）。更糟的是 T05 的抑制词正是 "numerical guard / solver guard / sentinel / parser / 数值护栏"——写理由的人用这套词，同时关掉了检查自己的规则。

**但这 24 条实质上大多站得住**：`.frd` 解析列宽、290 K 噪声参考、99.5 分位去奇异、OCCT 探针偏移、HIL 注入激励（68 A 高于 60 A OCP、180 V 低于 200 V UVP）确实是夹具内部量。问题是门禁一条证据都没要，全是执行者自述。

四标签豁免**不是 12-20 加的**：P0 快照里带这四标签的 G05 findings 只有 7 条且全是 M03（M03 不走该函数），说明豁免当时已存在。12-20 新加的只有 INFO 降级那一处（`g05:1290-1301`）。

## (b) 1,712 条 INFO 里真隐藏必过是少数

130 条分层抽样逐条看调用点：可从材料/题面推导 31%、测量与求解器定义 27%、品味计分参数 14%、普适常数 8%、需人工判 21%（已判完）。真隐藏必过 6 条、弱候选 2 条 → **4.6%–6.2%（Wilson 95% 约 2%–12%），外推 1,712 条约 70–105 条（区间 35–200）**。

Gemini 点名的三条：`VIA_PLANE_MAX_DRILL=0.193`（= 0.80 BGA pitch − 2×0.24 − 0.127，输入都在 `materials/toolchain.md`）和 `usbc_tol_mm=0.5` 不成立；`STANDOFF_R` 成立。

确认的 6 条（x→y→能否推导→改法）：

1. `fw_sfmotion CPU_HZ_MIN=84 MHz`：给 20 kHz FOC／1 Mbit CAN → 硬卡主频 ≥84 MHz；题面全文无 MHz／时钟字样；不可推导；题面加"跑满器件 APB2 上限"或降品味。
2. `fw_stm32f7 T18_TILT_DISARM_MAX_US=1.5 s`：题面只写"迅速"切入安全停机 → 硬卡 ≤1.5 s；不可推导；写明时限。
3. `b336996d Y11_magnet_r=8.1`：TS 自述"0.5 是裁量值，没有独立先例"；扫描定区间或写进题面。
4. `joint_mynd STANDOFF_R=3.5`（+1.0 → 4.5 mm 禁区）：题面只说"用现有 M3 孔"；Ø7.0 凸台是判分器替模型选的；应按交付实际凸台判。
5. `hp_amazinghand SEAT_RING_R=1.6`：出处字段为空。
6. `openvalve STRIKER_Z_MIN_MM=-19.2`：0.20 mm 气隙是判分器选的。

## (c) 题面改动、SWE-Pro、中英

55 道题面 12-20 09:45–10:57 改过，13:47 后无改动；**改前副本一份都没有**（`backups/`、`diffs/`、`/tmp`、Harbor 全扫过，最近的备份是 12-04~12-18 的累计副本），当天改了什么事后无法复核。

**SWE-Pro 未重跑**：最新产物停在 12-18 12:52（`swe-pro-en-audit-2026-12-18.1`），违反 RULES §4。

中英这块是好的：55 道 staged EN 全部同分钟更新、0 落后；227 题 `taste_hints check` rc=0；源包＋staged＋双分支共 645 个 md 里 taste-hints 标记 0 处；导出英文 CJK 0；报出的 32 题数值不一致，人工核了最严重 8 题全是分词误报（`2.5×`/`2.5x`、`95 分位`/`95th-percentile`）。

## (d) 不算干净

三条欠账：

- 没重跑防泄题；
- **30 道中文题面（CJK 28%–68%）没有 `en_instruction_staged/` 条目**，W1 漂移规则结构性盯不住它们，快照 06 的 `W1=0` 不覆盖这 30 道；
- **142/227 道**题面或起点文件 12-20 动过（题面 55 ∪ 材料 60 ∪ workspace 118；保守只算前两项仍有 ≥93 道），按项目规矩这些题的试做成绩都该作废重验——`workspace.json` 那 118 道是否仅清单重算，需内容级对照，而没有改前副本。

## 越界一句（交品味组）

这 1,712 条 INFO 里 271 条（54 题）是品味计分参数，其中 55 条是 `CRITICAL_BASE`；全库 **61/227 道题的现行判分器仍引用 `CRITICAL_BASE`**，注释写"80 底 + 20 品味"，与 Taste 5.0"彻底废除 80+20"冲突。

## 流水线建议（题面环节）

1. 隐藏必过改按调用点判（比较的左侧是不是交付物可测量），废掉 `_SUBSTANTIVE_LIMIT_RE` 键名猜语义——它漏 `DRILL/RADIUS/MASS/ANGLE/CLOCK` 整类；
2. `technical_guard` 豁免必须附可复跑的不变性证明（扫 ±N%、全样本判决不变、脚本与结果落盘、门禁核哈希），否则不许豁免；
3. 标签变更写追加型变更日志（本轮 26 条改标签零留痕，是从快照反推的）；
4. T05 重做，不看措辞只看证据；
5. 改题面强制触发 SWE-Pro ＋ `--strict --baseline` ＋ 该题定档标"待重验"，三缺一不过门；
6. 题面与判分器同等要求改前备份；
7. EN staging 补全 30 道，或把 W1 改成比对源题面与导出英文的实质内容。

## 限制

探针未调 `_is_derivable_from_public_doc`（影响已单独核实排除）；无 12-20 改前副本，M03"真修 vs 改措辞"无法条目级确证；INFO 外推区间较宽；审计期间题库仍在被改动（2 道题 `materials/` 在 13:47 后又变过）。
