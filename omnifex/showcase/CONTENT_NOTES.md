# content.json 事实源说明

生成时间 2026-12-12；2026-12-13 合并 `assets/papers.json`、两份案例档案和 `RENDERS.md`，改动见 2.3–2.5、3、9 节。本文件是 `assets/content.json` 与 `assets/content.js` 的唯一说明；页面 agent 引用的每个数字都应能在 `content.sources` 里找到对应文件。

生成方式：`content.json` 由一个临时 Python 脚本从盘上文件读出数值后拼装（脚本不进仓库）；生成后另跑一段校验，把 130 / 22·79·28·1 / 40·34·31·17·8 / 1,568 / 833 / 54.85 / 48.17 / 46.21 / 30.96 / 20.86 / 14.2 / 29 / 7·38 / 4·10·2·7·1·15·0·6 / 66.3·40.7·1.00·0.68 等逐项与源文件比对，全部一致。taxonomy 的每域子类计数是从 `taxonomy.json#per_task` 现算的，不是抄汇总。

## 1. 必须知道的统计口径

### 1.1 在册题与 `release.py check`

- `status.json`（12-11 快照）写 **130 道在册，check = 127 ok / 3 drifted / 0 missing（exit 1）**，并说明三道 drifted 是 12-11 早上为 429 补跑改过题包、还没走完重新登记。
- `~/.gemini/memories/omnifex/progress-and-backlog-20261210.md` 写 12-10 时 **130/130 ok、0 drifted**。
- 两者差一天，不矛盾但会互相打脸。本页取 **status.json 的 127/3/0**（更晚、带 reason），并在 hero 的 note 里写明。
- 三道 drifted：`fw_openwheel_9slot_hall`、`openframe_ll65_thermal_eccentric_lens_layer`、`rf_macbeth_timiq_2856ghz_iq`。

### 1.2 tier（hard 22 / mid 79 / easy 28 / 待定 1）

- 这是 **Harbor 导出元数据** `tasks_meta.json` 的 tier，和 RELEASED 的 130 个 id 完全对齐。
- 它不是 12-10 Sonnet 定档结果：定档只覆盖 40 道 Neon 已过题，结果是 easy 7 / mid 31 / 待裁 2。`fem_ssg48_adaptive_gripper`、`fw_vcu_stm32_hvinterlock` 在 Harbor 里记 mid，但 Sonnet 定档是待裁。
- 页面写“hard 22”时必须同时写“Harbor 导出标签”，不能写成“实测 hard 22”。

### 1.3 领域（PCB 40 / CAD 34 / Joint 31 / FW 17 / SPICE-RF 8）

- 用 `status.json#released.by_domain_coarse`，即 Harbor 原始标签的粗分：Joint = joint(14) + 全部多域组合(17)；SPICE/RF = spice(6) + rf(2)。
- `taxonomy.json#summary.l1_counts` 的 130 条独立重算与这五个数一致。

### 1.4 必过 / 品味行数

- 必过 1,568 行、778 个不同检查名；品味 833 行（其中 special 759）；通用品味项定义 45 个。取自 `status.json#taste_35.pool`，与 `tools/taste/count_checks.py` 的口径一致。
- “1,568”是**行数**，不是 1,568 个不同检查；页面别写成“1,568 种检查”。

### 1.4b 卫生乘子里的 alpha

30 项卫生项不是一律 0.35。按 `taste_rows.py` 的集合：`HYGIENE_CRITICAL_ITEMS` = PB04、PB06、CB06、FB01、FB06、FB07、FB08、FB09 用 0.35；`HYGIENE_COSMETIC_ITEMS` 只有 PB05 用 0.12；其余 21 项用 0.22。PB07/PB09/PB13/PB17 看起来像“硬规则”，但代码里不在 critical 集合，按 0.22 算——`content.taste35.hygiene` 已按代码取值，别按直觉改。

### 1.5 Taste 3.5 五组分离

| 组 | n | 均值 | 出处 |
|---|---:|---:|---|
| 参考解 130 题 | 130 | 54.85 | `summary_130_t35.json` |
| Sonnet PASS | 4 | 48.17 | 同上 |
| Neon PASS | 3 | 46.21 | 同上 |
| 朴素自动布线 | 18 | 30.96 | 同上 |
| Sonnet FAIL | 26 | 20.86 | 同上 |

- 这五组的题组**不同**（前一组是 130 题全库，后四组是各自子集）。只能当方向性分离，不能做“同题配对差”讲。
- 参考解在 Taste 3.0 之前是 73.31（n=119），Taste 3.5 是 54.85；这是**判分器变严**，不是设计变差。

### 1.6 Rollout（40 道，Sonnet 7/38）

- 12-10 首发口径 6/35 = 17.1%，12-11 修判据与复判后 7/38 = 18.4%。本页用后者，前者只在 `rollouts.pass_note` 里留档。
- 40 道**全部是 Neon 已过题**，选择偏差极大；不能当 130 题通过率。
- 定档批判分器是 `omnifex-judge:20261204`（早于 Taste 3.0 / 3.5）；模型成绩没有在 3.5 下重判。
- Neon 与 Sonnet 的配对 21 题：品味 66.3 vs 40.7，必过 1.00 vs 0.68。必过 1.00 是定义使然（Neon 过的题按定义全过），不是测得的能力差。

### 1.7 RSI

- 覆盖 130/130，均值 14.2 项/题，最高 29。`status.json#rsi` 与 `summary_130_t35.json` 一致。
- RSI 是**遥测**，不是额外加分；页面别把它写成“每题 14 分”。

## 2. 案例选择

### 2.1 灵巧手：`relay_hackberry_layer2b`

选它的理由（逐条核过）：

1. 有真实 rollout：Opus 12-06 带桌面 125 次调用、约 140 分钟，必过 9/13；Neon 12-10 150.1 分钟撞上限、没交 poses.json，1/13。两条独立证据。
2. 有参考解：13 项必过全过，旧口径 95.4923；Taste 3.5 下 54.2627。
3. 有可渲染几何：`hackberry_hand_iso.png`、`hackberry_hand_opus_delivery_iso.png`、`hackberry_gt_vs_base.png`、`relay_hackberry_neon_vs_reference.png`。
4. 有承重/结构类品味项：S1 压紧力比、S2 张开力矩上限、S3 断指残余力矩、S5 堵转安全余量、S6 质量与零件数，每条都能追到 `THRESHOLD_SOURCES.json`。
5. 失败可被外行看懂：挡一根手指时另两根压不匀、断一根绳后另两根没劲。

被否掉的候选：

- `epaper_logger_213_18650`（Joint, mid）：真实 Sonnet rollout + 参考解，但**包内 0 张图**；留作 mid 案例。
- `qzsi_350v_60a_9cap_creepage_shootthrough`、`quiver_14s_hotswap_pdu`、`flexgrid_matrix_afe_power`：真实 rollout，但都是 PCB 专项，没有“承重/结构类”品味项；且 V4 PPT 里 PCB 案例已经偏多。
- `fem_quiver_lower_chassis`：有真实 FEA 数值和 Opus 样本，但没有灵巧手那样“一张图讲完”的形状；可作为第二 CAD 案例的备选。
- `fem_sidloc_thermal_knife_bracket`：5/6、CNC 壁厚失败，亮点是“必过挂一项，六个品味项被耦合门控清零”，适合讲判分器耦合，不适合当主案例。
- `mech_cycloidal_dualstage_drive`、`obi_shielded_multiboard_panel_respec`：untiered（未定档 / 未登记），按“案例必须已定档”的标准排除。
- `joint_ligra_cob_optics_thermal`、`joint_pifinder_optics_baffle`：都是 hard，但只有 Neon 一条证据，没有 Opus/Sonnet 定档，且未登记进 RELEASED。pifinder 12-13 收为案例（2.3），证据限制照旧。
- `hp_pwrman_bus_sag`（固件，hard）：两次 Opus 0 分、故事清楚（“编译过不等于板子在量电压”），但没有几何与承重，不适合“灵巧手”这一页；12-13 收为固件案例（2.3）。

### 2.2 mid：`epaper_logger_213_18650`

- 真实 Sonnet 5.5 一次试做：30.9 分钟、81 次工具调用、78 次模型请求、15.3 万输出 token、17 次验证调用；必过 15/16，品味 86.67（基础 94.44 / 专项 83.33，取自 result report；rollout.json 的 per_task 把基础记作 94.5，是四舍五入）。
- 参考解：`pass`、92.6076 分、Taste 3.5 品味 63.0378（专项 60.79）；RISET 820 Ω / RILIM 1.2 kΩ、装屏腔 1.2 mm、压边 0.8 mm、窗口误差 0.10 mm。注意别把模型的 806 Ω / 1.21 kΩ 当成参考解的值——那是 Sonnet 交付的，两者都对，但不是同一个设计。
- 唯一挂 M09：窗口左边界 7.275 mm 落进有效区 5.8 mm，遮 1.475 mm、切进 31.6456 mm³。
- 12-13 已补两张图（起点 vs 参考解、窗口尺寸图），见 2.4；仍没有“参考解 vs 模型交付”的图，因为 Sonnet 的交付文件没留档。
- 没有模型交卷自述，`quotes` 留空，不编。

### 2.3 新案例：`joint_pifinder_optics_baffle` 与 `hp_pwrman_bus_sag`

- 12-13 从 `assets/case-pifinder.json`、`assets/case-pwrman.json` 原样并入 `cases.pifinder` / `cases.pwrman`。只做三处改动：顶层键按 `cases.dexterous` 的顺序补齐 `render_note`；`render[].file` 去掉 `omnifex/showcase/` 前缀，统一成相对 showcase 的 `assets/img/cases/…`；缩略图从 `render` 移出，改登记到 `cases.list[].thumb`。
- 题包：`data/new_tasks_20261210/joint_pifinder_optics_baffle`（hard，光学/热/装配）、`data/hard_tasks_20261128/hp_pwrman_bus_sag`（hard，固件/电源）。
- 证据强度不一样，页面写 tier 时要带原来的限定：pifinder 只有 Neon XHigh 一次 4/6，不是双模型定档，题包也不在 `RELEASED.json` 里（`open_questions` 第 1、2 条）；pwrman 有两次 Opus 0 分，但 Sonnet 那一半在盘上找不到运行记录（`open_questions` 第 1 条）。
- 嵌套形状没有统一：dexterous/mid 的 `starting_state`、`brief`、`verdict` 是字符串，`measured` 是按检查编号索引的字典；pifinder/pwrman 这四项是对象（`starting_state{summary,present,missing,evidence}`、`brief{goal,deliverables}`、`measured{summary,readings,render}`、`verdict{pass,must_pass,taste,note}`），`constraints` 的键是 `text/kind/source`。顶层 18 个键相同，页面模板不能假定子字段同构；要统一得先决定用哪套，本次没有改档案原文。
- pwrman 的两套计分口径（11-30 的 80+20、参考解 100 分；Taste 3.5、参考解 88.744）保留在它自己的 `open_questions` 里；content 用 Taste 3.5。

### 2.4 四个案例的 `render`

- 统一成 `{file, caption, kind}` 的对象数组，`file` 相对 `omnifex/showcase/`。dexterous 3 张、mid 2 张、pifinder 2 张、pwrman 2 张，全部在 `assets/img/cases/` 下实有（脚本逐条 `os.path.isfile` 过）。
- 图注照 `RENDERS.md`，没有新增数字。dexterous 的 01 用 JPEG q85 副本 `hackberry-01-ref-vs-opus.jpg`（269 KB）；原 PNG 1600×1300、921 KB 仍在盘上。
- dexterous 原来的 4 个名字（`hackberry_hand_iso.png`、`hackberry_hand_opus_delivery_iso.png`、`hackberry_gt_vs_base.png`、`relay_hackberry_neon_vs_reference.png`）是源文件原名，`assets/img/cases/` 下没有，已换掉；`assets/img/MANIFEST.md` 的“命名对照”一节记录这次替换。
- mid 以前 `render` 为空，现在补 2 张。01 是“起点 V1 vs 参考解 V2”，不是“参考解 vs 模型交付”——Sonnet 的交付文件没留档（ENV 975 容器已销毁，盘上只剩 `report.json`），`render_note` 写明。
- pifinder 的 `render` 原本把缩略图算作第 3 张，已移出；pwrman 的 `measured.render` 原本是文件名数组，已换成与 `render` 相同的两个对象。

### 2.5 `cases.list`（首页四张卡片）

- 四条，顺序与缩略图一致：dexterous、mid、pifinder、pwrman。字段 `id / title / tier / one_liner / thumb / href / metric`。
- `metric` 取 `render/c5_thumbs.py` 印在卡片上的那个关键数字（压紧力比 3.27×、窗口切进有效区 1.475 mm、外壁 0.885 mm、ADC 读数 0 次），不是另算的。缩略图上印的短标题与 kicker 也由 `c5_thumbs.py` 固定，不在 content 里。
- `href`：dexterous → `case-dexterous.html`、mid → `case-mid.html`（都在本目录）；pwrman → `../cases/pwrman-bus-sag.html`（案例库已有这一页，但口径不同：那份按 80+20 写参考解 100 分）；pifinder 没有详情页，`href` 留 `null`，页面不要造链接。

## 3. 论文对照（`papers`，25 条）

- 12-13 换源：原 31 条从 PPT v4 第 21 页抄来，只有 PCB-Bench 有 venue 与年份；现改为 `assets/papers.json` 的 25 条，逐条在公开页面（会议页、arXiv、DOI、出版社页）核对，拿不准的字段为 `null`。`content.papers` 与 `papers.json#papers` 逐字相同。
- 字段：`name / venue / year / domain / task_source / artifact / verification / scale_n / unit / physical_constraints / open_source / url / note / marks`，另带 `pre_swe_score`（`marks` 五项之和，0–5，越大越“前 SWE”）。旧版的 `scale`（字符串）和 `source`（PPT 行号）不再使用；25 条 `url` 全部非空。
- 分布（`papers.json#ratios`，n=25）：`static_answer` 0.56、`toy_scale` 0.28、`no_native_artifact` 0.16、`no_physical` 0.56、`no_taste` 0.60，`mean_score` 2.16。只看硬件的 22 条是 0.6364 / 0.3182 / 0.1818 / 0.50 / 0.6818，2.32；按年份 2021–2024 的 7 条 3.29、2025 的 2 条 3.00、2026 的 13 条 1.69。
- 三块按 `papers.json` 原样写进 `gap`：`gap.criteria`（五条判据原文）、`gap.ratios`（上面五组）、`gap.synthesis`（8 条归纳）。`gap.intro` 与 `gap.points` 已重写为新名单，不再点 PCBnet、PCBSchemaGen、HWE-HDL、Cua-Bench 等旧条目。`gap.headline` 从“局部耦合修改”改成“跨 PCB 与外壳的耦合修改”：PCBInnoBench 已经在 KiCad 工程内部跨文件改，旧措辞会被它顶掉；跨工件这一层才是空的（`synthesis[2]`）。
- **两处单源，页面引用时要带限定：**
  1. `PCBInnoBench`（第 5 条，NeurIPS 2026）只在 NeurIPS 2026 论文列表见到，没找到 arXiv 或代码仓库；372 个工程、22.0% / 7.3% Pass@1 都出自那一页。
  2. 预印本状态只有 arXiv 一处的四条：`PCB-QA`（2606.23704）、`HWE-Bench`（2603.18102）、`EmbedGym`（2611.21845）、`CADAgentBench`（2612.06015）。`venue` 写“arXiv（预印本）”，没有会议录用信息，不能写成已发表。
- 其他口径：`VeriGen` arXiv 版 156 题、TODAES 期刊版 181 题，取 181；`RTLLM` 取 GitHub 当前 29 个设计；`CVDP` 的 7,971 行是多模式展开，不当题数；`JoinABLe` 的 8,251 是 Fusion 360 Gallery 的装配子集，不是新数据。
- 旧名单里不在本次 25 条的（PCBnet、CIRCUIT、SchGen、pcbGPT、CircuitLM、EEBench、EDA Bench、IoTGen、OmniLayout/OmniRouting、ALE、HWE-HDL、OriGent、Cua-Bench KiCad、CADWorld、Seldon、CADEngBench、CADTests、FunCADBench、ASSEMBENCH、MUSE、EmbedBench、IoT-SkillsBench、Embedded Arena、AnalogCoder、ParaEval）这次没有逐条核对，不进 `papers`；页面若继续引用，需要另找公开页面补核。

## 4. 背书（`endorsement`）

- 读取 `https://yangmenglinsite.github.io/publications/` 成功。页面上 PCB-Bench 条目为：
  “PCB-Bench: Benchmarking LLMs for Printed Circuit Board Placement and Routing”，作者 Jindong Li、Lianrong Chen、Bin Yang、Jiadong Zhu、Ying Wang、Yuzhe Ma、Menglin Yang*，ICLR 2026。
- **页面没有印任何单位**（没有大学、实验室、公司）。所以 `institutions` 留空数组，`affiliation` 留 `null`，没有推测。
- 页面上没有任何“为 Omnifex 背书”的表述；`caveat` 明确写：本页不据此声称对方已公开表态支持；对外材料如要写指导/背书关系，需另行取得确认。
- 通讯作者标记（`*`）是页面自己的说明，不是我们推断的。

## 5. 目标与节拍

- `target: 300` 有出处：`docs/linux_image_spec_20261126.md` 第 53 行“题目约 150 到 300 道”。300 取上界，`target_note` 写明这是计划。
- `rate_per_day: null`。**“80 题/日”在 `data/deck*`、`docs/`、`~/.gemini/memories/omnifex/`、`~/.codex/memories/omnifex/` 里都查不到**（用了 `grep` 搜“80 题/日”“每天 80”“题/日”“节拍”“吞吐”等）。标 `unverified`；页面文案只能写“目标节拍（未核实）”，不能写成事实。
- 下一批（`data/new_tasks_20261210`）：39 道已建、26 道 gate3 待 gate4、11 道 gate5 sealed、1 道 verified、1 道 gate3 未完成；批次目标 90。取自 `status.json#next_batch_20261210`。

## 6. 数字冲突与处理

| 冲突 | 两个数 | 处理 |
|---|---|---|
| release check | 130 ok（12-10 记忆）vs 127 ok / 3 drifted（12-11 status） | 用 12-11，note 写明 |
| 定档批通过率 | 6/35 = 17.1%（12-10 发布）vs 7/38 = 18.4%（12-11） | 用 7/38，另一套留在 note |
| Neon-hard 数 | 19（status.json 12-11）/ 29（12-12 盘上 + 看板）/ 34（12-12 23:37 实时看板） | 本页**不引用** Neon-hard 总数；只在 mid 案例里用单题数据 |
| Hackberry 参考解品味 | 77.4616（旧 80+20 口径）/ 54.2627（Taste 3.5） | 用 3.5 的口径，旧值放 reference_solution 里区分 |
| Hackberry Opus 品味 | 59.13%（taste_rows 2026-12-03.4） | 照实标“旧口径”，不当 3.5 |
| 案例数 | 45（status.json#cases.published，12-11）vs 站点 11-18 记录 24 | 用 45 并标 source；页面若与站点实际条数不符，以站点目录为准再改 |
| 论文条数 | 31（PPT 第 21 页抄录）vs 25（12-13 网上核对） | 用 25；31 只作历史口径，见第 3 节 |
| pifinder 参考解品味 | 53.2589%（判决用 `locked_judge_v2/reference`）vs 53.1199%（12-10 样本矩阵） | 案例与图统一用 53.2589%，案例 `open_questions` 已记 |
| pwrman 参考解分 | 100（11-30 的 80+20）vs 88.744（Taste 3.5） | content 用 3.5；旧口径留在案例 `open_questions` |

## 7. 留空的原因

- `papers[].open_source`：HWE-Bench、PCB-QA、PCBInnoBench、Long-Horizon Analog、CADAgentBench、EmbedAgent、EmbedGym 七条没找到公开代码仓，记 `null`；`null` 不等于“闭源”。
- `endorsement.institutions`：出版物页不印单位。
- `scale.rate_per_day`：无出处。
- `cases.mid.rollout.quotes`：盘上没有交卷自述。
- `cases.pifinder` / `cases.pwrman` 的 `open_questions` 里那几条（定档证据不全、status 与台账矛盾、单源）没有写进正文数字，只作限定。
- `cases.mid.render` 的“起点 vs 参考解”缺口无法用现有素材补：Sonnet 的交付文件没留档，`render_note` 写明。
- `cases.list[].href` 的 pifinder 为 `null`：没有详情页，不造链接。
- `cases.dexterous.measured` 里没有 C4 的“34 个零件碰撞”：`neon_rollout.md` 自己注明这个数字不是判分器字段、盘上没有逐零件台账，只能当提示，所以不放进 measured。

## 8. 页面 agent 的引用规则

1. 只用 `content.json` 里的数；要新数先回到 `sources` 指的文件。
2. 凡是 `null` 的字段，页面不显示或显示“未核实”，不要用同类数字顶替。
3. `hero` 的四个数可以直接用；`rollouts.pass` 必须同时带 `caveat`。
4. tier 与 domain 必须带“Harbor 导出标签”的限定；必过 1,568 必须写“行”。
5. 案例图只用 `cases.*.render[].file` 列出的文件（相对 `omnifex/showcase/`），`caption` 与 `kind` 照抄；没有图就不要配图，不要拿别的题的渲染充数。
6. 首页卡片只读 `cases.list`；`href` 为 `null` 的卡片不要造链接。`title` 是完整标题，缩略图上印的短标题不在 content 里。
7. 论文只用 `papers` 的 25 条；`PCBInnoBench` 与四条预印本要带第 3 节的单源限定，`open_source: null` 不要写成闭源。

## 9. 生成后自检

### 9.1 12-12 首版

- 结构：14 个顶层键与任务给定的结构一一对应；cases.dexterous 与 cases.mid 含全部必填子键（task_id、title、domain、tier、one_liner、starting_state、brief、constraints、reference_solution、taste_items、rollout、measured、verdict、render、open_questions），rollout 含 model / steps / minutes / outcome / quotes。
- 数值：用一段脚本把 hero、tiers、domains、五组分离、配对、RSI、下一批等与源文件逐项比对，全部一致；domains 的每个子类计数与 hard 数由 `taxonomy.json#per_task` 现算复核。
- 出处：141 条 source/evidence 逐条拆成路径后做 `os.path.exists`，最终 0 条不存在。案例内的 `task.md`、`checks/…`、`report.json`、`THRESHOLD_SOURCES.json` 等已展开成项目相对全路径，不再依赖上下文；同时保留 `package_path` 方便回看整个题包。
- 一致：`content.js` 用 `window.OMNIFEX = ` 包同一个对象，解析后与 `content.json` 深度相等。
- 计数：站点 `omnifex/cases/data/` 下实有 45 个 json，与 `status.json#cases.published` 一致（CLAUDE.md 里 11-18 的 24 是旧值）。
- 未引用：Neon-hard 总数（19 / 29 / 34 三个口径）没有进 content，只用了单题数据；实时看板 `docs/v3_factory_dashboard_20261210.html` 会随 cron 变动，没有从中取数。

### 9.2 12-13 合并（papers / 两个案例 / render）

合并脚本临时放在 `/tmp`，不进仓库。校验结果：

- 论文：`content.papers` 与 `assets/papers.json#papers` 深度相等；`gap.criteria / ratios / synthesis` 与同名字段深度相等。25 条 `url` 全部非空，14 个兼容字段齐全，`marks` 五项和 `pre_swe_score` 逐条相符。
- 结构：`cases` 下四个案例的顶层 18 个键与 `cases.dexterous` 逐一相同（顺序也相同）；`render[]` 每条只有 `file / caption / kind`。dexterous 3 张、mid 2 张、pifinder 2 张、pwrman 2 张。
- 文件：9 条 `render[].file`（pifinder/pwrman 的 `measured.render` 就是其中同样 4 个文件）、4 张 `cases.list[].thumb`、`hero.image.file`，全部 `os.path.isfile` 通过（相对 `omnifex/showcase/`）。
- 档案：pifinder / pwrman 的 `starting_state`、`brief`、`constraints`、`reference_solution`、`taste_items`、`rollout`、`measured.summary`、`measured.readings`、`verdict`、`open_questions` 与 `assets/case-*.json` 逐字相同；只改了 `render`、`render_note` 和 `measured.render` 的文件前缀。
- 链接：dexterous、mid 的 `href` 是本目录文件；pwrman 的 `../cases/pwrman-bus-sag.html` 在盘上；pifinder 为 `null`。
- hero：新增 `hero.image`（`file / alt / caption / source`），`file` = `assets/img/hero-hand-16x9.jpg`，`alt` 照 `index.html` 现有的那句，出处按 `MANIFEST.md`。原来的 `hero` 只有 `headline / sub / numbers`，没有旧图字段要兼容。
- 一致：`content.js` 与 `content.json` 深度相等。`meta.description` 仍写“数据截至 2026-12-11”——核心统计确实是 12-11 快照，论文子集是 12-13，没有改这个全局日期。

### 9.3 还没改的页面（12-13 已知）

- `index.html` 写死“31 条相关工作”与旧 `gap.headline`（`section-meta`、`lead` 和来源表三处）；`novelty.html` 全页按 31 条组织（meta description、hero lead、`section-meta`、lead、表注、cite 共 7 处），还引用 PCBSchemaGen 的 227/62 冲突；`NOTES.md` 的 novelty 一节同样写 31 条。这些页面不读 content.js，要按新的 25 条重生成。
- `NOTES.md` 写“17 条 `verification` 为 null”，是旧 31 条的口径；新 25 条每条的 `verification` 都有文本。
- `case-dexterous.html` 已用 `assets/img/cases/hackberry-01/02/03`，与 content 的 3 张一致，只有 01 是 PNG 而 content 用 JPG 副本（同图）；`case-mid.html` 页脚写 `cases.mid`，字段没变，但 `render` 从空变 2 张，页面若加图用 2.4 的两个文件。
- 首页若按 `cases.list` 出四张卡，`pwrman` 会跳到案例库的旧页（80+20 口径），文案不要把两套分数混用。
