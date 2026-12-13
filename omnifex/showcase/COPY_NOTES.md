# 文案终检记录（2026-12-13）

结论：八页里用户点名的那类话（“每张卡只留外行也看得懂的一句话和一个数字”）已经不在页面上；这一轮又清掉了剩下的“本页 / 盘上 / 站上 / 换一句话 / 一起 check”和四处“不是……而是”。数字一个没改，结构、nav、pager、图片、类名都和上一版一致。

## 扫描范围与结果

对象：`showcase/` 下 8 个页面（index、novelty、taste、rollouts、case-dexterous、case-mid、case-pifinder、case-pwrman）、`assets/*.json`、`assets/*.js`、两个脚手架页（`_template.html`、`_kitchen-sink.html`）。

词表：不是…而是、不只是…更是、本页、盘上、站上、外行也看得懂、每张卡只留、值得注意的是、本质上、换句话说、综上所述、首先、其次、最后。

改完再扫一遍，全部命中 0。命中位置和处理逐条列在下面。

## 改了哪些页

index.html
- `一起 check。` → `一起核对。`；`一起 check taste 判据…` → `一起核对 taste 判据…`。中文句子里夹英文动词是上一版人工化时留下的。
- 节拍说明改成要求的写法：`Gemini 造题记录：单日 80 题；造题节拍，不是发布量。`（原来多一个“这是”）。
- CSS 注释 `本页专属` → `页面专属`。

novelty.html
- 产能表里 `~80` 改 `80`，两处表注同步去掉波浪号。这不是改值，是把原来的“约 80”收成记录的 80。
- `日产节拍只有 Gemini 的造题记录` → `造题节拍只有 Gemini 的记录`。
- `aria-label="本页导航"` → `页面导航`；CSS 注释同上。

taste.html
- 公式说明删掉“换成一句话：”。“每项卫生按档扣分，α 越大扣得越狠；全干净时乘子为 1，扣得再多也停在 0.40。” 事实不变。

rollouts.html / case-mid.html / case-pifinder.html / case-pwrman.html
- 页脚目录标签 `本页` → `目录`（index 上一版已经改过，这四页补齐）。
- `aria-label="本页导航"` → `页面导航`。
- case-mid：`定档记录只有一句话：…` → `定档记录：…`；HTML 注释里的“一句话收尾”改成“收尾”。

case-dexterous.html
- 只改 CSS 注释里的“本页专属”。

assets/content.json、content.js、case-pifinder.json、case-pwrman.json、papers.json
- `本页` 3 处 → `这里` / 去掉；`盘上` 8 处 → `没有留档` / `没有` / `只剩`；`站上` 2 处 → `页面`。
- 三处“不是……而是”改写：
  - `多数失败不是合法性被拒，而是电气不达标` → `多数失败与合法性无关，问题出在电气不达标`。
  - `判分器量的不是'限流写得好不好'，而是这块板…` → `判分器量的是这块板…，与限流代码写得好不好无关`。
  - `指的不是没有文件，而是没有…这条闭环` → `指的是缺少…这条闭环`。
- `rate_note` 与页面统一成“单日 80 题；造题节拍，不是发布量”。`content.js` 按 `content.json` 重新生成，JSON 全部重新解析过。

脚手架页（不进八页导航，但会被直接访问）
- `_template.html`：注释里“本页 / 一句话说明本页…”改成“页面”。
- `_kitchen-sink.html`：`本页有六节` → `这页有六节`、`本页目录` → `页面目录`；示例句“问题不是画错尺寸，而是…”改成“最常见的问题，是把三根手指当成一根「平均手指」，尺寸通常没画错”；“先…再…最后给出处”去掉“最后”。

CONTENT_NOTES.md 第 71 行“失败可被外行看懂”改成“失败看得懂”。

## 数字核对

每页抽 8 个，对 `assets/content.json` 或页面脚注；没有发现被改动、需要改回的数。和 12-13 08:00 那版（21e10fe）逐页比对数字 token，八页一个没少一个没多；只有 index 少了 D5012 / 18650 / 2024 / 2027 / 20261207 五个 token，那是上一提交删“团队”一节带走的。

抽检的 8 个/页

| 页 | 抽的数字 | 结果 |
|---|---|---|
| index | 130、1,568、778、40/34/31/17/8、54.85、833、39（26/11/1/1）、18.4 | 与 content.json#hero、#novelty.counts、#scale.pipeline、#rollouts 一致 |
| novelty | 25、22+3、3.29、1.69、4,370、480、372、300、80 | `papers` 25 条（22 硬件 + 3 软件）由 #papers 现数；比例见 #gap.ratios |
| taste | 30（8/21/1）、11、0.35/0.65、0.40、54.85、48.17/46.21/30.96/20.86、14.2、29 | #taste35 全对应；8/21/1 由 hygiene 的 category 现数 |
| rollouts | 40、38、7、31、21、66.3/40.7、25.6、13.25、62.2 | #rollouts 一致；6/35=17.1% 见 pass_note |
| case-dexterous | 16+12、33、13/13、9/13、3.27、264.8、53.7、285.3 | #cases.dexterous 一致 |
| case-mid | 16/15、30.9、1.475、31.6456、92.6076、63.0378、1085.4/1341.7、80.63 | #cases.mid 一致 |
| case-pifinder | 6/6、4/6、0.8845、129.2/186.0、250.19/399.76、56.8、21、163.8 | #cases.pifinder 一致；8,665 / 9,874 / 4,275 三个采样点数在脚注 2、5 |
| case-pwrman | 9/9、4/9、88.744、43.72、5.45/8、0.92、30.83、3048 | #cases.pwrman 一致 |

两个数不在 content.json，但页面脚注给得出：taste 的 `73.31`（3.5 之前的旧口径均值，脚注 2 指向 summary_130_t35.json）和卫生三档的 8/21/1（由 hygiene 列表现数，脚注 1 指向 taste_rows.py）。两者上一版就有，本轮没动。

80 题/日：index、novelty 表、content.json 三处现在都是“Gemini 造题记录：单日 80 题（道）；造题节拍，不是发布量”。全站搜“未核实”“盘上找不到出处”，0 命中。

## 结构

- 八页 pager 链完整：index → novelty → taste → rollouts → case-dexterous → case-mid → case-pifinder → case-pwrman → ../glider-routing/。每页 nav 6 个本节锚点，href 都能在页面里找到 id。
- 本地 href/src 0 断链；`/Users/`、`file://` 0 命中。
- 八页 `class` 属性集合与上一版完全一致（逐页 md5 比对），`<img>` 数量没变；改的都是文本和 aria-label。

## 截图

1440 宽和 390 宽各截 index、novelty、case-pwrman（另补 taste、case-mid 的 1440）。

- 1440：无溢出，标题、表格、图版正常。计数条要在截图时关掉动画（Chrome `--force-prefers-reduced-motion`），否则会停在 80 / 970 这种中间值；真人打开 0.76 秒后是 130 / 1,568。
- 390：headless Chrome 的窗口最小 500 px，直接 `--window-size=390` 会截出 500 宽的版面再裁掉右边，看着像溢出，其实是假象。改用 390 px 的 iframe 容器截，页面 scrollWidth=390，没有横向溢出；三格数字条、档案表、图片都按单列排，正文正常断行。
- 剩下的两个“溢出”是设计如此：顶部 nav 在 390 宽下横向滚动（容器 `overflow-x:auto`，最后一项被截半）；宽表在 `.tablewrap` 里横滚，页面上有“横向滑动查看全部列”的提示。
- 唯一不够好看的是 index 的 H1 在 390 断在“在真 / 实工程”，中文按字断行，没有溢出。

## 还没改的

- index 01 节写“参与院校：中山大学、上海交通大学及合作院校”，content.json 的 `endorsement.institutions` 也只写了“参与单位”，没有出处。同页 taste 第 08 节还写着领域 PhD 复核“目前没有书面记录”“无书面记录”，两页口径不一致。这两处是 12-13 人工化那次加的，本轮没动，等确认后再统一。
- 两个未入库的图：`assets/img/cases/glider-board.png`、`glider-compare.png` 是 untracked，页面没引用，没处理。
- `_template.html`、`_kitchen-sink.html` 仍是脚手架，不在八页里，也没链进任何页面；本轮只把词清掉，没有按正式页面重写。
