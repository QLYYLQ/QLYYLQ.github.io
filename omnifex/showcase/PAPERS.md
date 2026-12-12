# 硬件侧 benchmark 对照表

2026-12-13 独立检索，全部以网上公开页面核对（会议页、arXiv、DOI、代码仓），不依赖本机 `report/`。
机器可读版：`assets/papers.json`。口径、冲突和拿不准的条目：`PAPERS_NOTES.md`。

## 方法：什么叫"前 SWE 时代"

SWE-bench（ICLR 2024）之后，软件评测的默认形态变成了：真实仓库的某个历史状态当半成品 → 模型交原生补丁 → 用仓库自带测试判。它同时满足五件事：题目来自真实工程、交付物是原生文件、判分可执行、有跨文件约束、允许多轮迭代。

硬件侧的论文往往只满足一半。用五条标记逐条打分，1 表示仍停留在旧形态：

| 标记 | 含义（记 1 的条件） |
|---|---|
| ① static_answer | 判的是静态答案或单文件片段，不是一个有状态工作区里的多次动作 |
| ② toy_scale | 题目小、玩具化：教材练习题或作者自编的少量样例，不是真实工程的成品状态 |
| ③ no_native_artifact | 不检查本领域的原生交付物（KiCad 工程、可烧录固件、CAD 文件）；只判答案文本或预测标签 |
| ④ no_physical | 不含物理/制造约束：不讲尺寸、材料、公差、可制造性、电气规则 |
| ⑤ no_taste | 没有品味层，也没有迭代空间：单次出分，既无加权偏好项，也没给模型自己试错的机会 |

⑤ 是合取：只要给了试错循环就记 0，哪怕完全没有品味项。④ 对纯软件条目（三条通用对照）按字面记 1，但它不构成批评，所以比例另给一列只算硬件条目的。

## 汇总

| 口径 | n | ① | ② | ③ | ④ | ⑤ | 五条平均 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 全部 | 25 | 56.0% | 28.0% | 16.0% | 56.0% | 60.0% | 2.16 / 5 |
| 只算硬件 | 22 | 63.6% | 31.8% | 18.2% | 50.0% | 68.2% | 2.32 / 5 |
| 硬件，2021–2024 | 7 | 100% | 42.9% | 14.3% | 71.4% | 100% | 3.29 / 5 |
| 硬件，2025 | 2 | 100% | 0% | 0% | 100% | 100% | 3.00 / 5 |
| 硬件，2026 | 13 | 38.5% | 30.8% | 23.1% | 30.8% | 46.2% | 1.69 / 5 |

读法：只取硬件条目分期，①④⑤ 从 2021–2024 的 100% / 71.4% / 100% 落到 2026 的 38.5% / 30.8% / 46.2%，降幅 41–62 个百分点，说明"环境化 + 物理约束"确实在发生；② 基本没动（42.9% → 30.8%），题目来源仍是教学题或作者自编的少量样例；③ 在 2026 反而略升，因为新增的 PCB 条目里两条是问答集。2025 只有两条，单列出来看趋势，不单独下结论。

硬件 22 条里有 5 条在五项上全记 0：PCBWorld、PCBInnoBench、Analog Design Bench、CADAgentBench、EmbedGym。它们各自都做到了原生文件加隐藏验证器，但都是单域（布线、板内、模拟电路、机械件、固件）。五条标记量不出"跨工件"这件事，所以这张表只能支持"单域内已经环境化"，不能支持"硬件评测整体已经 SWE 化"；跨域那一条见 `PAPERS_NOTES.md` 第 6 节的补充建议。

## 主表

Ⅰ=①，Ⅱ=②，Ⅲ=③，Ⅳ=④，Ⅴ=⑤。

| # | 名称 | venue / year | 域 | 任务来源 | 交付物 | 判分 | n（单位） | Ⅰ Ⅱ Ⅲ Ⅳ Ⅴ |
|---:|---|---|---|---|---|---|---|---|
| 1 | PCB-Bench | ICLR 2026 | PCB | 真实仓库（170+ 工程） | 文本/多选答案 | 答案对错 | 4,370 项 | 1 0 1 1 1 |
| 2 | PCBWorld | KDD 2026 Workshop | PCB | 真实仓库（679 块开源板） | KiCad `.kicad_pcb` | KiCad DRC 8 项 | 679 块板 | 0 0 0 0 0 |
| 3 | HWE-Bench | arXiv 2026 | PCB | 真实仓库（GitHub/OSHWLab） | 板级原理图（网表） | ERC + LTspice 仿真 | 300 题 | 0 0 0 0 1 |
| 4 | PCB-QA | arXiv 2026 | PCB | 真实仓库（8 个 OSHW 项目） | 文本答案 | 答案对错 | 480 问答对 | 1 0 1 1 1 |
| 5 | PCBInnoBench | NeurIPS 2026 | PCB | 真实仓库（372 个 KiCad 工程） | 修改后的 KiCad 工程 | 专家校准三层验证 | 372 题 | 0 0 0 0 0 |
| 6 | Analog Design Bench | arXiv 2026 | PCB / 模拟 | 作者自编（17 名设计师） | 晶体管级网表 | 规格化电气测试 | 50 题 | 0 0 0 0 0 |
| 7 | AnalogPortBench | arXiv 2026 | PCB / 模拟 | 作者自编（10 个电路移植） | 移植后电路 | 5 工艺角比对 | 54 任务 | 0 1 0 0 0 |
| 8 | VerilogEval | ICCAD 2023 | RTL | 教材题（HDLBits） | 单个 Verilog 模块 | golden 仿真 | 156 题 | 1 1 0 1 1 |
| 9 | VeriGen | ACM TODAES 2024 | RTL | 教材题（HDLBits） | 单个 Verilog 模块 | testbench | 181 题 | 1 1 0 1 1 |
| 10 | RTLLM | ASP-DAC 2024 | RTL | 作者自编 | 单个 RTL 模块 | 仿真 + 综合 PPA | 29 设计 | 1 1 0 0 1 |
| 11 | CVDP | arXiv 2025 | RTL | 作者自编（工程师） | RTL / 补丁 / 问答 | 开源工具跑分 | 783 题 | 1 0 0 1 1 |
| 12 | ChipBench | arXiv 2026 | RTL | 作者自编（44 个模块） | Verilog / 修复 / 参考模型 | 自检 pass rate | 265 题 | 1 0 0 1 1 |
| 13 | DeepCAD | ICCV 2021 | CAD | 真实设计（Onshape） | CAD 操作序列 | 几何指标 | 178,238 模型 | 1 0 0 1 1 |
| 14 | Fusion 360 Gallery | SIGGRAPH 2021 | CAD | 真实设计（人类序列） | 建模序列 / 关节 | 几何与序列指标 | 8,625 序列 | 1 0 0 1 1 |
| 15 | JoinABLe | CVPR 2022 | CAD | 真实设计（8,251 装配） | 关节预测 | 准确率 vs 人类 | 8,251 装配 | 1 0 1 0 1 |
| 16 | Text2CAD | NeurIPS 2024 | CAD | 合成（DeepCAD + LLM 标注） | 参数化 CAD 序列 | 几何/参数指标 | 170,000 模型 | 1 0 0 1 1 |
| 17 | CAD-Recode | ICCV 2025 | CAD | 合成（100 万序列） | 可执行 CadQuery 代码 | 执行后比几何 | 1,000,000 序列 | 1 0 0 1 1 |
| 18 | CADAgentBench | arXiv 2026 | CAD | 真实工业件 + 标准 | 零件几何 | 规则验证 + 留出载荷 | 200 题 | 0 0 0 0 0 |
| 19 | EmbedAgent | ICSE 2026 | 固件 | 作者自编（3 平台 9 器件） | 固件 + 原理图 | pass@1 执行 | 126 用例 | 1 1 0 0 1 |
| 20 | EmbedGym | arXiv 2026 | 固件 | 手册派生（6 组 MCU） | 可烧录固件 | MCU 模拟器 + 隐藏测试 | 598 任务 | 0 0 0 0 0 |
| 21 | MDPI Future Internet | FI 18(2):94, 2026 | 固件 | 作者自编（8 个 ESP32 场景） | 代码文本 | 人工 AHP 评分 | 8 场景 | 1 1 1 1 1 |
| 22 | JSA closed-loop | JSA 179:103937, 2026 | 固件 | 作者自编（5 个任务） | 固件代码 | 构建 + 运行时 | 5 任务 | 0 1 0 0 0 |
| 23 | SWE-bench | ICLR 2024 | 通用 | 真实仓库（12 个） | 仓库补丁 | 仓库测试 | 2,294 题 | 0 0 0 1 0 |
| 24 | SWE-bench Verified | OpenAI 2024 | 通用 | 真实仓库（人筛） | 仓库补丁 | 仓库测试 | 500 题 | 0 0 0 1 0 |
| 25 | MLE-bench | ICLR 2025 | 通用 | 真实竞赛（Kaggle） | 模型 / 提交文件 | Kaggle 隐藏测试 | 75 竞赛 | 0 0 0 1 0 |

## 逐条与出处

**1. PCB-Bench** — ICLR 2026。
https://iclr.cc/virtual/2026/poster/10009621 ·
https://github.com/digailab/PCB-Bench ·
https://openreview.net/forum?id=Q5QLu7XTWx
三个设置：约 3,700 条文本题（1,800+ 问答对，另有多选形式）、约 500 条图文题、170+ 个完整工程的设计理解。判的是回答；DRC 只作为被问到的知识点。4,370 是三项相加的约数，不是精确题数。

**2. PCBWorld** — KDD 2026 Workshop（非存档）。
https://arxiv.org/abs/2607.05915 ·
https://kdd-eval-workshop.github.io/agenticai-evaluation-kdd2026/assets/papers/42_PCBWorld_A_Benchmark_Enviro.pdf
KiCad 上的交互式布线环境，679 块真实开源板，判分走 KiCad DRC 的 8 项引擎检查，与布线方法无关。只考布线，不考需求变更或板壳配合。

**3. HWE-Bench** — arXiv 2026（预印本）。
https://arxiv.org/abs/2603.18102 ·
https://www.alphaxiv.org/abs/2603.18102
300 个板级设计任务，来源 GitHub 与 OSHWLab，8 个应用域，配 2,914 份真实 IC 数据手册。判分先静态电气规则检查，再 LTspice 瞬态仿真。最强模型总通过率 8.15%。

**4. PCB-QA** — arXiv 2026（预印本）。
https://arxiv.org/abs/2606.23704
480 个问答对，来自 8 个不同复杂度的开源硬件项目；问连接、数据手册、SPICE 仿真数据。比较 PDF 原理图、KiCad 文件、JSON 文本三种表示，Gemini 3 Flash 用 JSON 文本到 93%。

**5. PCBInnoBench** — NeurIPS 2026。
https://neurips.cc/virtual/2026/poster/139034
372 个专家设计的 KiCad 任务，每题分 agent 可见包与隐藏验证包，三层检查（结构 / 任务 / 跨工件）。给专家轨迹 22.0% Pass@1，只给目标 7.3%。只在这一处见到，未见 arXiv 或代码仓。

**6. Analog Design Bench** — arXiv 2026（预印本）。
https://arxiv.org/abs/2609.33356 ·
https://benchlm.ai/benchmarks/analog-design-bench
50 个晶体管级任务，17 名芯片设计师贡献；15 种 agent 配置共 2,250 次两小时尝试，全规格通过率 8.0%–78.0%。隔离验证器按规格做电气测试，多数失败不是合法性被拒，而是电气不达标。

**7. AnalogPortBench** — arXiv 2026（预印本）。
https://arxiv.org/abs/2610.33088 ·
https://www.alphaxiv.org/abs/2610.33088
54 个任务、10 个电路，从 0.18 µm 移植到 SKY130，四档难度含"规格不可达"。每个可完成任务配跨 5 个工艺角的参考设计。

**8. VerilogEval** — ICCAD 2023（invited）。
https://arxiv.org/abs/2309.07544 ·
https://github.com/NVlabs/verilog-eval
156 道 HDLBits 练习题，代码补全与规格到 RTL 两种任务，判分是与 golden 解的瞬态仿真比对。此后所有 RTL benchmark 的默认参照。

**9. VeriGen** — ACM TODAES 29(3):46, 2024。
https://dl.acm.org/doi/10.1145/3643681 ·
https://arxiv.org/abs/2308.00708 ·
https://github.com/shailja-thakur/VGen
语料来自 GitHub 加 Verilog 教材，评测用自建 testbench。arXiv 版 156 题，期刊版 Problem Set II 扩到 181 题（取 181）。

**10. RTLLM** — ASP-DAC 2024。
https://arxiv.org/abs/2308.05345 ·
https://github.com/hkust-zhiyao/RTLLM ·
https://dl.acm.org/doi/10.1109/ASP-DAC58780.2024.10473904
自然语言规格到设计 RTL，三级判据：语法、功能仿真、综合后设计质量（PPA）。29 是当前 GitHub 快照的设计数。

**11. CVDP** — arXiv 2025（预印本）。
https://arxiv.org/abs/2506.14074 ·
https://github.com/NVlabs/cvdp_benchmark
783 题、13 个任务类，五个主题（RTL 生成、验证、调试、规格对齐、技术问答），有非 agentic 与 agentic 两种格式。代码生成 pass@1 不超过 34%。HF 数据集约 7,971 行，是多模式展开，不是题数。

**12. ChipBench** — arXiv 2026（预印本）。
https://arxiv.org/abs/2601.21448 ·
https://github.com/zhongkaiyu/ChipBench
三块：44 个分层模块生成、89 个调试用例、132 个 Python/SystemC/CXXRTL 参考模型。动机是现有套件饱和（顶级 95%），这里 Claude-4.5-opus 只有 30.74%。

**13. DeepCAD** — ICCV 2021。
https://arxiv.org/abs/2105.09492 ·
https://openaccess.thecvf.com/content/ICCV2021/html/Wu_DeepCAD_A_Deep_Generative_Network_for_Computer-Aided_Design_Models_ICCV_2021_paper.html
178,238 个 CAD 模型及其建模序列，把 CAD 操作当语言来生成。只判形状相似，不判尺寸、材料、可制造性。

**14. Fusion 360 Gallery** — SIGGRAPH 2021 / ACM TOG。
https://dl.acm.org/doi/10.1145/3450626.3459818 ·
https://arxiv.org/abs/2010.02392 ·
https://github.com/AutodeskAILab/Fusion360GalleryDataset
8,625 条人类建模序列（只用 sketch+extrude 两种算子）；装配子集 8,251 个装配、154,468 个零件，带关节与接触面。

**15. JoinABLe** — CVPR 2022。
https://arxiv.org/abs/2111.12772
给定零件实体，预测哪些配对、用什么关节连接，准确率 79.53% 对人类 80%。交付物是关节标签，不是装配体文件。8,251 取自它用的 Fusion 360 装配子集。

**16. Text2CAD** — NeurIPS 2024（Spotlight）。
https://proceedings.neurips.cc/paper_files/paper/2024/hash/0e5b96f97c1813bb75f6c28532c2ecc7-Abstract-Conference.html ·
https://arxiv.org/abs/2409.17106
约 17 万个 DeepCAD 模型配约 66 万条文本标注，从"两个同心圆柱"到带具体尺寸的完整指令。单一零件、单段文本到单条序列。

**17. CAD-Recode** — ICCV 2025。
https://openaccess.thecvf.com/content/ICCV2025/papers/Rukhovich_CAD-Recode_Reverse_Engineering_CAD_Code_from_Point_Clouds_ICCV_2025_paper.pdf ·
https://arxiv.org/abs/2412.14042
从点云生成可执行 CadQuery Python 代码，训练集约 100 万条程序化序列。输出是代码，这点接近 build123d 路线；但任务是单件重建。

**18. CADAgentBench** — arXiv 2026（预印本）。
https://arxiv.org/abs/2612.06015
200 道题，来自真实工业零件与公开标准，尺寸扰动防背诵。闭环重建与开放结构优化两条 track，规则验证器判真实尺度几何加留出载荷。最好 agent 75.0%；作者指出 agent 会过度拟合可见的 in-loop 检查。

**19. EmbedAgent（EmbedBench）** — ICSE 2026。
https://arxiv.org/abs/2506.11003 ·
https://conf.researchr.org/details/icse-2026/icse-2026-research-track/260/EmbedAgent-Benchmarking-Large-Language-Models-in-Embedded-System-Development
126 个用例、3 个硬件平台、9 种器件，覆盖固件、电路设计与跨平台迁移。DeepSeek-R1 给原理图 55.6%、自己画 50.0%；ESP-IDF 最好只有 29.4%。

**20. EmbedGym** — arXiv 2026（预印本）。
https://arxiv.org/abs/2611.21845 ·
https://www.alphaxiv.org/abs/2611.21845v1
598 个任务、6 组 MCU-框架，41 个外设模型加模拟电路仿真器。同一份固件在指令级模拟器上跑，判分用隐藏的定时测试向量。编译成功率 99.7%，但 19.9% 运行期失败。

**21. Benchmarking LLMs for Embedded Systems Programming in Microcontroller-Driven IoT Applications** — Future Internet 18(2):94, 2026。
https://www.mdpi.com/1999-5903/18/2/94
27 个模型 × 8 个 ESP32 场景，零样本，两名评审按 AHP 四项（功能、指令、输出、创造力）加权打分。没有编译或运行验证。教科书式的"前 SWE"样本。

**22. Closed-loop evaluation of LLM agents for embedded software development** — Journal of Systems Architecture 179:103937, 2026。
https://arxiv.org/abs/2610.11447 ·
https://www.sciencedirect.com/science/article/pii/S1383762126002559
5 个嵌入式控制任务、四种反馈强度（一次性生成 / 自验证 / CI 式红绿 / oracle 反馈），共 420 次运行。题量小，但把"迭代空间值多少分"做成了实验。

**23. SWE-bench** — ICLR 2024。
https://arxiv.org/abs/2310.06770
2,294 个真实 issue/PR，取自 12 个 Python 仓库，判分用仓库自带测试。发布时最强模型只解 1.96%。

**24. SWE-bench Verified** — OpenAI 技术报告 / 公开数据集，2024。
https://openai.com/index/introducing-swe-bench-verified/ ·
https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified
93 名开发者三标注筛了 1,699 题，剔掉 68.3%，留下 500 题。证明题目本身要体检——对应 Omnifex 的三组体检与分层盲审。

**25. MLE-bench** — ICLR 2025。
https://arxiv.org/abs/2410.07095 ·
https://openreview.net/forum?id=6s5uXNWGIh
75 个 Kaggle 竞赛，端到端交付训练好的模型或提交文件，按隐藏测试集指标与奖牌线判。原生交付物路线在软件域的另一个样板。

## Synthesis

硬件侧的评测主体仍然停在"单模块、单文件"：RTL 五条里三条只交一个 Verilog 模块，另两条也只是模块级补丁或参考模型；CAD 六条里五条只交操作序列、单件几何或关节标签，只有 CADAgentBench 走完整工作流。

2025–2026 出现了明显转向：PCBWorld、PCBInnoBench、EmbedGym、Analog Design Bench、CADAgentBench 都换成原生文件加隐藏验证器，再把模型放进工具循环里，说明"环境化"这件事已经被硬件评测圈接受。

但转向只发生在单域内部：没有一条同时改 PCB 和机械外壳，最接近的 PCBInnoBench 也只在 KiCad 工程内部跨文件，板壳配合这一层是空的。

规模上题目数普遍不到 800（PCB 最大的 4,370 项里多数还是问答），只有 CAD 的预训练数据集到十万到百万量级；按"题"算，这个领域还没有 SWE-bench 那种两千题以上的真实修订集。

物理与制造约束只覆盖一半硬件条目（11/22），而且大多是电气仿真或 PPA 代理，没有一条检查可制造性、装配公差或材料，DRC 只在 PCBWorld 里作为判分工具出现。

品味层在所有条目里都是缺的：RTLLM 的 design quality 是 PPA 门槛，CADAgentBench 的载荷检查是必过项，没有一条把"好工程师会怎么做"折成加权分。

迭代空间也是新近才有，而且只给单域：EmbedGym 的交互调试把通过率抬了 4.9–14.7 个百分点，JSA 那篇用四种反馈强度量化了同一件事。

Omnifex 要补的四块因此很具体：真实项目的半成品状态、跨 PCB 与板壳的多工件交付、制造与装配约束进必过项、以及在必过之外单独计分的品味层。
