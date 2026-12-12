# showcase 六页终检

2026-12-13 04:17 · 范围：`index.html`、`novelty.html`、`taste.html`、`case-dexterous.html`、`case-mid.html`、`rollouts.html`，资源在 `assets/`。

审计期间另一个进程在同时改站点：`assets/content.json` 在 03:11 从旧的 31 条幻灯片口径换成 25 条逐条核对的对照集，并新增 `case-pifinder.html`、`case-pwrman.html` 两个案例页；`novelty.html` 也在 04:08 重写过。本报告以 04:17 盘上的状态为准，期间已重新跑过链接、数字、溢出和截图。

## 1. 链接

通过（已修两处）。

- 六页的 `nav` 都是 6 项，逐项 `<a href="#...">` 指向本页存在的 section id；无重复 id、无悬空锚点（`#fn`/`#fnref` 也逐条核过）。
- 所有本地 `href`/`src` 均存在，大小写与盘上一致；`assets/` 路径全部相对。
- 已修：`index.html` 的两张案例卡曾指向尚未生成的 `case-pifinder.html`、`case-pwrman.html`。审计中途两页由另一进程生成，链接已恢复指回本目录页面；`../cases/pwrman-bus-sag.html` 可作为站外补充但不再使用。
- 已修：`case-dexterous.html` 的翻页原本指向 Omnifex 主页，导致 hard 案例与 mid 案例之间没有前向链接；现改为 `case-mid.html`，与 `case-mid.html` 的「上一页」对齐，形成 rollouts → dexterous → mid → 主页。

## 2. 数字

已修两处，其余通过。

- 已修：`index.html` 的 GAP 一节还停留在旧的 31 条幻灯片表（3,700 题、SchGen 8,420、ALE 1,490 等）。已按 `content.json#gap` 和 `#papers` 重写为 25 条口径：lead、三条要点、7 行代表表、表注和第 09 节出处行全部换成 4,370 / 480 / 372 / 300 / 200 / 598 / 2,294 等 content 里的值；`31 条`、`30 条`已清零。
- 已修：`index.html` 的 PiFinder 卡与导语把 0.8845 mm 写成 0.885 mm；已改为 content 的四位小数。
- 通过：130 / 1,568 / 778 / 833 / 759 / 45 / 30 / 11、五组分离 54.85 / 48.17 / 46.21 / 30.96 / 20.86、39 / 26 / 11 / 1 / 1、hard 22 / mid 79 / easy 28 / 未定 1、领域 40/34/31/17/8、18.4% 与 7/38、21 对 66.3 vs 40.7、13.25 / 37 / 62.2 / 95 / 11/16、两个案例的判分读数，逐项在 `content.json` 找到同值或可由其字段直接算出。
- 通过：`novelty.html` 重写后的 25 条对照、五标记比例（38.5 / 30.8 / 46.2 / 68.2）、三年段均分（3.29 / 3.00 / 1.69）与 `gap.ratios` 一致；「五标记全 0 的 5 条」与 papers 的 marks 现算一致。
- 遗留（已记录，不改）：`taste.html` 的 73.31 不在 `content.json`，但取自页面脚注 2 明写的 `data/continuation_20261210/taste_3_0/summary_130_t35.json`（同字段已核）；`novelty.html` 的 3,631 / 2,075 / 1,471 段数与 `assets/img/MANIFEST.md` 一致，也不在 content.json；`taste.html` 台账里的 98.0665、192.03 等是题包 `THRESHOLD_SOURCES` 的实测量，脚注 4 已给文件。没有发现无出处的数字。
- 说明：`index.html` 案例卡把参考解品味写成 63.04（content 为 63.0378），属卡面四舍五入；同页详细数字仍用四位。

## 3. 设计一致性

通过。

- 六页的 `<style>` 都没有改 `:root`、没有新增 hex；只有页面级修饰类（`.stat-row--three`、`.ladder*`、`.taste-*`、`.dx-*`、`.strip*`、`.winmap*`、`.dumb-*`）和在限定选择器下调整共享表格（`#prior`、`#measured`、`#reference`、`.paper-table`）。
- 模型配色一致：Neon = `--s1` 橙，Sonnet = `--s2` 蓝；rollouts 的图例、哑铃图与条形图都按这一对，`#b7410e + #1f6fae` 在纸色上沿用已验证组合。
- 统计数字、表格、图注、章节头都用共享类，行高与字号没有页面级改写。

## 4. 响应式

已修，1440 / 390 均通过。

- 1440：六页 `scrollWidth = clientWidth = 1440`，无溢出元素。390：六页均为 390/390。
- 已修：`index.html` 在 390 下 `scrollWidth` 曾为 410。根因是 `.chart-source` 的长路径不换行；已在 `assets/site.css` 给它加 `overflow-wrap: anywhere`。另外 hero 的「在真实工程上改需求。」nowrap 段超出 0.5 px，已加 `.wrap-ok` 只在 ≤430 px 允许换行（`SWE-bench` 仍保持整词）。
- 已修：表格首列在 390 下退化成 1–2 字一行（「标准」被拆成「标/准」）。`assets/site.css` 给 `tbody th` 与首列 `td` 加 `min-width: 6.5em`；`novelty.html` 的 25 条对照表加 `min-width: 780px`；`case-dexterous.html` 的参考解表在移动端改为表宽自适应并把路径字号降到 12px，三列都能看全。
- 通过：宽表、Sankey、窗口示意图都在容器内横向滚动，上方有 `.scroll-hint`；没有页面级横向滚动。整页截图在 1440 与 390 各看过一遍，无文字压图、无图注丢字、无导航挤成一坨。
- 边界：320 px（低于规范写明的 390 设计下限）仍有 3 处轻微溢出（`table-mini` 与页脚栏）。不在本次要求的两档内，未改，记录在此。

## 5. 可读性

通过。

- 正文 `--ink-2` 对纸底 7.24:1；图注 13px、对纸底 7.24:1；muted 4.79:1；橙 4.88:1；深色 band 正文 8.94:1、深色橙 6.20:1、深色图注 5.94:1。均达到或超过 4.5:1（大字号 3:1）。
- 图注统一 13px（≥12px）；表格标签 10.5px mono 属规范里的微标签，不是图注。
- 按钮、正文链接、`link-arrow`、锚点按钮都有可见样式与 `:focus-visible`；脚注上标为橙色小号，可见但不作主链接。

## 6. 性能

通过。

- 单页图片总重：index 1.19 MB、novelty 0.25 MB、taste 0、dexterous 2.36 MB、mid 0.55 MB、rollouts 0.20 MB，均 ≤2.5 MB。dexterous 最接近上限，未压图。
- 所有 `img` 都有 `width`/`height`/`alt`；首屏 hero 之外都加了 `loading="lazy"`（index 4 张、novelty 1 张、dexterous 5 张、mid 2 张、rollouts 1 张；hero 保持 eager）。

## 7. 无障碍

通过。

- 六页都有 `lang="zh-CN"`、`<title>`、`meta name="description"`、唯一的 `h1`，标题层级不跳级。
- 所有图片有 alt；正文图都在 `figure` + `figcaption` 里（`figure.pullquote` 不配图，正常）。
- nav 是真实链接，可用 Tab 逐项到达，并有 `aria-label="本页导航"`；有「跳到正文」skip-link；锚点复制是 `<button>`。

## 8. 事实口吻

已修。

- `novelty.html` 的 8 处「已发布」全部改为「在册」（含 hero meta、stat 标签、h2、产能表 chip、表注与脚注）；口径统一为「130 在册 / 39 在建 / 300 目标（计划，不是承诺）」。全站「已发布」「认证」已清零。
- `taste.html` 第 08 节的「不写『已认证』」改为「不下结论」「不写『已通过外部复核』」，仍明确：领域 PhD 复核盘上没有书面记录，不能写成已完成。
- endorsement 段只写 PCB-Bench（ICLR 2026）通讯作者与同文作者，明写出版物页未印单位、没有公开表态记录，不声称指导或背书。

## 9. 绝对路径

通过。

- 六页 HTML 里没有 `file://`、`/Users/`、`/Volumes/`、`localhost`、`127.0.0.1`，全部相对路径。`assets/img/MANIFEST.md` 里保留了 `/Users/qly/...` 的源文件路径（文档，不是页面），按只读资料对待。

## 10. 站点检查

通过。

- `scripts/check_site.py`：`检查通过：45 个案例，173 个 HTML；数据、资源、站内链接、生成结果、案例数量和报告 manifest 一致。`
- 补充校验：六页 HTML 标签闭合、无重复 id、CSS 花括号配平；Chrome headless 用 CDP 真实 1440×900 与 390×844 视口截图（命令行 `--window-size=390` 会被夹到 500，未采用）。

## 遗留

1. 320 px 三处轻微溢出，低于规范下限 390，未改。
2. `case-dexterous.html` 参考解表在 390 下三个路径会按字符断行（已把路径字号降到 12px，换行仍碎）。这是「三列全可见」与「路径完整换行」之间的取舍，选了前者。
3. `taste.html` 的 73.31、`novelty.html` 的段数、`taste.html` 台账实测量不在 `content.json`，均已在脚注给出文件出处；未为凑字段改写 content.json。
4. 审计期间站点仍被另一进程改动（content.json、novelty、两个新增案例页）。若之后继续改这六页，需重新跑链接、数字与 390 截图；`check_site.py` 可作第一道门。
