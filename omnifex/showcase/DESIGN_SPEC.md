# Omnifex 展示站 · 视觉系统规范

2026-12-13 · 适用 6 个页面 · 源文件 `assets/theme.css`、`assets/site.css`、`assets/site.js`

## 0. 结论

方向是「工程档案 × 仪器面板」：纸色底、墨色字、一个红铅笔橙、发丝线、等宽小标签、大数字、图版编号，以及整幅深色 band 放渲染和结果数字。所有页面只使用这份 token 和类，不新增颜色、字号、线宽。

三条判断：

- **一个信号色。** 橙只标「需要停一下看」的位置：章节号、图版号、强调数字、未通过状态。正文链接默认墨色下划线，悬停才变橙。
- **深色是图版，不是暗黑模式。** 整页没有主题切换。深色 band 只放渲染、对比数字和一处引语，里面不再嵌套浅色卡片。
- **数字是内容。** 统计数字、图注、表格用等宽和 tabular 数字，单位小一号。不做渐变、玻璃、发光、阴影，也不做居中大标题加三张卡的 SaaS 落地页。

为什么不是杂志或博物馆：Omnifex 的读者要看「改了什么、判分器量到什么、怎么复核」，不是看产品营销。档案提供编号、规则、出处和纸感；仪器提供等宽读数、单位和状态。衬线大标题会把页面推向展览图录，和「可判分」的证据感相反。

## 1. 参考与取舍

检索日期 2026-12-13。以下 8 条只取可执行的数值和做法，不取风格口号。

| 来源 | 具体做法 | 本系统取什么 |
|---|---|---|
| A2A 品牌与网站（Pentagram，2025） | 全站只用一款无衬线的一个字重；不用渐变、阴影、发光；表现力靠字号、留白和网格，而不是装饰。 | 两个字族封顶（正文 sans + 功能 mono），权重只用 400/500/600；不用任何阴影、发光、渐变。不取真正的单字重，因为标签和数据需要 mono 这一条功能通道。 |
| Swiss editorial system（12 列规范） | 12 列、24px gutter、8px 基线；11px 小标签大写字距；表头 11px 大写；表格行高 48px；区块顶线 2px；圆角 0；无阴影；90% 黑白加一个强调色；提示条 4px 左边线。 | 12 列 + 24px gutter、8px 间距表、11px 等宽标签、2px 章节顶线、2px 圆角。提示条改成更细的 2px 左边线，和发丝线体系一致。不取 48px 表行和纯黑白，前者太松，后者不适合暖纸。 |
| USWDS typography（美国联邦设计系统） | 正文最小 16px，measure 66ch；大写或小标签加 0.04–0.08em 字距；展示字用负字距。 | 正文 17/1.75（移动 16/1.75）、measure 68ch；标签 +0.12em；展示字 -0.025em。68ch 在 17px 下约 37 个汉字，正好是中文舒适行宽。 |
| Canadian Museum for Human Rights 图形标准 | 说明文字分 title + body 两级；正文不超过 60 词，图注不超过 17 词；同一展签内层级固定。 | 图注固定三段：图版号 / 标题加 1–2 句说明 / 来源；图注说明控制在 60 个汉字内。caption 13px、正文 17px 的层级固定。不取 24–30pt 的展签字号，屏幕上太大。 |
| ISA-101 HMI 标准 | 中性灰占 20–60% 明度；颜色只给异常（红 = critical，琥珀 = warning）；数字用等宽或表格数字；单位与数值之间不换行；数值放在对象旁；1 m 观看 14–18pt。 | 纸、墨、灰承担 95% 的界面，橙只给异常和重点；数字全部 tabular；单位 12px muted，与数值 baseline 对齐；状态同时有文字和方块。不取深色 HMI 底，深色只用于图版 band。 |
| IAL Annual Report 2025 | 开篇「at a glance」数字组；章节分隔用大号编号 + 短标题 + 一张图；案例固定结构（背景 / 做了什么 / 结果）；编号 callout。 | hero 后的 stat-row；章节号 01/02；固定的「图版—数据—流程」段式；编号脚注。不取年报的彩色章节页。 |
| FT Visual & Data Journalism | 图表就是故事：图内直接标注，少用图例；类别在左、数值在右；图下给 source line；开头一句 how to read。 | 单系列直接标值；图注给读法；source 行 10.5px mono；每张图有表格视图。不取报纸的衬线正文。 |
| GSA identity（Pentagram） | 等宽感的展示字加语义色（coral = 错误，aqua = 正向）。 | 等宽标签加语义状态色（pass / fail / warn），状态带文字和方块，不让颜色单独表意。不取双色语义，我们只保留一个橙加低饱和状态色。 |

取舍总结：

- 取「档案」的编号、规则、出处、纸感；取「仪器」的等宽读数、单位、状态；不取「博物馆」的衬线大标题和展签；不取「SaaS」的居中标题、三卡、大圆角、阴影和渐变。
- 视觉密度：一屏最多一个大数字组加一张图；章节之间用 56–104px 的空白分隔，不用卡片堆叠。
- 所有装饰都必须有信息功能：线是分隔，编号是顺序，颜色是例外。

## 2. 颜色 token

所有颜色定义在 `assets/theme.css` 的 `:root`。页面不能新增 hex，也不能用 `color-mix()` 或内联颜色（图表的数据编码除外，见第 6 节）。

| token | 值 | 用途 | 对比度 |
|---|---|---|---|
| `--paper` | `#F2F0E9` | 页面纸色底 | 与 ink 15.53:1 |
| `--paper-2` | `#F7F5EF` | 图版底、图表表面 | 与 ink 15.9:1 |
| `--paper-3` | `#EAE7DD` | 下沉块、表头、进度轨 | 与 ink 14.3:1 |
| `--ink` | `#161917` | 标题、主文字 | 15.53:1 |
| `--ink-2` | `#4A504C` | 正文 | 7.24:1 |
| `--ink-3` | `#656B66` | 图注、次级文字 | 4.79:1 |
| `--rule` | `#D7D3C7` | 1px 发丝线 | 非文字，1.31:1 |
| `--rule-2` | `#A9A79A` | 强发丝线、下划线 | 非文字 |
| `--signal` | `#B7410E` | 唯一强调色 | 4.88:1 |
| `--signal-ink` | `#A6390C` | 信号色底上的小字 | 5.21:1 |
| `--signal-soft` | `#F2E3D6` | callout 底、强调行 | 与 ink 6.58:1 |
| `--on-signal` | `#FFFFFF` | 橙底上的文字 | 5.56:1 |
| `--pass` | `#1E6B4A` | 通过 | 5.65:1 |
| `--fail` | `#A3261B` | 未通过 | 6.46:1 |
| `--warn` | `#8A5A00` | 待核 | 5.20:1 |

深色 band 用另一组 token，由 `.band--ink` 一次替换：

| token | 值 | 用途 | 对比度 |
|---|---|---|---|
| `--band` | `#15181A` | 深色图版底 | 与 band-ink 14.94:1 |
| `--band-2` | `#1D2122` | 深色内的抬升面 |  |
| `--band-ink` | `#EDEBE3` | 深色主文字 | 14.94:1 |
| `--band-copy` | `#B9B8AE` | 深色正文 | 8.94:1 |
| `--band-muted` | `#93968F` | 深色图注 | 5.94:1 |
| `--band-rule` | `#303534` | 深色发丝线 | 非文字 |
| `--band-rule-2` | `#4A5052` | 深色强线 | 非文字 |
| `--band-signal` | `#F2733E` | 深色里的橙 | 6.20:1 |
| `--band-signal-soft` | `#34211A` | 深色 callout 底 | 与 band-copy 7.64:1 |

规则：

- 橙在一屏最多 3 处：一个章节号、一个强调数字、一个未通过状态。超过就说明重点不明确。
- 状态色只给 pass / fail / warn，必须带文字；`chip` 里再加一个 6px 方块。颜色不能单独表意。
- 表格强调行用 `--signal-soft` 底，不改变文字颜色。
- 深色 band 里不再嵌套浅色卡片；需要白底渲染时用 `.figure--plate` 的白色图版。

### 2.1 图表色

| 用途 | token | 亮色 | 深色 band |
|---|---|---|---|
| 系列 1 | `--s1` | `#B7410E` | `#F2733E` |
| 系列 2 | `--s2` | `#1F6FAE` | `#4E9FD8` |
| 系列 3 | `--s3` | `#0B7A4B` | `#3DA877` |
| 系列 4 | `--s4` | `#6A4CE2` | `#A98BDD` |
| 系列 5 | `--s5` | `#8A5A00` | `#C08A32` |
| 顺序色 1–5 | `--seq-1…5` | `#E39A6E` `#D47542` `#B84A18` `#8E3211` `#5E2208` | 4 档：`#E8AC85` `#E0743F` `#BD4E1D` `#843616` |
| 网格线 | `--chart-grid` | `#E2DED2` | `#2B3031` |
| 轴线 | `--chart-axis` | `#C9C5B8` | `#454B4B` |
| 弱化系列 | `--chart-deemph` | `#7E837C` | `#6F7570` |
| 图表表面 | `--chart-surface` | `#F7F5EF` | `#1D2122` |

校验结果（运行 `scripts/validate_palette.js`，亮色表面 `#F2F0E9`，深色表面 `#15181A`）：

- 亮色 5 色相邻检查通过：最差相邻 CVD ΔE 16.0（绿 ↔ 蓝），常视觉 17.1，5 色对表面都 ≥3:1。
- 深色 5 色相邻检查通过：最差相邻 CVD ΔE 14.0（紫 ↔ 绿），常视觉 15.8，5 色对表面都 ≥3:1。
- 前 3 色全对检查通过（亮色和深色）；5 色全对不通过：亮色最差「赭 ↔ 橙」常视觉 9.8、CVD 2.1；深色最差「紫 ↔ 蓝」CVD 2.4。所以**无标签的全对比较图（散点、气泡、地图、小多图）最多 3 色**，更多就并成「其他」或分面。
- 顺序色 5 档通过 ordinal 检查：亮度单调、相邻 ΔL ≥ 0.06、最浅端 2.02:1、单一色相（色相跨度 13°）。深色 4 档通过。

## 3. 字体与排版

```css
--font-sans: "Instrument Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
--font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
```

- **Instrument Sans**：中性 grotesque，字母略窄，400–700 可变字重，不是到处都在用的 Inter。它和 PingFang SC 的灰度接近，放在中文旁边不抢。名字本身也贴合「仪器面板」。
- **IBM Plex Mono**：工程出身，0/O、1/l 清楚，天然 tabular。10.5–11px 加 0.12em 字距后像仪表标签，不像代码。
- **两个拉丁字族封顶。** 中文走系统栈 PingFang SC / Noto Sans SC / Microsoft YaHei。不使用衬线：档案感来自纸色、发丝线、编号和规则，不靠一个展示衬线；衬线会把页面推向展览图录，削弱「判分」。
- 中文正文 17px / 1.75，移动 16px / 1.75。measure 68ch（约 37 个汉字）。英文微标签才用 uppercase；中文没有大写，只保留字距。
- 标题用 600，不加字重到 700；中文 faux bold 会糊。数字用 500/600 等宽，单位 12px。

| 角色 | 字号 | 行高 | 字距 | 字重 | 颜色 |
|---|---|---|---|---|---|
| 展示 h1 | `clamp(38px, 5.2vw, 72px)` | 1.08 | -0.025em | 600 | ink |
| 章节 h2 | `clamp(28px, 2.7vw, 38px)` | 1.22 | -0.015em | 600 | ink |
| 小节 h3 | 22px（移动 20） | 1.38 | -0.01em | 600 | ink |
| 导语 lead | 19px（移动 17） | 1.68 | -0.005em | 400 | ink-2 |
| 正文 | 17px（移动 16） | 1.75 | 0 | 400 | ink-2 |
| 图注 / 小字 | 13px | 1.65 | 0 | 400 | ink-2 / ink-3 |
| 微标签 | 10.5–11px mono | 1.45 | +0.12em | 500 | ink-3 |
| 统计数字 | `clamp(38px, 4.2vw, 56px)` | 1.0 | -0.035em | 500 mono | ink |
| 表格正文 | 14.5px | 1.5 | 0 | 400/500 | ink-2 / ink |

统计数字用等宽是仪器面板的选择，和通用图表规范里「大数字用比例数字」相反。这里的数字是读数，需要位数稳定；正文和标题里的数字不套用这一条。

## 4. 版式与布局

- 1440：左右 gutter 96px，内容 1248px，12 列，列间距 24px。
- 1024：列间距 20px，3–5 列块跨 6 列。
- 760：6 列网格，gutter 20px，正文 16px。
- 390：内容 350px，单列为主；这是设计下限，不假设更窄。
- 垂直节奏 8px 表：4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 / 96 / 128。
- section 上下 padding `clamp(56px, 7vw, 104px)`。band 之间用 1px 发丝线，不用阴影。
- 正文 measure 68ch；导语 36em；图注 62ch。
- 章节头：编号列 56–88px + 24px 间距 + 标题 + 右侧 meta。760 以下折成单列。
- 图注：7ch 图版号 + 1fr 标题正文 + auto 来源；760 以下折成单列。
- 圆角最大 2px；线宽只有 1px 和 2px；没有阴影。
- 任何宽块（表格、Sankey）在移动端只能在容器内横向滚动，不能撑宽页面；上方必须有 `.scroll-hint`。

深色 band 的规则：

- 一页最多两段，且不要相邻。
- 只放渲染、对比数字、一处引语或一条规则说明。
- 深色里的图版用白底 `.figure--plate`，避免深色给零件边缘染色。
- 深色里的正文仍是 16–17px / 1.75，measure 不变。

## 5. 组件契约

完整示例见 `_kitchen-sink.html`；页面骨架见 `_template.html`。下面只列类名、结构和硬规则。

### 5.1 导航 `site-nav`

```html
<header class="site-nav">
  <div class="wrap nav-inner">
    <a class="brand" href="../"><span class="brand-mark"></span><span class="brand-name">OMNIFEX</span><span class="brand-sub">工程档案</span></a>
    <nav class="nav-links" aria-label="本页导航">
      <a href="#overview" data-nav-link>概览</a>
    </nav>
    <div class="nav-meta">2026.12</div>
  </div>
</header>
```

- sticky 顶部，纸色底，1px 下边线。当前项由 JS 加 `aria-current="true"`，显示 1px 橙下划线。
- 390 下隐藏 `brand-sub` 和 `nav-meta`，链接可横向滚动；不要改成汉堡菜单（本系统没有抽屉）。
- 每页最多 6 个导航项，对应页面内的 4–6 个 section。

### 5.2 Hero 与档案卡 `hero / hero-plate`

```html
<section class="band hero" id="overview" data-section>
  <div class="wrap hero-grid">
    <div class="hero-main">
      <div class="hero-kicker"><span class="kicker">工程档案 / DOSSIER</span><span class="hero-kicker-rule"></span><span class="label">第 01 页</span></div>
      <h1>一句话结论，不是栏目名。</h1>
      <p class="hero-lead">2–3 句导语，120 个汉字以内。</p>
      <div class="hero-meta"><span>题目 <b>130</b></span></div>
    </div>
    <aside class="hero-plate" aria-label="档案信息">
      <div class="plate-head"><span>档案 / DOSSIER</span><span>OX-2026-01</span></div>
      <dl class="plate-list"><div><dt>范围</dt><dd>PCB · CAD · 固件 · 联合</dd></div></dl>
      <p class="plate-note">所有数值可在页脚引用的文件里复核。</p>
    </aside>
  </div>
</section>
```

- 8/4 分栏，plate 与 hero 底部对齐；1024 以下堆叠，plate 最宽 520px。
- h1 最多两行到三行；不要用 `<br>` 硬断行（模板里的 `<br>` 只是占位示例）。
- plate 顶部 2px 墨线，内部 1px 行线；最多 5 行。

### 5.3 章节头 `section-head`

```html
<div class="section-head">
  <div class="section-no">01 / PLATES</div>
  <div>
    <div class="section-kicker">图版</div>
    <div class="section-title">
      <h2>一节一个结论</h2>
      <button class="anchor" data-anchor="plates" aria-label="复制本节链接">#</button>
      <span class="copy-note" role="status" aria-live="polite"></span>
    </div>
  </div>
  <div class="section-meta">图 01–03</div>
</div>
```

- 顶部 2px 墨线；编号用 mono 橙；kicker 用 mono muted。
- `data-anchor` 必须等于 section 的 id；点击复制当前 URL 加锚点，并显示「链接已复制 / 复制失败」。
- 右侧 meta 写图号、日期或数量，不写形容词。

### 5.4 目录 `toc`

```html
<nav class="toc" aria-label="本页目录">
  <a href="#plates" data-toc-link><span class="toc-no">02</span><span class="toc-title">图版</span><span class="toc-meta">图 01</span></a>
</nav>
```

- 顶部 2px 墨线，每行 1px 下边线；编号橙，右侧 meta mono。
- 760 以下隐藏 meta，保留编号和标题。
- 当前项由 JS 加 `aria-current`，编号和标题变橙。

### 5.5 导语与正文 `lead / prose`

- `lead` 19px / 1.68，最大 36em；只放一段，开头不要重复标题。
- `prose` 内 `p` 最大 68ch；`ul` 用 6px 橙横线做项目符号，`ol` 用 `01` 编号。
- 链接默认墨色下划线，悬停橙；不要给正文链接加底色。
- 段落之间 1.05em；标题前 2.1em。

### 5.6 图版 `figure / figcap`

```html
<figure class="figure figure--plate">
  <div class="figure-media"><img src="..." width="1500" height="775" alt="..."></div>
  <figcaption class="figcap">
    <span class="figcap-no">图 01</span>
    <div class="figcap-body"><b>标题写看到什么</b><p>条件、颜色含义、省略了什么。</p></div>
    <span class="figcap-credit">GT / REFERENCE</span>
  </figcaption>
</figure>
```

- `.figure--plate` 用白底和 10–28px 内边距，适合白底渲染；普通图用 `paper-3` 底。
- 图注固定三段；图版号在本页连续，不跨页。
- 图注说明 ≤60 个汉字；必须写条件，不只写「见图」。
- 图片必须有 `width` / `height` / `alt`；不要用背景图承载内容。

### 5.7 数字条 `stat-row / stat`

```html
<div class="stat-row">
  <div class="stat">
    <div class="stat-label">在册题目</div>
    <div class="stat-value"><span data-count="130">130</span><span class="stat-unit">道</span></div>
    <p class="stat-note">一句话口径。</p>
  </div>
</div>
```

- 4 列，1px 间隙当分隔线；900 以下 2 列。
- 数字用 mono 38–56px；单位 12px muted；label 10.5px mono。
- `data-count` 数字滚动，`data-decimals` 控制小数，`data-suffix` 加 `%` 等；HTML 里保留最终值，禁用 JS 或减动效时直接显示。
- 第一格左边距为 0，与正文左对齐；末格右边距为 0。

### 5.8 数据表 `tablewrap`

- 顶部 2px 墨线，底部 1px；表头 10.5px mono 大写；数值列 `.num` 右对齐、tabular。
- 行用 1px 上边线，不画竖线；hover 用 `paper-3`。
- 强调行 `.is-em` 用 `signal-soft` 底。
- 760 以下表格在容器内横向滚动，上方放 `<p class="scroll-hint mb-2">横向滑动查看全部列</p>`。
- 表格必须有 `<thead>` 和行标题 `<th scope="row">`（本系统用 `tbody th`）。

### 5.9 标签 `chip`

- 高 22px，1px 边框，2px 圆角，10.5px mono 大写，+0.08em。
- 变体：`chip--signal`（橙）、`chip--solid`（墨底）、`chip--quiet`（灰底无框）、`chip--pass` / `--fail` / `--warn`。
- 状态 chip 必须带 `<i></i>` 方块和文字；不要只用颜色。
- 一屏最多 3 个橙色 chip；普通分类用默认或 quiet。

### 5.10 提示条 `callout`

```html
<div class="callout">
  <div class="callout-label">判分规则 / NOTE</div>
  <p>会改变结论的规则放这里。</p>
</div>
```

- 2px 左边线，`signal-soft` 底；一般提示用 `.callout--ink`（墨线 + `paper-3` 底）。
- 一段最多两处；不要每节都放。
- 标签用 `signal-ink`（5.2:1），不要用纯橙小字放在橙底上。

### 5.11 引语 `pullquote`

- 顶部 2px 墨线，引语 21–27px / 1.48 / 500，最大 30em；出处 10.5px mono 大写。
- 只放一句原话；不要加装饰引号或大号引号图形。

### 5.12 流程 `flow / flow-split`

```html
<div class="flow" role="group" aria-label="主流程">
  <div class="flow-node"><span class="flow-no">01</span><b>需求书</b><small>task.md</small></div>
  <div class="flow-arrow" aria-hidden="true"></div>
  <div class="flow-node">...</div>
</div>
```

- 横向等宽节点，节点顶线 2px；箭头是 mono `→`，900 以下变竖向 `↓`。
- 分支用 `.flow-split` 单独一行，标签「分支 / OUTCOME」，两列；不要画回主链的环。
- 节点文字：编号、名称、一行 mono 注脚；不要写完整句子。

### 5.13 Sankey 容器 `sankey-frame`

```html
<figure class="sankey-frame">
  <div class="sankey-head"><span class="sankey-title">PCB 40 道 · 二级类型 → 难度</span><div class="legend">…</div></div>
  <div class="scroll-hint scroll-hint--inset">左右滑动查看完整图版</div>
  <div class="sankey-body"><svg class="sankey" …></svg></div>
  <figcaption class="figcap">…</figcaption>
</figure>
```

- 1px 框，`paper-2` 底；头部 1px 下边线；图区 12–24px 内边距。
- SVG `viewBox="0 0 1000 340"`，`min-width: 680px`，移动端在 `.sankey-body` 内滚动并显示提示。
- 节点条 10px；流带 18% 不透明度；节点文字用纸色描边（paint-order）保证压在流带上可读。
- 颜色规则见 6.6：Sankey 用 3 色 + 灰色「其他」，每个节点都有文字；不要用纯色块承担唯一识别。

### 5.14 对照 `compare`

- 两列，中间 1px 竖线；顶部 2px 墨线，底部 1px。
- 每列：名称 + chip、1–2 段正文、一行 mono 结果。
- 760 以下堆叠，竖线改成横线。
- 对照只能是同条件的两份交付；不同条件必须写进图注或正文。

### 5.15 卡片网格 `card-grid`

- 3 列，1px 间隙当分隔线，顶部 2px 墨线；不是浮起的卡片，没有阴影和大圆角。
- 每卡：编号 / 标题 / 1–2 句 / 底部 mono meta。
- 900 以下单列，左右内边距归零。

### 5.16 脚注 `footnotes`

- 顶部 1px 线；编号 2.5ch + 正文两列；`↩` 放在正文末尾，不放到行尾。
- 正文用 `<sup class="fn"><a href="#fn1" id="fnref1">1</a></sup>`；脚注 `li` 用 `id="fn1"`，回链 `#fnref1`。
- 出处写到文件、字段或行号；不要只写「见报告」。

### 5.17 翻页 `pager`

- 两列，上一页左、下一页右；顶部 1px 线；标题 15px，label 10.5px mono。
- 760 以下单列，下一页仍在下方；不要用大按钮。

### 5.18 图表小件 `chart / bar-list / data-disclosure / scroll-hint`

- 单系列条形图：`.bar-list` + `.bar-row` + `.bar-track` + `.bar-fill` + `.bar-value`，条高 10px，数据端 4px 圆角，值直接标在条端。
- 条宽用 inline `style="width: …%"`（数据编码），这是页面里唯一允许的 inline 样式；间距、颜色、字号一律用类。
- 轴：`.bar-axis` + `.bar-axis-line`，1px 轴线，0/20/40 这种整数刻度；不加网格线。
- 表格视图：`<details class="data-disclosure"><summary>表格视图</summary>…</details>`，每个图都要有。
- 横向滚动提示：`.scroll-hint`，760 以下显示；不要用它替代表格视图。

### 5.19 按钮与链接 `btn / link-arrow / band-switch`

- 按钮高 34px，1px 边框，2px 圆角，10.5px mono 大写；hover 反相（墨底纸字），橙按钮 hover 橙底白字。
- 正文行动链接用 `.link-arrow`，橙色带下划线；不要做成胶囊按钮。
- `.band-switch` 只是样张里的深色演示开关，正式页面不要放；正式深色 band 是静态 `.band--ink`。

### 5.20 页脚 `site-footer`

- 深色底，三列：品牌 + 一句话 / 本页链接 / 项目链接；底部 1px 线加 mono 法务行。
- 900 以下两列，560 以下单列。
- 页脚不放大标题、不放社交图标；只放必要链接和许可。

### 5.21 动效与交互

- 滚动出现：`data-reveal`，240ms，透明度 + 10px 位移，`cubic-bezier(.2,0,0,1)`；同一组用 `style="--i:1"` 做 40ms 级联，最多 4 级。不要弹跳、缩放、旋转。
- 数字滚动：`data-count`，760ms ease-out；减动效时直接显示最终值。
- 深色 band 切换：`data-band-toggle` 只用于 `_kitchen-sink.html` 演示；点击切换 `.band--ink` 并更新 `aria-pressed` 和状态文字。
- 锚点复制：`data-anchor`；成功显示「链接已复制」，失败显示「复制失败」。file:// 下剪贴板可能不可用，GitHub Pages 的 https 下正常。
- 当前导航：JS 按视口 34% 线选当前 section；导航和目录同时更新 `aria-current`。

## 6. 图表规则

### 6.1 先选形式，再选颜色

| 数据在做什么 | 用什么 | 不用 |
|---|---|---|
| 一个当前值 | stat tile / 大数字 | 单条柱状图 |
| 一组头条数字 | stat-row | 分组柱状图 |
| 一个比例对上限 | meter | 双切片饼图 |
| 比较大小 | 横向条形图，单色 | 每个分类一个颜色 |
| 区分系列 | 分组/堆叠/多线，分类色 | 按数值深浅上色（名义分类） |
| 一个系列是重点 | 强调（一个橙，其余灰） | 全部彩色 |
| 部分与整体 | 条形或堆叠条 | 环形图、饼图 |
| 前后对比 | dumbbell | 双轴 |

### 6.2 颜色职责

- 单系列：一个色（`--s1`），不要图例；标题说明画的是什么。
- 多系列：按固定顺序 `--s1…--s5`，不循环、不按排名重排；过滤后幸存系列保持原色。
- 顺序：单一色相，浅→深，用 `--seq-*`；不要彩虹。
- 发散：两个冷暖极 + 中性灰中点；本系统暂未使用。
- 状态：pass/fail/warn 固定，带文字/方块；不要当系列色。
- 文字永远用文字 token，不穿系列色；身份靠旁边的色块/线。

### 6.3 系列上限

- 相邻形式（柱、堆叠、线）最多 5 色，本系统 5 色相邻检查通过。
- 全对比较形式（散点、气泡、地图、小多图）最多 3 色；第 4 色起并成「其他」或分面。
- Sankey 的流可以在任意节点相邻，按全对比较对待：本页只用 3 色 + 灰色「其他」，每个节点有文字。
- 9 色永远不生成；尾部并成「其他」。

### 6.4 标记与标注

- 条形 ≤24px 高，本系统用 10px；数据端 4px 圆角，基线端方角。
- 线 2px，圆角连接；点 ≥8px，2px 表面色描边。
- 网格线 1px 实线，比表面深一档；不用虚线。
- 相邻填充之间 2px 表面色间隙；不要给标记描边来分隔。
- 直接标注要克制：标端点、极值或故事主角；不要每个点都标数字。
- ≥2 系列必须有图例；单系列不要图例框。
- 文字不压在太小的段里；放不下就移到条端或表格视图，不裁切。

### 6.5 表格视图与无障碍

- 每张图都有 `<details>` 表格视图；值不能只存在于 tooltip。
- 图有 `role="img"` 和一句 `aria-label`，把关键值写进去。
- 颜色对比：系列对表面 ≥3:1；文字 ≥4.5:1（大字号可 3:1）。
- 交互热区 ≥24px；本系统静态图为主，hover 只作增强。

### 6.6 Sankey 具体规则

- 左节点是总体，中间是二级类型，右侧是结果（难度/状态）。
- 节点条 10px，颜色只在中间节点；右侧结果节点用墨色。
- 流带 18% 不透明度；不要用饱和色块铺满。
- 节点文字用纸色 3.5px 描边，压在流带上仍可读。
- 至少 3 个颜色时，必须有节点文字 + 图例；不能只靠颜色。
- 移动端 `min-width: 680px`，容器横向滚动，上方显示 `.scroll-hint`。

### 6.7 不要

- 双 Y 轴；两个量纲不同就画两张图或指数化。
- 名义分类按数值上色（把长度重复编码成颜色）。
- 超过 7 个需要区分的颜色类别；改用表格。
- 粗饱和色块、粗网格、虚线网格。
- 每个点都标数字；图例缺失。
- 用状态色当系列色，或反过来。
- 用 `overflow:hidden` 裁掉标签；放不下就换位置或进表格。

## 7. 页面组装

给后面 6 个页面 agent 的固定流程：

1. 复制 `_template.html` 到 `showcase/<slug>/index.html`。把 `assets/` 改成 `../assets/`；品牌和页脚链接按层级改：从 `showcase/<slug>/` 回 omnifex 根是 `../../`，回 showcase 根是 `../`。直接放在 `showcase/` 下则保持 `./` 和 `assets/`。
2. 改 `<title>`、`<meta name="description">`、hero 的 kicker / h1 / lead / meta；不要改 head 里的字体和 CSS 顺序。
3. 每页 4–6 个 `<section class="band" id="..." data-section>`；id 与导航 `href` 一一对应。第一个 section 是 hero，`id="overview"`。
4. 章节按「结论 → 图 → 数字 → 方法/流程 → 依据」排；不要先讲背景再给结论。
5. 每个数字带出处；演示数据要写明「演示用」。没有核实的地方明说，不要补一个看起来合理的数。
6. 图版编号在本页连续：图 01、图 02……；图注三段；白底渲染用 `.figure--plate`。
7. 深色 band 0–2 段，不相邻；只用 `.band--ink`，不要做整页暗色主题。
8. 表格和 Sankey 在移动端加 `.scroll-hint`；不要为了塞下而缩到 10px 以下。
9. 动效只给每节第一块加 `data-reveal`；同组最多 4 级 `--i`。不要给每个段落都加。
10. 页脚保留品牌、本页链接、项目链接和许可行；不要放社交图标或版权长文。

Do：

- 先写一句结论，再给证据；标题是判断，不是栏目名。
- 用编号、发丝线、等宽标签建立秩序。
- 让橙色只出现在需要停一下的地方。
- 图注写条件、颜色含义、省略内容。
- 数字带单位、口径、出处。

Don't：

- 紫蓝渐变、玻璃拟态、发光描边、彩色阴影。
- 居中大标题 + 三张等宽卡片 + 大圆角 + 图标。
- emoji 图标；用文字、编号或方块。
- 正文用 14px 以下；中文行高低于 1.7。
- 正文 measure 超过 68ch；一行超过 40 个汉字。
- 新增 hex、字号、线宽；页面 CSS 里写死颜色。
- 用颜色单独表达通过/失败；必须有文字。
- 把表格缩到看不清；用横向滚动和提示。

## 8. 自检记录

工具：Chrome headless 通过 CDP 设置真实 1440×900 和 390×844 视口（命令行 `--window-size=390` 会被 Chrome 夹到 500px，390 的截图会裁掉右侧，不能用）；`prefers-reduced-motion: reduce` 固定数字和出现动画；`Runtime.evaluate` 检查 `scrollWidth`、溢出元素、字体、图片、导航和交互。

结果：

- 1440：`scrollWidth = clientWidth = 1440`，没有溢出元素；页面高 8733px。
- 390：`scrollWidth = clientWidth = 390`，没有溢出元素；页面高 10889px。
- 字体加载：Instrument Sans 600 和 IBM Plex Mono 500 都为 true。
- 图片：两张图 `naturalWidth = 1500`，`complete = true`。
- 数字：130 / 1,568 / 40 / 18.4% / 9 / 13 / 3.27 / 264.8，减动效下为最终值。
- 导航和目录：首屏 `aria-current="true"` 在「概览」；滚动到 #data 时切到「数据」。
- 深色切换：点击后 `.band--ink` 移除、`aria-pressed=false`、状态文字变「纸色图版」；再点恢复。
- 锚点：点击 `#plates` 后 URL hash 变为 `#plates`；file:// 下剪贴板不可用，显示「复制失败」（https 下走 `navigator.clipboard`）。
- HTML：标签闭合、无重复 id、本地引用存在、图片都有 alt（模板两个品牌链接指向 `../`，正常）。
- 对比度：正文 7.24:1，muted 4.79:1，橙 4.88:1，橙底小字 5.21:1，深色正文 8.94:1，深色橙 6.20:1。

两轮修正：

- 第一轮：命令行 390 截图实际是 500px 视口裁到 390，导致「文本被截断」的假象；改用 CDP 真实 390 后确认无横向滚动。截图时数字停在动画 88%，改用减动效后确认最终值。
- 第一轮：两张渲染图自带 PPT 标题和来源行，和页面图注重复；裁掉标题和来源，只保留零件画面。图注接管说明。
- 第一轮：脚注回链在最右列，手机上离正文太远；改成正文末尾的行内 `↩`。组件区原本嵌在流程 section 里；改成独立 band。
- 第一轮：移动端表格和 Sankey 被裁切但没有提示；加 `.scroll-hint`，放在表格/图上方。Sankey 的 5 色全对检查不通过；改成 3 色 + 灰色「其他」，节点文字保留。

已知边界：

- 表格和 Sankey 在手机上仍需横向滑动。这是有意的数据密度取舍，不是页面溢出；提示已经给出。
- Google Fonts 是外部请求；字体没到时回落到系统 sans/mono，中文回落到 PingFang/Noto/YaHei，版面不塌但字宽会变。
- 等宽字体没有中文字形；mono 块里的中文会回落到 PingFang，不是等宽，所以中文不能按字符对齐。
- 锚点复制在 file:// 下可能失败；GitHub Pages 的 https 正常。
- 本系统没有暗色主题；深色只是图版 band。
- 图表是静态 HTML/SVG，没有 tooltip 层；每个图用直接标注和表格视图补足。若后续加交互图，按第 6 节加热区和 tooltip，但仍要保留表格视图。

## 9. 文件

```
showcase/
  assets/
    theme.css      token、reset、排版、布局原语
    site.css       共享组件
    site.js        nav 当前项、出现、数字、band 切换、锚点复制
    mark.svg       站点标记
    img/
      hackberry-gt-vs-base.jpg
      hackberry-neon-vs-reference.jpg
  _template.html   规范页面骨架
  _kitchen-sink.html  全部组件与真实内容样张
  DESIGN_SPEC.md   本文件
```

全部是原生 HTML/CSS/JS，无构建步骤、无 CDN 脚本、无 artifact 依赖，可直接由 GitHub Pages 发布。字体只来自 Google Fonts（Instrument Sans、IBM Plex Mono），图表和图片都在本地。
