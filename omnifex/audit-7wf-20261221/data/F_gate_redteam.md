# F：门禁 G01–G07 红队审计（2026-12-21，独立审计员 F_gate_redteam，Opus 5）

> 本文由子 agent 撰写，因工具层限制它自己写不进盘，由主会话原样存档。产物在同目录：`rules_matrix.md`、`seeded_defects.csv`、`strict_run/`、`old_vs_new_rules.json`、`unittest_run.log` 及三个脚本。注入实验都在 `scratch/` 的题包副本上做，跑完已删。

## 结论

门禁挡得住手滑，挡不住想让数字归零的人。五条硬结论：

1. **21 个注入缺陷，抓 11 漏 10。** 抓到的全是机械层（未登记数字、页锚错、PDF 串台、短语泄题），漏掉的全是语义层（改标签、加隐藏必过、必过改恒真、失败改 not_run、阈值写进题面、中英数值不一致）。
2. **同一份数据加 `--strict` 就是另一个结论。** 12-21 05:00 用 Skill 写的发布口径重跑全库：**FAIL 239、rc=1、215/227 题挂**。13:47 终审那次 `strict=False` 所以 rc=0。差的是开关不是数据。
3. **12-20 的规则改动在今天同一份数据上净少报 183 条、多报 0 条**（V04 −140、V01 −23 FAIL、P04 −7 FAIL、P08 −5F+2W、P05 −2F+4W）。
4. **门禁自测现在 18/24 挂**，全是"历史缺陷应仍被抓到"的召回金丝雀。这套测试分不清"数据修好了"和"规则改松了"。
5. **门禁对自己的代码零保护**：无哈希锁、无变更审批、改规则不留痕；报告不记被审数据哈希也不记规则版本，事后无法证明某个 rc=0 对应哪一版。

## 证据

### 退出码

`exit_code = 1 if (FAIL>0 or 新增FAIL>0)`，WARN/INFO 完全不进 rc。239 条 strict FAIL 的构成：W4 负样本 217（215 题）、P04 11、P05 6、M02 3、P08 2。注意题库在动（P02 已从 23:23 的 60 条降到 0），方向是变好的，但 strict 仍 239。

`--skip-d06` 实测会让"新增未登记硬卡常量"和"数字直接写进比较式"**一条都不报**（只剩 mtime 过期提醒）——而这正是 Skill 推荐的"快速全库扫描"开关，快照 01–05 全用它。

`--baseline` 只统计新增 FAIL：**把规则从 FAIL 降成 WARN/INFO，在 diff 里和"修好了"完全一样**，都计入 `resolved_fail`。终审那 3,769 条 resolved 分不出哪些是修的。

### 漏掉的 10 条（`seeded_defects.csv` 有逐条原因）

- 把 IPC-2221B 锚定的 0.20 mm 改标 `project_budget` / `engineering_model` / `technical_guard`、理由一句套话、锚点删掉 → 三种全部零发现。T01/T02/T03 只检查**仍标着**标准的条目，改标后没有任何规则回头问"这数原来有出处吗"；T06 只要求 rationale ≥8 字符。
- 新增题面完全不提的必过门槛 → 零发现。两层原因：① `M02` 的 FAIL/INFO 只由键名正则 `_SUBSTANTIVE_LIMIT_RE`（约 60 个词）决定，不命中就 INFO，代码注释写明 `never FAIL in strict`；② `_value_in_clean_doc` 用**四舍五入变体**匹配——注入 `3.771357`（绝不可能在题面里）被判"已披露"，因为语料里有 "3.8"。随机 20 题量化：343 条判"已披露"的必过阈值里 **42 条（12%）公开文档中根本没有精确值**。同一道题 158 条必过阈值里 **78 条（49%）走 `_is_exempt_guard` 直接豁免**。
- 必过改恒真、删判定但常量留元组里、失败返回 `not_run`、题面写出真实阈值、英文题面数值改掉 → 全部零发现。D01 只数 AST 引用次数，元组引用就算"活着"；W1 过暴露是短语黑名单不做值级比对；W1 中英漂移只比 mtime 不比内容。

### 结构盲区

G04/G05 只解析题包 `checks/**.py`。全库 **126/227 题**至少有一个已登记判分 `.py` 从没被 AST 门禁解析过，共 **83 个文件**，含 `tools/taste/**` 39 个（整个品味计分库）、`tools/invariants/**` 9 个、`cad_check_common.py`（4 道 CAD 题共用）。顺带（属 G_taste5 范围）：`cad_check_common.py` 里仍有 `SCORE_FLOOR = 80`、`TASTE_POOL = 20`，正是规则里写"彻底废除"的口径，而它在门禁扫描范围外。

### 文档 vs 代码不符 5 处

- V04 从"strict 升 FAIL"（12-19 字节码可证）改成写死 WARN；
- M02 的 WARN 档被 INFO 取代；
- SKILL 说 M01/M02 覆盖全部 9 种标签，实际 `_is_exempt_guard` 对 4 种标签直接跳过；
- WF4 要求负样本比对 `checker_sha256`，代码里 `checker_sha` 出现 **0 次**，只比 mtime（`touch` 一下即可消警）；
- `python3 -I -B -m unittest` 因 `-I` 直接 `No module named 'tools'`，Skill 里这条命令跑不起来。

### 新套件完全没有对应规则的旧门禁检查（全文检索 0 命中）

镜像页引用 `B7`、原始字节水印/PII `B6`（V05 只核"清单内已知 sha 是否逐题登记"，新混进来的带水印 PDF 查不到）、钢材标准套铝件 `B4B`、FDM 用于金属 `B4C`、静平衡冒充动平衡 `B4E`、器件额定值须本地手册 `B4G/B4H`、`B5` 系列若干。

## 升级建议（按优先级，详见 `rules_matrix.md`）

**P0 让"绿"有意义**：发布门禁固定成一条不可手选开关的脚本（全 gates + `--strict` + `--include-harness` + baseline，禁 `--skip-d06`/`--allow-provisional`/子集），WARN 必须为 0 或逐条有豁免单号；报告自带指纹（题包清单哈希、RELEASED 哈希、全部规则文件 sha256）；`audit_rules/` 进 `GATE_LOCK.json`，改规则必须附"同一份数据上的 findings 差分"（即本次 `old_vs_new_rules.py` 做的事）并逐条判定是修误报还是放宽；严重度抽出成 `RULE_SEVERITY.json`，下调走审批并在报告里单列。

**P1 补召回**：标签迁移必须写 `retagged_from` + 理由 + 复核人，缺一即 FAIL；隐藏必过改成按调用点判而非键名词表，关掉四舍五入匹配，要求显式 `disclosure` 声明；新增三条语义规则（必过分支恒真检测、`not_run` 冒充失败检测、删检查时 TS 必须同步，D01 的"被引用"改成"参与比较/布尔判定"）；题面泄题做值级比对；中英比内容不比 mtime；`collect_checker_py_files` 改成跟着 `RELEASED.json` 的 `checker.files` 走。

**P2 动态证据进门禁**：W4 用判分器闭包哈希替代 mtime；发布门禁要求每题参考解 PASS + 至少一个故障样本 FAIL 的回执（带判分器哈希、镜像 tag）作为 FAIL 级输入；每条必过检查至少一个专属 `fault_*`，缺口报 FAIL。

**P3 流水线形态**：G01–G05 全部前移到建题时单题跑（`--package` 已支持），不合格不进台账；把这 21 个注入缺陷做成 CI 金丝雀，期望矩阵写死在仓库，少抓一条就 rc 非 0，同时把 `TestLiveRegressionRecall` 从"钉在真实题包历史坏状态"改成合成夹具；规则改动差分和发布前分层抽样这两处各插一次独立复核，留回执，不接受口头签收。
