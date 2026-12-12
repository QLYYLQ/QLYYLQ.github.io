# 图片配色表

2026-12-13 从 `assets/img/` 里的 37 张图算出来的，给设计系统挑 accent 用。

口径（都是 8 位 sRGB）：

- **背景**：图片四边一圈像素里出现最多的颜色。判断"这张图放在白底页面上会不会露一块底色"看这一列。
- **全图平均**：整张图所有像素的算术平均。
- **主体平均**：去掉与背景色差 < 40 的像素之后，主体的平均色。这是"这个物体大体是什么颜色"。
- **主色**：缩到 160 px 宽后做 6 色中位切分量化，去掉背景那一簇之后占比最大的一簇。真正能拿来当 accent 的是这一列。
- **主体占比** 取整数百分比（表里 50% 的原值是 49.7%），色值都是原值，没有四舍五入。
- 计算用 Pillow 13，脚本跑在项目 venv 里，源文件只读。

## 主图

| 文件 | 尺寸 | 背景 | 全图平均 | 主体平均 | 主色 | 主体占比 |
|---|---|---|---|---|---|---|
| `hero-hand-16x9.jpg` | 1600×900 | `#FBFCFE` | `#CFD1D3` | `#A7A9AB` | `#7F8082` | 48% |
| `hero-epaper-cutaway.jpg` | 1600×688 | `#FBFCFE` | `#CCCCCC` | `#A3A2A0` | `#6E6E6B` | 50% |
| `case-hand-start-iso.jpg` | 1600×1095 | `#EBEEF3` | `#BFC1C5` | `#929398` | `#7D7F84` | 52% |
| `case-hand-delivery-iso.jpg` | 1600×1095 | `#FBFCFE` | `#C8C9CC` | `#A3A4A7` | `#77797B` | 55% |
| `case-hand-top.jpg` | 1600×1095 | `#EBEEF3` | `#DEE0E4` | `#B0B2B6` | `#999CA1` | 29% |
| `case-pifinder-iso.jpg` | 1600×1095 | `#FBFCFE` | `#B8B9BB` | `#5D5D5E` | `#25282E` | 40% |
| `case-pifinder-baffle-below.jpg` | 1500×1200 | `#FBFCFE` | `#B3B5BA` | `#6D7077` | `#3B3E45` | 48% |
| `case-dummy-arm-iso.jpg` | 1600×1095 | `#EBEEF3` | `#D5D5D6` | `#7F7A75` | `#66605B` | 26% |
| `case-optics-tower.jpg` | 1600×1095 | `#FBFCFE` | `#D0D1D4` | `#7B7C7E` | `#565758` | 29% |
| `case-bearing-exploded.jpg` | 1600×1095 | `#FBFCFE` | `#D3D5D8` | `#75787C` | `#5B5D61` | 25% |
| `case-seal-stack.jpg` | 1600×1095 | `#EBEEF3` | `#9FA7AF` | `#576470` | `#44596C` | 53% |
| `case-chassis-reference.jpg` | 1600×1200 | `#FBFCFE` | `#E2D1C7` | `#C69676` | `#B0622D` | 38% |
| `case-chassis-upstream-flat.jpg` | 1600×1200 | `#FBFCFE` | `#D5D9DE` | `#A4AAB3` | `#7C8691` | 38% |
| `case-chassis-opus-2p5d.jpg` | 1600×1200 | `#FBFCFE` | `#CFD2D7` | `#979DA4` | `#666D77` | 40% |
| `case-pdu-reference.jpg` | 1600×894 | `#FFFFFF` | `#A4AA9D` | `#646D58` | `#4D5640` | 58% |
| `case-sheetmetal-door.jpg` | 1600×1095 | `#EBEEF3` | `#DEE2E8` | `#B6C0CC` | `#A3AFBD` | 34% |
| `case-keyboard-shells.jpg` | 1600×1095 | `#FBFCFE` | `#CED0D4` | `#696E74` | `#494D54` | 27% |
| `case-positron-gantry.jpg` | 1600×1095 | `#EBEEF3` | `#D7D9DC` | `#A9ABB0` | `#8D8E93` | 37% |
| `case-cycloidal-parts.png` | 1560×1040 | `#E8EAEF` | `#B6BFC4` | `#5F717A` | `#474552` | 41% |
| `case-cycloidal-sections.png` | 1600×1600 | `#EBEBEF` | `#F4F4F7` | `#F6F6F9` | `#FAFAFC` | 76% |
| `fig-jack-interference.png` | 1352×539 | `#FFFFFF` | `#E9ECEB` | `#BFC7C3` | `#DCDEDD` | 32% |
| `fig-unconnected-nets.png` | 1400×600 | `#FFFFFF` | `#DBD8D1` | `#C8C4B9` | `#D1D4CF` | 64% |
| `fig-route-3way.png` | 1857×558 | `#FFFFFF` | `#E7E8E6` | `#CFD2CD` | `#E4E6E4` | 48% |
| `fig-astar-route.png` | 1182×481 | `#FFFFFF` | `#CBCDC6` | `#ACAEA4` | `#C7C6C0` | 61% |
| `fig-firmware-include.png` | 1400×445 | `#FFFFFF` | `#E6E6E5` | `#DBDBD9` | `#EFF4F2` | 65% |
| `fig-plane-crossing.png` | 2045×630 | `#FFFFFF` | `#8A8480` | `#706964` | `#8F5641` | 82% |
| `fig-decoupling-multimeter.png` | 1425×480 | `#FFFFFF` | `#727158` | `#636145` | `#1E3D2E` | 90% |
| `fig-hand-gt-vs-base.png` | 1708×1141 | `#FFFFFF` | `#E4E2E1` | `#AAA4A1` | `#948C86` | 32% |
| `fig-hand-neon-vs-reference.png` | 1536×770 | `#F6F6F8` | `#D5DBDB` | `#778F89` | `#94A7A2` | 28% |
| `fig-optics-gap.png` | 1200×900 | `#FFFFE5` | `#A1ABA2` | `#53666B` | `#263B44` | 55% |
| `fig-cob-clamp.png` | 828×549 | `#FFFFE5` | `#E0DA82` | `#C8BE34` | `#F8D82E` | 56% |
| `fig-taxonomy-sankey.png` | 1991×1500 | `#FFFFFF` | `#A1B19C` | `#718969` | `#2A6D4E` | 66% |
| `fig-motherbus-chain.png` | 1523×778 | `#FFFFFF` | `#F2F1F0` | `#E1DDDB` | `#F5EAE8` | 40% |
| `fig-rc-rise.png` | 1395×424 | `#FFFFFF` | `#F1F1F0` | `#D5D4D2` | `#CDCCCA` | 30% |
| `fig-taste-bars.png` | 652×355 | `#FFFFFF` | `#E0DED8` | `#A19B88` | `#7F7456` | 32% |
| `detail-pcb-routing-dark.png` | 610×407 | `#0B1A22` | `#1C333A` | `#27454A` | `#22343E` | 55% |
| `anim-pose-sweep.gif` | 660×576 | `#F5F7FA` | `#CDC8CA` | `#7B6565` | `#7E6969` | 32% |

## 图里已经在用的语义色

这几张对照图已经自带一套红/绿/橙的语义，页面沿用它们比自己另配色更整齐，图片和文字也能对上。

| 用途 | 色值 | 出处 | 白底对比度 | 深底 `#0B1A22` 对比度 |
|---|---|---|---|---|
| 失败 / 挂 | `#B03E2B` | `fig-jack-interference`、`fig-firmware-include` 的红字（取样众数） | 5.88 | 3.01 |
| 失败高亮块 | `#B14938` | `fig-jack-interference` 的红色干涉块 | 5.41 | 3.27 |
| 通过 / 上游 | `#2D7A4C` | `fig-jack-interference`、`fig-taxonomy-sankey` 的绿 | 5.25 | 3.38 |
| 改动 / GT | `#C2672A` | `fig-hand-gt-vs-base` 的橙色、`fig-taste-bars` 的 Opus 条 | 3.99 | 4.44 |
| 中档 / 弱 | `#4A8C64` | `fig-taxonomy-sankey` 的中档流带 | 4.02 | 4.41 |
| 领域棕 | `#9A6512` | `fig-taxonomy-sankey` 的 Joint 列 | 4.95 | 3.58 |

注意 `#C2672A` 和 `#B0622D` 在白底上只有 4.0 和 4.5，只能当大字、图标、下划线这类非正文色；正文用 `#B03E2B`、`#2D7A4C`、`#9A6512` 更保险。

## 能当 accent 的三个

1. `#B0622D` — 铜橙。来自 `case-chassis-reference.jpg` 的主色，是全站唯一一个"参考解真的把零件做成这个颜色"的饱和色（渲染 script 里写死 `(228,126,56)` 再打光），不是图表色。做品牌 accent 最合适。白底 4.53，深底 3.91。
2. `#2A6D4E` — 墨绿。`fig-taxonomy-sankey` 的主色，和 `#2D7A4C` 的语义绿同族，做数据区块和"通过"状态很顺。白底 6.18，深底 2.87。
3. `#44596C` — 海蓝。`case-seal-stack.jpg` 主色（防水面板那件），比墨绿冷、比灰有颜色，适合做次级信息或链接。白底 7.26，深底 2.44。

深色页面底色可以直接取 `detail-pcb-routing-dark.png` 的背景 `#0B1A22`（白底对比 17.72），配 `#27454A` 做次级面。全站只有这一张深色图，深色主题的配色不要从别处硬凑。

### 建议的三层

| 层 | 色值 | 用在哪 |
|---|---|---|
| 底色 | `#FBFCFE`（多数渲染的实际背景） | 页面背景。所有 `#FBFCFE` 底的图放上去看不出边界，等于"无框" |
| 卡片 / 分区 | `#EBEEF3` | 页面里给 `#FBFCFE` 底的图做容器；`#EBEEF3` 底的图（见下）直接放上去就能和卡片融在一起 |
| 正文 / 线 | `#494D54`、`#8A8D92`（建议值） | 标题、正文、分隔线 |

## 放图前要留意底色

这几张的背景是 `#EBEEF3`／`#E8EAEF`／`#EBEBEF`，放在纯白页面上会显出一块浅灰矩形，不是"无框"：

`case-hand-start-iso`、`case-hand-top`、`case-dummy-arm-iso`、`case-seal-stack`、`case-sheetmetal-door`、`case-positron-gantry`、`case-cycloidal-parts`、`case-cycloidal-sections`、`fig-hand-neon-vs-reference`、`anim-pose-sweep`。

要么把卡片底色就设成 `#EBEEF3`，要么给这几张单独加同一个灰底的容器。

`fig-optics-gap.png` 和 `fig-cob-clamp.png` 是米黄 `#FFFFE5`，和上面两档都不搭，放在深色区块或用 `mix-blend-mode: multiply` 处理。

## 不要从这些图取色

- `fig-motherbus-chain`、`fig-rc-rise`、`fig-firmware-include`、`fig-route-3way`、`fig-astar-route`、`fig-unconnected-nets`、`case-cycloidal-sections`：线稿或大留白图表，主色算出来接近白（`#E4E6E4` 到 `#FAFAFC`），这个值是"白纸"不是设计色。
- `fig-taste-bars` 的主色 `#7F7456` 是橙色条的抗锯齿混色，要橙请直接取 `#C2672A`。
- `anim-pose-sweep.gif` 的主色 `#7E6969` 是六种零件色混出来的平均，没有设计含义。
- `case-cycloidal-sections` 主体占比 76% 是线稿的反面：图里 76% 的像素都在背景容差之外，实际上几乎全是细线，别把它当"浅色图"去配深底。
