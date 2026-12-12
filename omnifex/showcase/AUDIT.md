# showcase 八页终审

2026-12-13 · 范围：`index.html`、`novelty.html`、`taste.html`、`case-dexterous.html`、`case-mid.html`、`case-pifinder.html`、`case-pwrman.html`、`rollouts.html`，资源在 `assets/`。上一版报告只覆盖六页，这一版把 04:31 和 04:39 新生成的两个案例页一并纳入，并重跑了链接、数字、图片、1440 / 390 布局和站点检查。

结论：八页可发。本轮改了 11 组（导航、翻页链、两处缺 `loading="lazy"`、四处移动端表格宽度、案例页标签口径、`case-pwrman` 的 brand、`case-pifinder` 的绝对路径、两处数值精度口径、`index` 的 300 口径）。剩下的都是已注出处的派生值或题包实测量，没有发现无出处的数字。

## 通过 / 已修 / 遗留

- 通过：八页的 8 个页内 nav（各 6 项）无悬空锚点；所有本地 `href` / `src` 存在且大小写正确；25 张图都有非空 alt 与 `width` / `height`；1440 与 390 下 `scrollWidth = clientWidth`；`scripts/check_site.py` 通过（45 个案例、173 个 HTML）。
- 已修：`case-mid` 的「下一页」原来跳过两个新案例页直接回主页，现改为 `case-pifinder.html`；`case-dexterous` 的「上一页」原来指向 `../cases/`，现改为 `rollouts.html`，八页现在是一条完整翻页链。
- 已修：八页页脚的「项目」列改为「站点」导航，列出全部八页（含两个新案例页）与案例库、布线对照、主页、GitHub。页内 nav 受设计规范约束只放 6 个本节锚点，站级页面入口统一放页脚。
- 已修：`case-pifinder` 和 `rollouts` 各有一张首屏外的图缺 `loading="lazy"`，已补。其余 5 张不 lazy 的都是首屏 hero plate，保持 eager。
- 已修：`case-dexterous` 的参考解表、判分读数表，`case-mid` 的参考解表，`case-pifinder` 的品味表在 390 下被压到 350–750 px，路径按字符断行、单行撑到 14 行。四张表分别提到 800 / 820 / 720 / 900 px 最小宽度，在容器内横滑，表上方已有「横向滑动查看全部列」提示。
- 已修：四个案例页的封面标签统一为 `CASE 01–04 · 2026.12`、`案例档案 / CASE · HARD|MID`、`01 / 封面`、plate 右上 `CAD|JOINT|FW · HARD|MID`。`case-pwrman` 的 header / footer brand 由 `../` 改为 `index.html`，与其余七页一致。
- 已修：`case-pifinder` 脚注里两处 `/private/tmp/omnifex_claude_trials/...` 去掉绝对路径前缀，改为「试做沙箱 sbx1210_.../locked_judge_v2/...」。
- 已修：`index.html` 的案例卡把品味写成 63.04，改为 `content.json` 的 63.0378；`rollouts.html` 的「中位 13.3 分钟」改为 `content.json` 的 13.25（两处）。
- 已修：`index.html` 的规模标题由「300 是上界」改为「300 是目标」，与 `novelty.html` 及任务口径一致；注里仍写明「取上界，是计划」。
- 遗留：见最后一节「不在 content.json 的数字」，均为题包实测量、单位换算、ID 或文档行号，脚注已给文件。

## 1. 链接与导航

通过。

- 八页各有一个 `<nav class="nav-links">`，每页 6 项，全部指向本页存在的 section id；无重复 id、无悬空锚点，`#fn` / `#fnref` 也逐条核过。
- 页脚「站点」导航在八页都存在，链接到 `index.html`、`novelty.html`、`taste.html`、`rollouts.html`、四个案例页、`../cases/`、`../glider-routing/`、`../` 和 GitHub。两个新案例页因此出现在每一页的导航里。
- 本地 `href` / `src` 全部存在，大小写与盘上一致；`assets/theme.css`、`assets/site.css`、`assets/site.js`、`assets/mark.svg` 均在。
- 翻页链现在是：`../` → `index` → `novelty` → `taste` → `rollouts` → `case-dexterous` → `case-mid` → `case-pifinder` → `case-pwrman` → `../glider-routing/`。每一页的上一页都能回到链上的前一页。

## 2. 数字

通过（统计口径）；派生值与题包实测值单列在最后。

- `novelty.html`：`render/novelty_check.py` 返回 `OK`，矩阵 25 行、论文表 25 行，逐行年份、规模、五个标记与 `content.json#papers` 一致；38.5 / 30.8 / 46.2 / 68.2 与 3.29 / 3.00 / 1.69 由 `content.json#gap.ratios` 复算一致。
- `index.html`：130 在册、1,568 必过行、833 品味行、759 专项、778 检查名、22 / 79 / 28 / 1、40 / 34 / 31 / 17 / 8、39 / 26 / 11 / 1 / 1、90 / 68、4,370 / 480 / 372 / 300 / 200 / 598 / 2,294、7 条代表表，逐项在 `content.json` 找到同值。
- `taste.html`：54.85 / 54.99 / 79.82 / 0、48.17 / 46.21 / 30.96 / 20.86、n = 130 / 4 / 3 / 18 / 26、30 项卫生、11 项横向池、RSI 14.2 / 29，与 `content.json#taste35` 一致；73.31 取自页脚注明的 `summary_130_t35.json#ref_taste_before_mean`。
- `rollouts.html`：7 / 38 = 18.4%、6 / 35 = 17.1%、4 / 10、2 / 7、1 / 15、0 / 6、21 对 66.3 / 40.7、25.6、1.00 / 0.68、13.25 / 37 / 62.2 / 95 / 2.06 / 11 / 16，与 `content.json#rollouts` 一致。任务说明里的「5 道只差一项」「FEM 17 道里 9 道」与 content 不符，页面按 content 写成 4 + 1 和 16 / 11，并在图注里说明 15 / 16 两个口径不跨节相加。
- 案例页数字逐项对过 `content.json#cases.dexterous|mid|pifinder|pwrman` 和题包判分报告：`case-mid` 的 92.6076 / 63.0378 / 86.67、`case-pifinder` 的 129.2 / 186.0 / 0.8845 / 43.7585、`case-pwrman` 的 4/9、5.92 s、45.83 s、3048、`case-dexterous` 的 3.27 / 264.8 / 0.04 / 59.13 都能对上。

## 3. 图片

通过。

- 八页共 25 张 `<img>`，全部存在；alt 非空；都有 `width` / `height`（无 `aspect-ratio` 写法）。
- 首屏外 20 张都带 `loading="lazy"`；不 lazy 的 5 张是各页 hero plate（`index` hero 手、`case-dexterous` 01 对照、`case-mid` 前后壳、`case-pifinder` 01 对照、`case-pwrman` 01 数据图），与封面同屏。
- 单页图片总重：index 1.19 MB、novelty 0.25 MB、taste 0、dexterous 2.36 MB、mid 0.55 MB、pifinder 0.71 MB、pwrman 0.32 MB、rollouts 0.20 MB，均 ≤ 2.5 MB。dexterous 最接近上限，未压图。

## 4. 响应式（1440 / 390）

通过。用 Chrome 143 headless + CDP 设真实视口、`prefers-reduced-motion: reduce`（关掉数字滚动动画），逐页量 `documentElement`：

| 页面 | 1440 scrollWidth / clientWidth | 390 scrollWidth / clientWidth |
|---|---|---|
| index | 1440 / 1440 | 390 / 390 |
| novelty | 1440 / 1440 | 390 / 390 |
| taste | 1440 / 1440 | 390 / 390 |
| case-dexterous | 1440 / 1440 | 390 / 390 |
| case-mid | 1440 / 1440 | 390 / 390 |
| case-pifinder | 1440 / 1440 | 390 / 390 |
| case-pwrman | 1440 / 1440 | 390 / 390 |
| rollouts | 1440 / 1440 | 390 / 390 |

- 没有页面级横向溢出；宽表和桑基图都在容器内滚动，上方有 `.scroll-hint`。
- 已修的「表格压扁」：`case-dexterous` 参考解表 800 px、判分读数表 820 px，`case-mid` 参考解表 720 px，`case-pifinder` 品味表 900 px。改前参考解表的路径在 350 px 列里按字符断成 3 行，判分读数表单行撑到 14 行；改后单元格 2–6 行，路径按词和标点断行。表格仍是横滑，不折成卡片，这是设计规范允许的做法。
- `novelty.html` 的 25 行矩阵在 390 下宽 350 px，名称 + 五个点 + 跨域条都在一屏内，可读；表在 390 下宽 1,040 px，按提示横滑。
- 1440 与 390 都取了截图看，风险区（表、矩阵、页脚）逐段放大：hero、GAP 表、案例卡、桑基图、矩阵、判分读数表、页脚站点导航都没有压字或丢字。

## 5. 一致性

通过（已统一）。

- 四张案例卡结构相同：`HARD|MID · 领域` 小标、一个主数字、一句解释、`card-link`、`card-meta`。难度 chip 的格式、字号、颜色都走 `.card-no`，没有页面级覆盖。
- 四个案例页封面统一为：nav-meta `CASE 01–04 · 2026.12`，kicker `案例档案 / CASE · HARD|MID`，标签 `01 / 封面`，plate 右上 `CAD|JOINT|FW · HARD|MID`。
- 模型颜色只在编码模型时才用，且只有一套：Neon = `--s1` 橙（`#b7410e`），Sonnet = `--s2` 蓝（`#1f6fae`）。`rollouts.html` 的图例、哑铃图和条形图都按这一对；四个案例页用中性文字写模型名，不额外上色，因此不存在两套模型配色。
- 图注统一是 `figcap-no` + 正文 + 右上角大写等宽 `figcap-credit`；四个案例页的 credit 都是 `REFERENCE / …`、`MUST-PASS …`、`C… · 数据图` 这类格式。

## 6. 口吻

通过。

- 「已发布」「认证」在八页均为 0 次；在册口径统一为「130 在册」，300 写成「目标」并注明是计划、不是承诺。
- 「80 题/日」只在 `index.html` 的一处出现，原文是「在盘上找不到出处，本页标为未核实，不当产能事实」。
- `taste.html` 对领域 PhD 复核保持「盘上没有书面记录」的写法，没有写成已完成；PCB-Bench 只写通讯作者与同文作者，不声称指导或背书。

## 7. 绝对路径

通过。

- 八页 HTML 里没有 `/Users/`、`/Volumes/`、`file://`、`localhost`、`/private/`。
- 本轮从 `case-pifinder` 脚注去掉了两处 `/private/tmp/omnifex_claude_trials/...`，保留「试做沙箱 sbx1210_.../locked_judge_v2/...」的相对描述。
- `assets/img/MANIFEST.md` 里仍有 `/Users/qly/...` 的源文件路径；那是资料清单，不是页面，按只读文档对待。

## 8. 性能

通过。单页图片 ≤ 2.5 MB（最大 `case-dexterous` 2.36 MB），无外链图片、无框架、无 CDN 脚本；字体只走 Google Fonts 的两族。页面 HTML 最大是 `index.html` 约 83 KB，`novelty.html` 约 76 KB。

## 不在 content.json 的数字

这些数在页面上出现，但 `content.json` 没有逐字同值；每一项都能指到文件或由 content 的字段复算，未发现凭空数字。审计时逐页抽数，先对 `content.json` 的原文值，再用 `gap.ratios`、分子/分母和判分报告字段复算百分比；复算不中的逐条查脚注，剩下的是下面这些：

- `novelty.html`：38.5 / 30.8 / 46.2 分别是 5/13、4/13、6/13，68.2 是 15/22，60% 是 15/25，都由 `content.json#gap.ratios` 复算；3,631 / 2,075 / 1,471 段与 30 / 16 / 0 条未连来自 `assets/img/MANIFEST.md#fig-route-3way.png` 的图注；`162` 是 `docs/cad_tasks.md` 的行号；`20261126` / `20261110` 是路径里的日期。
- `taste.html`：98.0665 是 kg·cm → N·mm 的单位换算（× 98.0665）；224 B 是 AAPCS 栈深的半程值；192.03 mm³ 是 `layer2b/checks/limits.py` 的扫描上界。三者都在第 04 节的表格里写明来源。
- `case-pifinder.html`：38.9% 是 `clamp_y_frac 0.3886`，23.22 K 是 `worst_headroom_k 23.221`，146.5 g 由 116.776 − 62.505 cm³ × 2.70 g/cm³ 算得，22.80 mm 是法兰外圆半径（题包几何参数），`1599` 是 `checks/check.py` 的行号，`942` 是上游提交 `f78d942` 的后缀。
- `case-pwrman.html`：`9539` 是符号名 `tca9539` 的一部分，不是统计数字。
- `rollouts.html`：`13.40 mm³` 是图 02 画面里的读数，图注已补「读数据见 `assets/img/MANIFEST.md`」；`429` 是 HTTP 状态码，`2503` 是插座料号 `MJ1-2503A` 的一部分。

## 审计方法

- 链接、锚点、重复 id、图片 alt / 尺寸 / lazy、绝对路径：Python 标准库脚本逐页解析八页；`render/novelty_check.py` 和仓库 `scripts/check_site.py` 各跑一遍。
- 数字：逐页抽数，对 `content.json` 原文、`gap.ratios` 复算、案例页判分报告字段；未命中的逐条查脚注和题包。
- 布局：Chrome 143 `--headless=new` + CDP，`Emulation.setDeviceMetricsOverride` 设 1440×900 与 390×844，`prefers-reduced-motion: reduce`，逐页量 `scrollWidth` / `clientWidth` 并列出未被滚动容器接住的溢出元素；整页截图分段看。
- 页面本身没有被脚本写入；审计脚本放在 `/tmp/omni_audit/`，不在站点目录。
