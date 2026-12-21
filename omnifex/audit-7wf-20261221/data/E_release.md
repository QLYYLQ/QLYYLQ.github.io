# E：WF6/WF7 发布台账、Phase C 与金丝雀核查（2026-12-21，独立审计员 E_release，Opus 5）

> 本文由子 agent 撰写，因工具层限制它自己写不进盘，由主会话原样存档。数据在同目录：`s3_merged.json`、`release_check_now.json`、`phasec_spotcheck.json`、`export_vs_source_grader_diff.json`、`tier_revalidate_list.txt`、`scan.py.diff`、`s1_union_reports.json`、`s2_ledger_table.json`、`s3_waived_49.json`、`s4_ts_runtime_load.json`。
>
> 只读完成，未碰 Windows/WSL/ENV 975。

## 结论

| 声称 | 核查结果 |
|---|---|
| 178 题参考解实跑 178/178 PASS | **不属实**。8 份 S3 回执合并只有 **177 个不同题**；`mech_osarm_harmonic_drive` 是 **ERROR（WSL rc=2）且从未重跑**；`recamera_usbc_vertical` 任何回执里都没出现。实际 PASS 176 |
| RELEASED.json 227/227 ok | 13:38 当时成立，**此刻 101 ok / 122 drifted / 4 missing**（实跑 `release.py check`，rc=1） |
| 183 题 mode=files 全文件覆盖 | **数字真、含义假**：178 份登记报告里 **177 份的 `checker_files_sha256` 在判分器实际输出中为 0 条**，整张表由登记脚本按当前盘上文件现算现贴 |
| 44 题 entry_only 非漏登 | 技术上非漏登，但 **37/44 的判分文件比所挂参考解更新**，正是 WF6 手册禁止放行的一类；豁免是脚本里硬编码的一句话 |
| Phase C 对齐、scan 0 命中 | **基本属实**（独立扫描结果见下），但**导出冻结在 13:16，68 题源码之后又改过，其中 9 题在 13:47 签收前就已不同步** |
| WSL 两题金丝雀通过 | **跑了，但不是手册要的金丝雀**：两次都是未改动起始工作区（`reason: "no deliverable was changed"`，`reward 0`），无 agent、无超时回放 |
| 没推 HF | **属实**，HF 缓存 ref 最后写入 12-17，12-20 零活动 |

核心问题不在"哪题没跑"，而在**登记脚本把 `release.py` 的四道前提喂了过去**。

## 关键证据

1. **哈希是贴上去的**。`wf6_register_released_20261220.py:160-190` 在调 `release.py add` 前改写报告：贴当前 `checker_sha256`、合成整张 `checker_files_sha256`、`passed: None → True`、重写 `checks[].status`。实测 **99 题的原始 reference.json 根本没有任何判分器 sha 字段**（按 `release.py:789` 应当被拒）；**9 题 passed 由 None 改成 True**（`fem_indx_kinematic_dock`、`qzsi_350v…`、`rf_hackrf_pro…` 等）。`hp_pwrman_bus_sag` 的文件哈希表 0→282 条。
2. **ERROR 混进 PASS**。`mech_osarm` 走 fresh 分支的判据只是 `results_20261220/reference.json` 文件存在（12:18 落盘），不看跑没跑通。
3. **14 题改了 .py 或 TS 却从未跑过**：corne_trs、epaper_logger_213_18650、fem_ssg48、fw_pwrman_card_bringup2、hp_haasoscope_relay、hp_moteus_c1_r11、hp_oddball、hp_openhand_v3、joint_buspirate5、joint_leafnode、joint_tympan、mech_opentorque、racer_tcs3472、recamera。
4. **4 题负样本被删**（`release.py check` 报 missing）：mech_etkt、mech_galileo2、mech_gokart、rf_hackrf_marzipan，缺 `results_matrix/fault_*.json` 与 `samples/fault_*/`。正是 ISS-008 那 4 题——证明硬门有效的负样本现在不在盘上。
5. **Phase C 独立扫描结果是干净的**：两分支 227×2 份 `workspace.tar.gz` 解包，0 个 TS/SCORING/参考解/判分器泄漏（4 个 `check.py` 命中是上游仓库自带文件）；`instruction.md` 0 汉字、0 taste-hints；`task.toml` 227×2 全是 6 CPU/18432 MB/21600 s。但它自己 scan 汇总里 `pdfs_unextracted=14`（每分支 14 份 PDF 取不出文本＝没扫）未计入 hits。
6. **金丝雀**：`verify.py:711` `reward = 1 if passed and changed else 0`，两条记录 reward 0。Canary A 的 python/git/.fonts/tool_calls_failed、Canary B 的 15 分钟超时、`opencode.db<50 MB`、PNG 斜率——**全部没跑**。后台搜索也没找到生成 `WF7_HARBOR_CANARY_20261220.json` 的脚本，说明金丝雀是一次性命令跑的，不可复查。g07 与 12-19 字节码比函数集合完全一致，没有放宽；哈希锁是被 `wf6_phasec_scrubbed_sync.py` 重算成新产物值（对齐现状，非改门禁）。`v5_engine.engine_fingerprint()` 实测等于冻结值；`tools/taste/` 最新 mtime 12-09，冻结成立。
7. **定档失效 210 题**（hard 51 / mid 129 / easy 30，清单在 `tier_revalidate_list.txt`）。`tasks_meta.json` 停在 12-19 13:36，12-20 无任何 regrade/rejudge 产物。

主会话 A_rules 的"17 题漂移"口径偏窄（只比 `checker.files`），完整口径是 126 题。

## 下一批流水线的硬约束（登记发布这一环）

1. 参考解哈希必须由判分器自己写入；登记工具只读不写，任何改写报告的中间脚本禁止；缺 `checker_files_sha256` 即登记失败。
2. 登记凭 `run_id` 回执（退出码、耗时、镜像 digest、判分器哈希），不凭文件存在；verdict≠PASS 直接拒。
3. 豁免不能自签：一题一条外部审批（谁/何时/理由/到期），`checker_newer_than_result` 为真时禁止任何豁免。
4. 确认书一题一条、带人工签名，不接受脚本自动生成的全库通用确认书。
5. 动态证据进 rc：参考解 PASS + 受影响负样本 FAIL 齐全才可登记；负样本缺失应是硬失败。
6. 导出记录判分器闭包哈希，源码再改即自动标记过期、禁止发版。
7. 判分器或题面一变，定档自动置"待重验"并持久标记（本次 210 题）。
8. 金丝雀必须真 agent 跑；空交付 collect+verify 只能叫冒烟。

另记一句（超出本次范围）：`task.toml` 对外带 `reference_score`（如 88.206）和 `step_budget_reference`，参考解分数随题分发，是否外露建议定一下。
