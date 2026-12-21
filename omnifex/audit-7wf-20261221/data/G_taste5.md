# G：Taste 5.0 底座核查（2026-12-20/21，独立审计员 G_taste5，Opus 5）

> 本文由子 agent 撰写，因 harness 限制它自己写不进盘，由主会话原样存档。统计产物在同目录 `results_inventory.json`、`pkg_legacy_scan.json`、`axis_discrimination.json`，脚本在 `scratch/`。

## 结论

1. **"12-20 全量构建了 Taste 5.0 新底座"不成立。** 当天没动过任何 Taste 代码：`tools/taste/`、`taste5/`、`taste5_v2/`、`tools/taste5_lib/` 全部 mtime 停在 12-16/12-17，`engine_fingerprint()` 实测 `7d8fab23…454b42`，与冻结值一致。冻结守住了，但"构建新底座"当天没发生。
2. **落到台账上的分数仍是 Taste 4.0。** 12-20 跑出的 178 份参考解，178/178 `taste_schema="4.0"`，178/178 带 `critical_base 80 / taste_pool 20`，177/178 带 `weights {basic_eng:0.35, special:0.65}`，85/178 `hygiene_multiplier<1.0`。`RELEASED.json` 的 `reference.score` 就是 `legacy_80_20_score`。RULES §2 要"彻底废除"的四样——80+20、人工聚合权重、35/65、卫生乘子——在生产路径上一样没少。
3. **Taste 5.0 是后处理层，不是原生架构。** `score_report_v5()` 第一步调 `rc4_engine.score_report()`，RC4 再读题包 `check.py` 产出的 4.0 行。三层叠加，且只在 Harbor `verify.py` 跑；本机判卷 `tools/judge/judge.py` 零引用。
4. **这层改变分数 <1 分。** v5 bundle 16 个分组，`v5_overall` 与 `rc4` 均值差全在 0.6 分内（51.93→52.34、68.00→68.07、67.54→68.13）。是"把理由说清楚"的修正，不是重新标定。
5. **四层架构实现 2.5/4。**
6. **Taste 5.0 的完整性校验现在是红的**（`verify` 失败，原因已定位）。

底座不扎实集中在"记账口径"和"校验链"，评分哲学本身没问题。

## 1. 数据流（已核实）

```
题包 check.py → tools/taste/taste_rows.py (hook 2026-12-15.1-t4)
    产出 report["taste"]，直接算 taste_pct = M_hygiene × (0.35×Basic_Eng + 0.65×Special)
    并写 critical_base=80 / taste_pool=20 / legacy_80_20_score
  ├─[本机 tools/judge/judge.py] 到此为止，无 v5 → 这就是写进 RELEASED.json 的分数
  └─[Harbor verify.py] → taste5/engine.py RC4 → taste5_v2/v5_engine.py 去权重 → v5_pct
```

- `v5_engine.py:460` `rc4 = rc4_engine.score_report(...)`；`:461-462` 从 `doc["taste"]` 取行。
- `taste5_v2/README.md` 自述"与 RC4 严格并行运行，0 改动既有 RC4 源码、0 改动 `tools/taste/`"。
- `grep "v5\|taste5" tools/judge/judge.py` → 0 命中。
- `build/templates/verify.py:263,431-443` `load_v5_engine()` / `compute_taste5()`。

四层对照（`GATE4_SPEC_V4_REVB.md:115-120`）：

| 层 | 状态 |
|---|---|
| ① must_pass | **真**。178/178 独立块，`independent_of_must_pass: true` |
| ② physical_observations | **真**。178/178 有 `rsi_metrics`，共 3,230 条，中位 16 条/题 |
| ③ saturation & overdesign | **半真**。`retired`/`downgraded` 轴真实生效；**饱和判定是死代码**——全仓无任何一处构造 `MetricSpec(`（测试除外），`score_report_v5` 调 `extract_observations_v5(doc)` 不传 `metric_specs`，`semantics.py:354` 的 `spec` 恒 `None`，`check_saturation()`（`:254`）永不执行 |
| ④ boundary robustness | **半真**。`compare_pair_v5` 有产物；`analyze_scenario_flips`（`semantics.py:693`）**生产路径零调用**，只在 `__init__` 导出和 `test_taste5_lib.py:172` |

## 2. 全库盘点

**记账口径（178 份 12-20 参考解）**：`taste.rule` 原文即 `taste_pct = M_hygiene * (0.35*Basic_Eng + 0.65*Special), M_hygiene = max(0.40, exp(-sum(alpha_i*(1-h_i))))`。卫生乘子 <1.0 的 85/178，最小 0.40，受影响题中位扣 **5.54** 个百分点、最大 **40.48** 个百分点。含 v5 块 **0/178**。`taste_pct` 分布 min 18.66 / 中位 53.93 / max 79.82，无 100% 无 0%。`RELEASED.json` 的 `reference.score` 101 题有值，范围 83.73–95.96（80 分底特征），126 题 null；抽 `02a62b6d` 核对：88.206 = `legacy_80_20_score` = 80 + 8.206。

**五态固定分母：真实在用** — scored 3,768 / task_na 782 / delivery_na 696 / shortfall 1 / tool_error 0。

**薄池：没有** — 每题 `scored` 最小 7、中位 19、最大 43，`≤2` 的 0 个。

**旧逻辑残留（按文件去重；按题统计的 1,754 次是共享文件重复计入的假象）**：非等权内联混合 125 处分布在 76 个 `.py`（其中 **60 个是题包本地**）；`hygiene_multiplier` 18 处（12 处在 `tools/taste/taste_rows.py`）；**题包内联 `finalize_taste` 4 处 / 2 题**（`fw_stm32f7_tvc_hardening/checks/check.py:162,364`、`fw_stm32g4_axxsolder_hardening/checks/check.py:165,389`，违反 RULES §2）；**题包私藏 `taste_rows.py` 副本 0**（这条满足）。12-17 自查 `FULL_TASTE_DEBT_AUDIT_227.json` 记 `s1_inline_finalize_taste_wrappers: 2`，对得上，是已知未修的债。

**`local_weights_v5.json` 是去权重表，不是新权重表** — 核 Gemini 那条说法：架构上成立。99 条规则覆盖 52 题（split 95 / equal 3 / downgrade 1），每条记录被替换的 `legacy_weights`、源 `file:line`、原表达式、复算残差（样例 2.5e-05）。作用是**拆掉**人工权重，不矛盾。它没说的限制：**只在 v5 路径生效**，本机判卷不走，那 60 个题包本地文件的内联权重照常执行。

**品味阈值出处（键路径含 taste/pareto/ramp/ideal/prefer/bonus，共 6,006 条）**：technical_guard 1,778、physics_derivation 1,539、project_budget 1,271、normative_standard 575、vendor_datasheet 291、feasibility_scan 282、upstream_artifact 236、engineering_model 26、task_contract 8。裁量类合计 3,075 条 = **51.2%**；带页锚的仅 14.4%。

## 3. 送分项与区分度（用 2,165 份实跑报告做轴级统计）

5,288 个 `(题,组,项)` 轴，其中 ≥5 次观测的 2,163 个：**恒满分送分轴 74 个 = 3.4%**（如 `fem_indx_kinematic_dock/design/CB05`、`fw_sensorwatch_saml22_slcd_rtc/hygiene/FB07,FB08`）；**恒 0 死轴 35 个 = 1.6%**（如 `joint_buspirate5_shielded_case/design/CB17,PB14,PB16`）。区分度：有 ≥5 份报告的 102 题，`v5_pct` 极差中位 **68.7** 分、最小 8.63，**无一题 <5 分**，不存在退化题。分组均值显示 `v5_design_only` 稳定低于 `v5_overall` 约 8–10 分，design/hygiene 分离实际生效。

覆盖面问题：3,055 份输入只有 2,165 份进 v5 计分，**886 份被隔离**（主因 `unsupported_taste` 826 份 = 27%）、4 份被拒。所谓"全库 v5"实为"已在 4.0 schema 上的那部分"。

## 4. 测试：9 个，8 过 1 挂

挂的是防篡改/确定性重建 `test_cli_score_and_verify_tamper_detection`（`:415`），失败在本该成功的那次，报 `EvidenceError: deterministic rebuild mismatch`。追到底：

- 引擎指纹比对**通过**（stored == live），不是引擎被改。
- 重建比存档少 4 份：`scores.computed` 2,165→2,161，`rejected` 4→8。
- 新增 4 条全是 `[Errno 2] No such file`，正是 **ISS-008 那 4 题**的故障样本：`mech_etkt_embosser_indexer/fault_c5_clamp.json`、`mech_galileo2_planetary_extruder/fault_c3_weak_carrier_pin_deflection.json`、`mech_gokart_bbw_4bar_actuator/fault_c3_weak_lever_pin_bearing_yield.json`、`rf_hackrf_marzipan_frontend/fault_c4.json`。
- 目录实查：这些 `results_matrix/` mtime 是 **12-20 23:13–23:48**（晚于 13:47 签收），`rf_hackrf_marzipan_frontend` 下现在是 `fault_c4_peaking.json`。即 Gemini **此刻在飞的 Wave 1C 改名**打断了 Taste 5.0 唯一的全库复算基线。

结构性问题：`inputs.jsonl` 按路径引用样本，任何改名都会静默打断，且无任何门禁会报出来。测试**未覆盖**：允许倒挂、`tool_error` 不进分母、薄池下限、送分项检测。

## 5. 冻结与一致性（照实记：这块 Gemini 做对了）

指纹与 Skill 记录完全一致；`tools/taste/`、`tools/taste5_lib/`、`taste5/` 在 12-19 之后被改动的文件 **0 个**；Harbor 导出 **454 份 `v5_engine.py` 副本全部字节一致**。

`taste5/`（RC4）**不是死代码**：`v5_engine.py:40` 导入它，每次打分都要先过 RC4，两套是叠加不是替换。

一处旁路值得注意：`verify.py:359 apply_se03_orthogonal_split()` 在引擎**之外**改写 `v5_pct`/`v5_design_pct`，注释写明目的是"keeps `v5_engine.py` untouched (clean engine fingerprint)"。影响最终分数的逻辑有一部分不在指纹覆盖内——不是作弊，但指纹保证范围比字面窄。

## 6. 与 RULES §2 逐条对照

| 要求 | 现状 |
|---|---|
| 废除 80+20 | **未做到**（178/178 带 80/20，台账分数就是它） |
| 废除人工聚合权重 | **分路径**：v5 做到；落账路径 177/178 仍 35/65 |
| 废除 35/65 | **未做到** |
| 废除卫生乘子 | **分路径**：RC4/v5 改成分组并列；落账仍乘 `M_hygiene`，85 题被下拉，最大 40.48 分 |
| 必过未全过品味不清零 | **做到** |
| 允许合理倒挂 | **未验证** |
| 四层架构 | **2.5/4** |
| 无上限 RSI | **做到**（3,230 条） |
| 固定分母五态 | **做到** |
| 禁薄池 | **做到**（最小 7 项） |
| 禁送分项 | **基本做到**（恒满分 3.4%，应逐条看） |
| 禁私藏副本 / 内联 finalize_taste | **副本 0 ✓，内联 2 题 ✗** |
| 优选值可追溯 | **弱**（裁量类 51.2%，带页锚 14.4%） |
| 判分不调 LLM | **做到** |
| 真实产物反审 + 分离度 | **做到**（2,165 份，102 题极差中位 68.7） |
| 独立盲评 | **未做**（有脚手架无产物） |

## 7. 升级建议

**必须（影响分数含义）**：① **把落账口径切到 Taste 5.0** — 唯一真正阻塞项，要么 `judge.py` 也走 `score_report_v5`，要么 `taste_rows.py` 停输出 `critical_base/taste_pool/legacy_80_20_score` 并停用 `M_hygiene`；不切，新题仍按 4.0 计分，RULES §2 等于没生效；切换会动全部 227 题分数，须整批重算留对照。② 修复 v5 基线引用脆弱性（`inputs.jsonl` 按 sha256 寻址），并把 `taste5_v2_update.py verify` 接进门禁（现在红的却无人发现）。③ 清 2 题内联 `finalize_taste` 和 60 个题包本地未被覆盖的内联权重。④ 补饱和层或从 RULES/对外叙述撤下。⑤ `analyze_scenario_flips` 接进去或从四层描述去掉。

**可后做**：74 个恒满分轴 + 35 个恒 0 轴逐条复核；886 份 `unsupported_taste` 的处置（纳入或对外写明覆盖率 71%）；裁量类 51.2% 逐步换成扫描区间或上游先例；盲评平台。

**建题流水线品味环节的硬门禁**（全可机器判定，单题建完即查）：进分母 ≥5 行｜每阈值有 `source_tag` 且裁量类占比 ≤40%｜任一轴在 ≥5 份样本上恒 1.0 或恒 0.0 → WARN 复核｜至少 1 份"单维劣化"降质样本且该轴分数须严格下降｜该题 ≥5 份真实交付的 `v5_pct` 极差 ≥10 分｜结果文件禁出现 `critical_base`/`taste_pool`/`hygiene_multiplier`/`legacy_80_20_score`｜入库即跑 `verify` 且 rc=0。

## 没核实到的

- 12-20 有多少原挂标准/手册的品味值被改成裁量标签（缺 12-20 前 TS 全量快照，建议以 B_tags_anchors 结果为准）。
- `must_pass` 通过 vs 未通过交付在 v5 上的分布、倒挂实际比例（字段形状两次没摸对，未再追预算）。
- 人工读 25 题品味项定义这步没做，改用轴级统计替代；"题面明写要求充品味"这类只能读题面发现，本次未覆盖。
- `taste5/` RC4 内部只抽查了 `engine.py:402-436`，未全文审。

---

## 附：交卷后两条补充（子 agent 后台搜索返回，主会话原样存档）

**1. `finalize_taste` 全目录搜索**（不限 `RELEASED.json` 的 `checker.files`）没有新的题包内联实现。命中的 10 个文件全是非执行文件：8 份 `BUILD_REPORT.md`、2 份 `checks/leak_terms.json`（`joint_opengammakit_sipm_optothermal`、`joint_mynd_acoustic_heatsink`）、1 份 `status.json`。所以"题包内联 `finalize_taste` 4 处 / 2 题"的数字成立且完整，仍只有 `fw_stm32f7_tvc_hardening`、`fw_stm32g4_axxsolder_hardening`（均在 `data/diversity_hard_20261207/`）。出现在 2 份 `leak_terms.json` 里是正确用法——把它列为防泄漏关键词。

taste5 相关目录共 4 个：`data/continuation_20261216/taste5`、`data/continuation_20261217/taste5_v5`、`data/continuation_20261217/taste5_handoff`、本次输出目录。审计覆盖了前两个；`taste5_handoff` 未看，追 12-17 那轮交接可从它入手。

**2. 死代码范围比报告里写的更大。**

- `analyze_scenario_flips`（第四层"工况鲁棒"）**零生产调用**：全仓只有定义处、`__init__.py` 导出、测试、两份文档（`GATE4_SPEC_V4_REVB.md:118`、`taste5_v2/README.md:22`）和 Harbor 模板里的同一份源码副本。
- `check_saturation` 唯一调用点在 `semantics.py:358`（`extract_observations_v5` 内），生产路径拿不到 `MetricSpec`，分支永不执行。
- **新发现**：`evaluate_report_v5` 也不在生产路径上。唯一的非测试调用者是 `data/continuation_20261217/taste5_v5/run_batch1.py:24`（一次性批跑脚本）。生产入口 `taste5_v2/v5_engine.py::score_report_v5` 不调它。于是 `tools/taste5_lib/semantics.py` 那套"7 类指标角色 + 12 类权威出处分级"在实际判卷里没有跑起来——它被打包进 Harbor 每道题的 `tests/root/` 随库分发，但不被调用。

含义：第 ③④ 层"文档里有、实现没接"的范围从 2 个函数扩大到整个 `evaluate_report_v5` 语义层。升级建议第 ④⑤ 条相应改为：要接的是整个 `semantics.py` 评估入口，或者把这部分从对外叙述里撤下来。
