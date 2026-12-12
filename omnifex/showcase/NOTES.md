# case-mid.html 页面说明与未进页面的数据

2026-12-13。本文件记录 `case-mid.html` 的事实来源、页面里没有写的东西，以及需要主会话知道的口径差异。页面本身只引用 `assets/content.json` 的 `cases.mid` 和 `assets/img/MANIFEST.md`。

## 1. 数据来源

- 事实主源：`assets/content.json` → `cases.mid`（task_id `epaper_logger_213_18650`）。
- 题包：`data/diversity_hard_20261207/tasks/epaper_logger_213_18650`。
  - 参考解报告：`checks/results_20261210_t35/reference_taste.json`。
  - 阈值：`THRESHOLD_SOURCES.json`。
- 模型试做：`data/continuation_20261209/tiering_kit/results/epaper_logger_213_18650.report.json`。

## 2. 判分器版本不一样，页面已回避横比

- 参考解的 92.6076 / 品味 63.0378 来自 `reference_taste.json`：checker `2026-12-10.r4`，`taste_rows 2026-12-10.1`，`taste_schema 3.0`。
- Sonnet 的 15/16、品味 86.67 来自 `epaper_logger_213_18650.report.json`：checker `2026-12-08.r3`，`taste_rows 2026-12-09.7`，`taste_schema 2.0`。
- 两个品味分不是同一版尺子，页面没有把它们横比；05 节的 callout 明写「早于 Taste 3.5，两版不横比」。物理量（窗口余量、电池仓旷量、整机体积、充电电流）不受版本影响，可以并排。
- 曾被考虑但删掉的写法：「按 80 + 20 × 品味折算这份交付是 97.33，比参考解 92.6076 还高」。80+20 公式本身有出处（本题 `reference_taste.json` 的 `scoring`；`content.json` 的 `cases.dexterous.reference_solution.key_numbers` 也写了旧口径 80 + 20×taste），但 97.33 混用了 taste 2.0 与 Taste 3.5，不能当结论，已删。

## 3. 页面里用到的推导值

- 窗口整体偏 1.875 mm：由 content.json 的四边余量 [−1.475, 2.275, 0.45, 0.345] 算得，(2.275 − (−1.475)) / 2 = 1.875。
- 左右余量相加 0.8 mm：−1.475 + 2.275 = 0.8 = 2 × 0.40，正好是视窗区比有效区每边多 0.40 mm 的两倍。
- 图 03 的「1.475 mm」标注只用 content.json 的 7.275（窗口左界）、5.8（有效区起点）和两者之差 1.475；图是示意放大、不按比例，没有按真实坐标出图。

## 4. 没有写进页面的数据

- 真实的窗口与有效区矩形：`window_xy [7.275, 56.625, 3.975, 28.475]`、`aa_xy [5.8, 54.35, 4.42, 28.13]`（同上 report 的 `checks.M09.detail`）。页面只用 content.json 里已有的四边余量和两个边界值，避免引入未进 content.json 的数。
- 必过检查的完整编号 M01–M16：页面 02 图的 16 格只点名称 M09，格序按判分器 checks 列表排（M09 在第 9 格）。这个编号顺序在 `reference_taste.json#checks` 里核过，content.json 只写了「16 项必过」和「M09」。
- 专项品味项实际有 6 条（TS01–TS06，见 `reference_taste.json#taste.special.items`）。content.json 的 `cases.mid.taste_items` 只列了 TS01、TS05 两条代表项，页面按「案例档案列了两条」写，没有说这道题只有两条。
- 题包 `task.md` 里的交付文件清单、板厚与「贴屏面不放凸出器件」等细节没有进页面；02 节只写 content.json 里有的 J1/SW1/SW2/U3、隔热开槽、四层板。

## 5. 图片

- 页面只用 `assets/img/hero-epaper-cutaway.jpg`（1600×688），说明按 `MANIFEST.md`：参考解 OpenSCAD 前后壳产品图，左正面、右背面 18650 仓。
- 这张图的来源是 `data/deck_20261211/work/cad_render_20261211/render_epaper.py`，它渲的是本题 `grader_only/reference/CAD` 的前后壳。该脚本为了看效果额外补了一块显示玻璃（59.20 × 29.20 × 1.20 mm），`assembly.scad` 里没有这块玻璃。页面图注没有提玻璃块；如果要在图注里说明，按需补一句。
- content.json 的 `cases.mid.render` 为空（题包 0 张位图），页面没有拿别的题的渲染充数。封面图是同一产品参考解的外渲图，不是题包交付物。

## 6. 需要主会话确认的链接

- 页面 pager 和页脚的「Hard 案例（上一页）」指向 `case-dexterous.html`（已存在，8 节，HACKberry 义手）；「下一页」指向 `../`（Omnifex 主页），案例库在页脚。hard 页目前没有指向本页的反向链接，主会话可考虑加一条。

## 7. 自检留下的边界

- 390 px 无横向页面滚动（`scrollWidth = clientWidth = 390`）；三张宽表和图 03 在容器内横向滚动，上方有 `.scroll-hint`。
- 图 03 在 390 px 下初始只露出左半（切进有效区的一侧），要看右侧 2.275 mm 需在容器内横滑；这是有意的数据密度取舍。
- 锚点复制在 file:// 下显示「复制失败」，https 下走 `navigator.clipboard`。

## novelty.html（2026-12-13 重写）

- 事实源：`assets/content.json` 的 `papers`（25 条）与 `gap.ratios`；完整标题与链接在 `PAPERS.md`，口径、冲突和单源条目在 `PAPERS_NOTES.md`。
- 表与矩阵由 `render/novelty_build.py` 从 `content.json#papers` 生成，只替换 `BEGIN/END MATRIX ROWS`、`BEGIN/END TABLE ROWS` 之间的内容；`render/novelty_check.py` 逐行核对年份、规模、标记数与 `gap.ratios`。
- 矩阵 25 行：22 条硬件 + 3 条软件对照。第六列「跨域」不在五标记内，22 条硬件全空（依据 PAPERS_NOTES 第 6 节）；实心 = 仍停在旧形态。
- 单源 7 条（PCBInnoBench、PCB-QA、HWE-Bench、Analog Design Bench、CADAgentBench、EmbedGym、JoinABLe）在表里带 `chip--quiet`「单源」；脚注 3 写清各自是第一处来源、arXiv 单源还是 venue 单源。
- 折叠：表上方 checkbox + `:has()`；默认展开全部，勾选隐藏 `tr[data-era="early"]`（2021–2024 的七行），矩阵不折。不支持 `:has()` 的浏览器退化为全展开。
- 390 下矩阵改成逐行列表（名字 + 五个标记 + 26px 跨域条），表横向滚动；表的滚动提示在 ≤1200px 显示（表 min-width 1040px）。
- 图 03 原图自带 (a)(b)(c) 与线段 / 锯齿 / 未连数字，图注只补读法；glider 没有同板对照图，仍用 Corne v3→v4 的三联图。
- 本页 `<style>` 新增 `.matrix*`、`.dot`、`.fold*`、`.paper-table*`、`.era-*`、`.nw`，沿用 `.ladder*`、`.norms*`；未改 `:root`，无内联样式，只有一个深色 band（`#native`）。翻页按站点顺序：上一页 `index.html`，下一页 `taste.html`。
- 校验（Chrome headless + CDP，真实视口）：`scrollWidth = clientWidth`（1440 / 390 / 1024 / 760 均为自身宽度），无溢出元素；矩阵在 390 下 350px 宽、无横向滚动，跨域条高 37px；表容器 350 / 1040，提示可见；折叠前后 early 行 `table-row` → `none`，era 表头保留；Instrument Sans 600 与 IBM Plex Mono 500 加载；图 03 为 1857×558、complete；12 条脚注与回链一一对应，无重复 id。

## index.html（主叙事页，2026-12-13）

- 事实源：`content.json` 的 meta / hero / endorsement / papers / gap / pillars / taste35 / taxonomy（含 sankey）/ scale（含 pipeline）/ cases.dexterous / cases.mid / rollouts / team / sources。
- 留白：合作院校与外部 taste 复核（中山大学、上海交大、领域 PhD）在 `endorsement.institutions` 为空、`caveat` 写“盘上无书面记录”，页面只写 PCB-Bench 通讯作者的出版记录，不点名院校。
- 留白：`scale.rate_per_day` 为 null、标 unverified，“80 题/日”只写成“目标节拍（未核实）”。
- glider 卡片没有本题成绩：数字用 `taste35.separation` 的“朴素自动布线 30.96（n=18）”，card-meta 标明“非本题成绩”；外链 `../glider-routing/` 的数字不进本页。
- 领域数 5 由 `taxonomy.domains` 长度得出；难度标签注明是 Harbor 导出，不是实测定档；五组分离注明题组不同。
- mid 案例的 92.6076 分按 80 + 20 × 0.630378 复算一致，页面标“旧口径 80 + 20”，与 Taste 3.5 的 63.04 分开放。
- 分轨合计 68（11 + 23 + 23 + 11）与批次目标 90 不同口径，表注写明不换算。
- Sankey 由 `taxonomy.sankey` 生成：`render/sankey_build.py` → `render/sankey.svg`，SVG 已内联进页面；中间列标签去掉括号里的英文 key，计数保留。
- 图片只用 MANIFEST 列出的文件。`detail-pcb-routing-dark.png` 610 px 按原尺寸放；`fig-hand-gt-vs-base.png` 底部带内部目录名，本页未用（03 节改用 chassis 三张）。
- 本页 `<style>` 只加 `.stat-row--three`、`.sep-list/.sep-axis`、`.nowrap`、`.path`、`.formula`，全部用 token；未改 `:root`、未覆盖共享类；无外链图片、无框架、无 CDN 脚本。
- 09 节列出的六组文件是页面数字的出处；页脚“联系 待补”是占位。

## rollouts.html（2026-12-13）

- 任务里举例的「轴承座 0.3572 vs 0.35 mm，只超 2%」在 `content.json` 里没有对应字段，盘上也没找到；页面不用这个例子。改用 content 里有的两个：epaper 的 M09（31.6456 mm³，限 ≤0.02）与 HACKberry 的 C6（3.27，限 ≤1.30）。
- 任务写「5 道只差一项必过」；`content.rollouts.failures` 写「4 道只差 1 项、1 道差 2 项」。页面按 content.json，写成 4 + 1。
- 任务写「FEM 17 道里 9 道一次验证调用都没有」；`content.rollouts.behavior.sonnet.note` 写「CAD/FEM 16 道里 11 道」。页面按 content.json 用 16 / 11。content 内部另有一处不一致：`by_domain` 的 CAD/FEM 是 15 道，`narrative` 是 16 道；第 05 节图表下已明写，两个数不跨节相加。
- 模型配色（本页固定，供其它页对齐）：Sonnet 5.5 = `--s2` 蓝，Neon = `--s1` 橙。第 02 节的单系列条形图用 `--s2`，因为它画的就是 Sonnet 的通过率；配对图按 s1 / s2 固定顺序。已用 dataviz 的 `validate_palette.js` 校验 `#b7410e + #1f6fae` 在 `#f2f0e9` 上全项通过。没有新增颜色。
- 06 节解剖样本 HACKberry（Opus）不在 40 道定档批内，节首已写明；选它是因为它有逐项判分报告。品味只有总分与基础 / 专项拆分，逐项得分不在 content.json，页面只列 6 条判据与阈值。
- 40 道 vs 38 份：`tiers` 是 easy 7 / mid 31 / needs_review 2（合计 40），2 道待裁不进 7/38 分母。01 节与 07 节各写一次。
- 图注里的插座料号：MANIFEST 写「MJJ-2503A」，但图内标签和 PPT 第 7 页（`data/deck_20261211/work/slides_dump.json#/7/shapes[6]`：“四个探头插座从 CUI MJ-2508 换成 MJ1-2503A，料号定死”）都是 **MJ1-2503A**。页面按图与 PPT 写 MJ1；MANIFEST 这处是笔误，建议主会话改清单。
- 页面 8 节（任务给定），导航按 DESIGN_SPEC 限 6 项（头条 / 领域 / 发现 / 配对 / 行为 / 解剖）；07、08 只出现在页脚「本页」栏。按规范「4–6 节」硬算的话这一页是例外。
- 翻页：上一页 `taste.html`、下一页 `case-dexterous.html`，依据是站点现有页面顺序（index → novelty → taste → rollouts → 案例）。`case-mid.html` 的上一页写的是 `case-hard.html`，盘上没有这个文件。
- 图片：`fig-jack-interference.png`（1352×539）、`hero-hand-16x9.jpg`（1600×900），都是 `assets/img` 下已有文件，说明按 MANIFEST（料号一处按上图更正）。任务可用的其它失败案例图没有使用。
- 校验：Chrome headless + CDP，真实 1440×900 与 390×844；`scrollWidth = clientWidth`（1440 / 1440、390 / 390），无溢出元素；两张图 naturalWidth 正常；Instrument Sans 600 与 IBM Plex Mono 500 加载成功；390 下两张宽表在容器内横向滚动，上方有提示。

## taste.html（2026-12-13）

- **领域 PhD 复核没有记录。** `content.json` 没有复核人、单位、日期、条目范围、结论字段；`data/`（maxdepth 4 的 md）、`docs/`、`data/deck_20261211/`、`tools/taste/` 都搜不到 PhD / 博士 / 领域专家的复核记录。第 08 节按「盘上没有书面记录」写，不写「已认证」「已完成」。要对外声称这层关系，先在 content.json 补结构化记录再改页面。
- **「回路电感 nH」不在 content.json。** `taste35.rsi.examples` 只有 USD 成本、°C 温升、W/mW 损耗、g 质量、MPa 应力、Flash/RAM 字节、周期数/延迟。第 06 节四个物理量取前四项；写 nH 需先加字段和出处。
- **CB20 两套数值。** `content.taste35.pool` 写 φ ∈ [0.15, 0.55]、ψ ∈ [1.8, 4.0]；`THRESHOLD_SOURCES_taste_3_5.json#CB20_LIGHTWEIGHT_ASHBY` 写 fill_ideal 0.12、fill_half 0.38、rib_floor 1.0、rib_half 1.4、rib_fragile_max 9.0。页面表格按 content.json 的区间写；要统一需先核判分器实际用哪套。
- **第 02 节乘子梯是推算值。** 0.89 / 0.80 / 0.70 / 0.40 按 `M_hygiene = max(0.40, exp(−Σαᵢ(1−hᵢ)))` 在单项 h=0 时算出，不是实测；图注写明「按公式推算」。
- **五组样本不同批。** 参考解 n=130，Sonnet 通过 n=4、Neon 通过 n=3、朴素布线 n=18、Sonnet 未通过 n=26；页面写明「看分离度，不做名次」。
- **1,568 是行数。** 页面写「必过行 1,568 / 778 个不同检查名」，不写「1,568 种检查」。
- **移动端表格。** 三张宽表（横向池、台账、外部校验）用页面块 `.taste-wide-body`（min-width 960px），390 px 下由 `.tablewrap` 横向滚动，提示在 ≤980 px 显示；没有覆盖共享类。
- **翻页。** 按站点顺序 index → novelty → taste → rollouts → 案例：上一页 `novelty.html`，下一页 `rollouts.html`（与 rollouts.html 的上一页一致）。
- **自检。** Chrome headless + CDP 真实视口：1440×900、900×900、390×844 都是 `scrollWidth = clientWidth`（1440 / 900 / 390），无溢出元素；Instrument Sans 600、IBM Plex Mono 500 加载；9 个 section、8 个锚点、4 条脚注，id 无重复；深色 band 只有 `#separation`；无图片；截图在 `/tmp/`，未进仓库。

## 终检记录（2026-12-13 04:17）

- 六页的终检结论在 `AUDIT.md`。`scripts/check_site.py` 通过：45 个案例、173 个 HTML，站内链接与 manifest 一致。
- 审计期间 `assets/content.json` 在 03:11 换成 25 条逐条核对的对照集（`assets/papers.json`），`novelty.html` 由页面作者重写到这一版；`index.html` 的 GAP 一节仍是旧的 31 条幻灯片表，已按新口径重写（lead、三条要点、7 行代表表、表注、第 09 节出处行），`31 条`/`30 条`清零。
- 同时新生成 `case-pifinder.html`、`case-pwrman.html`，`index.html` 的两张案例卡已指回本目录页面；`case-dexterous.html` 的「下一页」改为 `case-mid.html`，与 mid 的「上一页」对齐。
- `index.html` 390 px 横向溢出的根因是 `.chart-source` 长路径不换行；`assets/site.css` 加 `overflow-wrap: anywhere`。hero 的超长 nowrap 段加 `.wrap-ok`，只在 ≤430 px 换行。
- 表格首列在 390 下会一字一行，`assets/site.css` 给 `tbody th` 和首列 `td` 加 `min-width: 6.5em`；novelty 的 25 条表加 780 px 最小宽；dexterous 参考解表在移动端自适应并把路径字号降到 12 px。
- 未进 `content.json` 但已在页面脚注给出出处的数：`taste.html` 的 73.31（`data/continuation_20261210/taste_3_0/summary_130_t35.json`）、98.0665 / 192.03（题包 THRESHOLD_SOURCES）、`novelty.html` 的 3,631 / 2,075 / 1,471（`assets/img/MANIFEST.md`）。没有为凑字段改 `content.json`。
- `content.json` 内部仍有口径差：`meta.description` 写「数据截至 2026-12-11」，而 `papers` 是 2026-12-13 核对；`rollouts.by_domain` 的 CAD/FEM 记 15 道，`narrative` 记 16 道（rollouts 页已注明不跨节相加）。按任务约定不擅自改 `content.json`，留待作者确认。
