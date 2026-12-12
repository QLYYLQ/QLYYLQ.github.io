# 对照表的口径、冲突与存疑

对应 `PAPERS.md` 与 `assets/papers.json`，检索日期 2026-12-13。

## 1. 怎么核的

- 每条先搜名称，再打开至少两个独立页面核对：会议/期刊页（ICLR、NeurIPS、ICCAD、ASP-DAC、ICSE、ACM DL、MDPI、CVF）+ arXiv/DOI/官方代码仓。只有一处来源的条目在下面单独列出。
- 论文里的数字以摘要和 landing page 为准；正文里的细分再准也不采用，除非页面上能直接读到。
- 明确区分"题数"和"样本/行数"：CVDP 783 题 vs 数据集约 7,971 行；PCB-Bench 4,370 项里大部分是问答项；ChipBench 265 是把 44+89+132 相加。
- 没有用本机 `research/` 或 `data/` 的任何内容。凡是记忆里的 arXiv 号都重新查过一遍——例如 2503.01743 实际是 Phi-4-Mini 的技术报告，不是 CVDP；CVDP 是 2506.14074。

## 2. 数字口径的冲突与取舍

| 条目 | 冲突 | 本表取法 |
|---|---|---|
| CVDP | 论文写 783 题；HF 数据集约 7,971 行 | 取 783（论文口径），行数是同一批题的多模式展开 |
| VeriGen | arXiv 版评测集 156 题；ACM 期刊版 Problem Set II 181 题 | 取 181，venue 记 TODAES 2024 |
| RTLLM | 论文摘要不写设计数；GitHub 当前快照 29 | 取 29，注明是当前快照，ASP-DAC 原版可能更少 |
| MLE-bench | 早期摘要写 71 个竞赛，正式版 75 | 取 75 |
| PCB-Bench | ICLR 页面写 "roughly 4,370 items plus 170+ projects" | 取 4,370 当约数，不写成精确题数 |
| JoinABLe | 摘要不给装配数；8,251 来自它用的 Fusion 360 Gallery 装配子集 | 取 8,251，单位记"装配" |
| Text2CAD | 摘要作者 6 人，PDF 链接文本写 "and 4 other authors" | 按 6 人记，不影响表内字段 |
| Fusion 360 Gallery | 8,625 是 reconstrucion 序列；装配子集是另一批 8,251 | 主数记 8,625，装配数写进 unit |

## 3. 单源条目

- **PCBInnoBench**：只有 NeurIPS 2026 论文列表（poster #S2606），带作者、摘要和数字（372 题、22.0%/7.3%），但用引号精确搜名称时搜索引擎返回零结果，也没有 arXiv 或 GitHub。**保留但标单源**；如果后续仍找不到第二来源，建议从表里删掉。
- **EmbedGym**：arXiv 原文 + alphaXiv 镜像。镜像不算独立来源，所以实质上是单源预印本。
- **PCB-QA**：只有 arXiv。作者组（Hammond Pearce、Benjamin Tan 等）在硬件安全与 EDA 评测上有连续产出，可信度较高，但仍是预印本。
- **HWE-Bench**：arXiv + alphaXiv 镜像，同上。
- **Analog Design Bench**：arXiv + benchlm.ai 的汇总页；后者是二手转述，只用来核对规模与通过率区间，不作为独立事实源。
- **CADAgentBench**：只有 arXiv（2026-12-03 提交，检索时刚十天）。题量和判分方式都只从摘要读到，没有代码仓或会议页。
- **JoinABLe**：只有 arXiv 页面 + Autodesk 数据仓；venue（CVPR 2022）来自 arXiv 的 comment 字段，没有再去 CVF 页面核。风险低，但严格说 venue 是单源。
- **CADAgentBench 的题量**：arXiv 摘要写 200 个公开题；alphaXiv 的自动摘要说全文另有 401 个留出环境（共 601）。后者是站点生成的概述，不是论文原文，本表只取 200。

其余条目的 venue/year 都有两个以上独立页面支撑。

## 4. 查到但没收录的

- **Build-A-Chip-Bench**（ChipAgents + NVIDIA，2026-10）：只有研究博客，无论文，任务数 N 未公开，只给通过率（最好 16.6%）。它是目前最接近"从工作负载规格到 GDS"的全流程评测，值得在正文里点一句，但不能进"论文"表。
- **EDA Bench**（OpenReview `aKZbHRJpNo`，35 个 KiCad 重建题）和 **PCB Gym**（OpenReview `pmTb2ABgfA`，agentic 布局）：OpenReview 反爬挡住了正文，只见到标题和一句话描述，题数和判分方式核不到，按"宁可少一条"处理。
- **AnalogCoder**（AAAI 2025）：是方法论文，自带 20 个电路的评测；AAAI 的 OJS 页面被反爬挡，卷期没核到，所以不入表。同类还有 AnalogCoder-Pro（13 类电路）。
- **ChiPBench**（NeurIPS 2025）：芯片布局算法的端到端基准，评的是布局器而不是 agent 交付硬件，和本表的"任务形态"不同类。
- **HDLBits**：是网站不是论文，但它是 VerilogEval 与 VeriGen 的题源，这一点在正文里说明。
- **ScienceAgentBench**：方法论同类，为了把通用对照控制在 3 条没选它；它和 MLE-bench 的区别是"从论文复现实验 + 专家 rubric"，如果以后要讲"题目从文献里来"，应当补上。
- **Revisiting VerilogEval**（ACM TRETS 2025）：是对同一基准的一年回访，不构成独立条目。

## 5. 五个标记的判定边界（会被质疑的地方）

- **③ 原生交付物**：DeepCAD、Text2CAD 输出的是 CAD 操作序列，那是 CAD 的原生参数表示，记 0；JoinABLe 输出关节标签、PCB-Bench/PCB-QA 输出答案，记 1。CADAgentBench 输出几何并过规则验证器，记 0。
- **④ 物理约束**：RTLLM 的"设计质量"是综合后的 PPA，算物理代理，记 0；VerilogEval/VeriGen/CVDP/ChipBench 只看功能，记 1。三条软件对照按字面记 1，所以汇总另给 hardware_only 一列，避免"软件没有物理约束"把比例抬高。
- **⑤ 品味与迭代是合取**：PCBWorld、Analog Design Bench、EmbedGym、CADAgentBench 有试错循环但没有品味项，记 0。这不表示它们有品味层——本表没有任何一条有加权品味分。如果只问"有没有品味层"，硬件 22 条是 22/22 都没有。
- **② 玩具化按题源判，不按 n 判**：RTLLM 29 条作者自编题记 1；DeepCAD 17.8 万条真实模型记 0。Text2CAD 虽然 n 大，题源是 DeepCAD 加 LLM 生成标注，记 0（合成但成规模），这一条最容易有不同意见。
- **PCBInnoBench 与 CADAgentBench 记全 0**：它们确实做到了原生文件 + 隐藏验证器 + 迭代，但仍是单域（PCB 内部 / 机械内部），没有跨工件。五条标记里没有一条直接量"跨域"，这是本表的已知盲点，靠正文补。

## 6. 还能怎么加强

- 补一条"跨域"标记：同时改两个以上工件（PCB + 外壳 + 固件）才记 1。按现在的材料，硬件 22 条会是 0/22，这个数比五条比例更能说明 Omnifex 的位置。
- PCBInnoBench 需要一次人工核对（NeurIPS 2026 论文集或作者主页）；确认后再决定留在表里还是移到"存疑"。
- 如果要投稿用，RTL 与 CAD 两栏还可以各加一条 2026 年的 agentic 工作（OpenReview 上至少还有 PCB Gym、EDA Bench 两个待核），但都要先绕开反爬拿到正文。
