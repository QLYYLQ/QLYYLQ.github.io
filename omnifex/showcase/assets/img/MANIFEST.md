# Omnifex 展示站图片资产

本文件记录 2026-12-13 的早期素材。当前案例与首页缩略图的来源、渲染程序和文件校验值见[案例图片清单](../case-images.json)。

目录里另有 2 张**不是本清单生成**的 JPEG（`hackberry-gt-vs-base.jpg`、`hackberry-neon-vs-reference.jpg`，00:01 由另一路写入），内容和本清单的两张对照图相同但裁切/标注更差，取舍见最后一节"命名对照"。

## 命名对照（页面已经在用的名字）

`assets/content.json` 的 `cases.dexterous.render[]` 用的是**源文件原名**，`_template.html` / `_kitchen-sink.html` 用的是 kebab-case 的 `.jpg`。两边都不是本清单的名字，对照如下：

| content.json 里的名字 | 本清单文件 | 模板里已在用的名字 | 用哪个 |
|---|---|---|---|
| `hackberry_hand_iso.png` | `case-hand-start-iso.jpg` | — | 用本清单的：起点装配，1600 px |
| `hackberry_hand_opus_delivery_iso.png` | `case-hand-delivery-iso.jpg` | — | 用本清单的：Opus 交付，1600 px |
| `hackberry_gt_vs_base.png` | `fig-hand-gt-vs-base.png` | `hackberry-gt-vs-base.jpg` | 用本清单的：模板那张把左边标题裁掉了，只剩"起点装配"四个字 |
| `relay_hackberry_neon_vs_reference.png` | `fig-hand-neon-vs-reference.png` | `hackberry-neon-vs-reference.jpg` | 用本清单的：模板那张没有标题、没有"必过 1/13"和左右标注，两个彩色手并排看不出论点 |

建议页面统一用本清单的名字，改 `content.json` 的四处引用和模板里的两处 `src`；如果不想动，就把上面第三、四行的 JPEG 留着用，但文案里别引用图里没有的标注。

## 这些图是怎么做出来的

- 照片类 3D 渲染（白底/灰底）：转 JPEG q82，长边 ≤1600 px，只有原图大于 1600 才重采样，不放大。
- 线稿、图表、多格图（图里有文字标注）：保留 PNG，按内容包围盒裁掉纯白/纯色外边，四周留 12 px。裁之前不缩放，文字保持原始像素密度。
- 两张 Neon 预览（`fig-optics-gap`、`fig-cob-clamp`）背景是米黄 `#FFFFE5`，不是白底，原样保留，见下文。
- 动画 228 KB，没超 3 MB，未压缩，原样拷贝。
- `detail-pcb-routing-dark` 原样拷贝，未重编码。
- 处理只读 `data/`、`research/`、`tools/`，没有改动任何源文件。

## 一览

| 文件 | 尺寸 | 内容（这是什么） | 放进哪 | 个人信息 |
|---|---|---|---|---|
| `hero-hand-16x9.jpg` | 1600×900 | HACKberry 假手（Opus 试做交付，open 姿势，传动舱 33 个 STEP）的等轴测。原图 3:2，两侧用边缘像素延展补到 16:9，机构完整没被切。 | 首页 hero（首选）；也可作案例页首图 | 无 |
| `hero-epaper-cutaway.jpg` | 1600×688 | Weathergotchi V2 墨水屏手表外壳（2.13" 墨水屏 + 带保护的 18650）：参考解 OpenSCAD 前后壳的产品图，左=正面视窗与边框，右=背面 18650 电池仓（电芯已放进去）。原图就是 2.33:1。 | 首页 hero（21:9 通栏，首选）；或"板壳联动"案例首图 | 无 |
| `case-hand-start-iso.jpg` | 1600×1095 | 同一道题的**起点装配**：`public/hand` 的 16 个 STEP，open 姿势（这一张只渲了 hand 件集，不含 `public/fixed` 的外壳固定件；含 fixed 的完整起点见 `fig-hand-gt-vs-base` 上半张）。与下一张同相机同比例，可直接并排。 | 案例页"起点 / 交付"对照 | 无 |
| `case-hand-delivery-iso.jpg` | 1600×1095 | 同机位的**Opus 交付**：33 件，传动舱明显更挤，多出惰轮、摇摆杆、绳鼓和一批销。 | 案例页"起点 / 交付"对照 | 无 |
| `case-hand-top.jpg` | 1600×1095 | 同一只手的俯视，能看清三根手指各自的连杆叠层。底色浅灰 `#EBEEF3`，不是纯白。 | 案例页细节图 | 无 |
| `case-pifinder-iso.jpg` | 1600×1095 | PiFinder Rev4 电光头部：交付的三个实体（主壳、光学遮光罩、铝制热学燕尾底座）+ 一片按 98.06 × 75.05 mm 板框补的深绿 PCB 示意板。 | 案例页首图（光学/热联合题） | 无 |
| `case-pifinder-baffle-below.jpg` | 1500×1200 | 遮光罩仰视：法兰外圆上四个凸出的安装耳，就是判分器量到 0.885 mm 薄壁的位置；底面能看到 Ø2.2 mm 盲孔。 | 案例页"物理问题落在哪"证据 | 无 |
| `case-dummy-arm-iso.jpg` | 1600×1095 | cad_dummy_light 参考解的六轴机械臂：底座 + 五节臂（link1–5），黑色件配两根黄铜色连杆，末端是夹爪。 | 案例页首图（机构/运动学题） | 无 |
| `case-optics-tower.jpg` | 1600×1095 | ligra 光学投影器：5 个 SCAD 件沿光轴叠成塔（黄色 57T 模板轮、遮光罩、COB 压框、两根导轨）。 | 案例页首图（光学/热联合题） | 无 |
| `case-bearing-exploded.jpg` | 1600×1095 | 同一组件的侧视叠层，接近剖面：四个轴承座 + 金色垫板，57T 轮的齿在罩内。 | 案例页副图 | 无 |
| `case-seal-stack.jpg` | 1600×1095 | MOSS V0.7 户外机器人核心舱：三件叠合——滑橇与线束导向件、均温板（橙）、防水面板（深蓝）。 | 案例页首图（密封/热题） | 无 |
| `case-chassis-reference.jpg` | 1600×1200 | Quiver PT3 下机架**参考解**：铝件，四面减重窗口 + 中央加强筋。 | 案例页"参考解" | 无 |
| `case-chassis-upstream-flat.jpg` | 1600×1200 | 同一机架**上游版本**：4 mm 平板，没有任何减重窗口。 | 案例页对照（同上同比例） | 无 |
| `case-chassis-opus-2p5d.jpg` | 1600×1200 | 同一机架的**Opus 交付**：16 条 2.5D 网格筋。样本目录名是 `fault_gateA_opus_25d_rib16`（gate A 故障样本）。 | 案例页对照（同上同比例） | 无 |
| `case-pdu-reference.jpg` | 1600×894 | Quiver BC_PDU 顶面 3D 渲染（带元件）：J1–J11、FUSE 150A、Max 60VDC 等丝印清晰可读。 | 案例页 PCB 配图 | 含公开项目的作者丝印 `jfw.engineering` 和 `ARROW Project Quiver`。是项目自己的板面丝印，不是账号名；不想露出可以裁掉右下角。 |
| `case-sheetmetal-door.jpg` | 1600×1095 | OpenLPBF 氩气腔钣金门（折弯后）：中央视窗开口、四周螺孔、下沿折边。 | 案例页首图（钣金题） | 无 |
| `case-keyboard-shells.jpg` | 1600×1095 | Corne Cherry v4.1 的左右两个 3x6 外壳（黑色）。只有壳，没有板、没有轴，素材本身偏素。 | 案例页配图（弱） | 无 |
| `case-positron-gantry.jpg` | 1600×1095 | Positron 折叠龙门：橙色是参考解件（Z 铰块、颊板、床角架、床叉臂），浅色是原位输入件（底板与电机、MGW9 立柱、热床包络）。 | 案例页首图（装配干涉题） | 无 |
| `case-cycloidal-parts.png` | 1560×1040 | 摆线减速器 6 格零件图（英文标签）：偏心轴、摆线轮 A、前/后输出架、4 件装配、轴向爆炸。 | 案例页"零件级设计"整图 | 无 |
| `case-cycloidal-sections.png` | 1600×1600 | 同一减速器的 4 格核验线稿：Z=−3.0 / Z=+3.0 端面、Z=+7.0 载体袋、整叠轴向剖面。 | 案例页"几何核验"证据 | 无 |
| `fig-jack-interference.png` | 1352×539 | HeaterMeter 板壳联动剖面：左=Sonnet 交付的外壳与 MJJ-2503A 插座每口干涉 13.40 mm³（4 个插座都一样，C7 挂），右=Opus 的孔包住衬套、无干涉。 | 失败案例对照区 | 无 |
| `fig-unconnected-nets.png` | 1400×600 | VESC 4.9 原生板补全：左=Opus 交付剩 15 条未连，右=上游原板全部连通；下方标新增铜 391 段/674 mm/64 孔 vs 628 段/928 mm/57 孔。 | 失败案例对照区 | 无 |
| `fig-route-3way.png` | 1857×558 | Corne v3→v4 同一块板左半的三种布线：(a) Sonnet 自写 A\* 3,631 段 / 锯齿 150 / 未连 30；(b) +Freerouting 2,075 / 33 / 16；(c) 上游 v4 1,471 / 15 / 0。橙=F.Cu，深绿=B.Cu，黑点=过孔，红虚线=未连。 | 失败案例对照区（最强的一张） | 无 |
| `fig-astar-route.png` | 1182×481 | 同一电路位置的对照：左=Sonnet 自写 A\*（LED_DIN 86 段、平均 0.08 mm/段），右=上游 v4。 | 失败案例对照区 | 无 |
| `fig-firmware-include.png` | 1400×445 | Power Manifold 固件失败链：`vin_hw_pico.c:3` include `pins.h` → `pins.h:18` 的 `#ifdef` 此刻未定义走 `#else`，Pico 2 W 表里没有 PIN_VIN_SENSE → 宏仍是假，SDK 头进不来 → `controller.elf` 里 0 个 `adc_` 符号，限流永不触发。上游 16 天后的修复 B1 只在 `#ifdef` 前加一行 include，共 7 行。 | 失败案例对照区（固件） | 无 |
| `fig-plane-crossing.png` | 2045×630 | Ethersweep 四层板：上排 In1（GND 平面），下排 In2（+3V3 平面）。左列上游是整片平面；右列 Opus 交付把 3 根信号（88 mm）和 3 根（103 mm）走进了平面层，共 191 mm。 | 失败案例对照区（物理后果） | 无 |
| `fig-decoupling-multimeter.png` | 1425×480 | 万用表去耦：左=上游参考，电容贴着引脚；右=Opus 交付，去耦离引脚 11.4 / 14.7 mm（手册值 1.6 mm）。 | 失败案例对照区（品味判据） | 无 |
| `fig-hand-gt-vs-base.png` | 1708×1141 | HACKberry 上下对照：上=起点装配（16+12 件，浅灰），下=GT 参考解，橙色标出新增 8 件 + 改动 7 件（drum、guide_pin×2、sleeve×3、open_plate、share_plate 等）。 | 案例页"起点 vs 参考解" | 无个人信息。底部有一行来源说明写着内部目录 `layer2b/public/hand`、`grader_only/reference`，不是账号；不想对外暴露内部结构可以裁掉底部这一行。 |
| `fig-hand-neon-vs-reference.png` | 1536×770 | 左=参考解（含 drum / sleeve / share_plate 等新零件），右=Neon 工作区终态（沿用原连杆件集，未提交）；顶部写明必过 1/13、150 分钟墙钟到点。 | 失败案例对照区 | 无个人信息。标题带内部题包名 `relay_hackberry_layer2b`。 |
| `fig-optics-gap.png` | 1200×900 | ligra 齿轮级局部预览（Neon 自己生成的 stage_zoom）：黄色 57T 模板轮装在灰色遮光罩里、蓝色散热器上。判分器在这一处量到轴向间隙 0.50 mm，限值 1.00 mm。 | 失败案例对照区（"装不进去"） | 无 |
| `fig-cob-clamp.png` | 828×549 | ligra COB 压框：中心 120° 锥形出光口几乎吃掉整个中心，底部只剩一圈唇，判分器量到 0.663 mm，限值 1.50 mm；四个 M3 孔在外圈。 | 失败案例对照区（薄壁） | 无 |
| `fig-taxonomy-sankey.png` | 1991×1500 | 全库构成 Sankey：左=领域（PCB 40 / CAD 34 / Joint 31 / Firmware 17 / SPICE-RF 8）→ 中=12 类题型 → 右=难度（hard 22 / mid 79 / easy 28 / 未定 1），n=130。原图右侧 409 px 空白已裁掉。 | 构成图区块（全宽） | 无 |
| `fig-motherbus-chain.png` | 1523×778 | 一条母线电压从采样到限流的四道手：VIN 20–28 V → 板级分压 → ADC 采样 → 限流判断（<20.0 V → 3 A）→ 输出开关。下方两处隐患：上电首读偏低 5.5 V（健康上电被当成跌落）、include 顺序让采样函数变成空桩。 | 图表区块 / 固件案例解释图 | 无 |
| `fig-rc-rise.png` | 1395×424 | 左：R13 120 k / R14 10 k / C18 100 nF 的分压电路；右：母线电压上升曲线（对数时间轴）。朴素版 3 µs 首读 18.413 V → 限流 30.1 s；参考解 B2 10.003 ms 首读 23.901 V。 | 图表区块（示意 + 数据） | 无 |
| `fig-taste-bars.png` | 652×355 | 5 项品味指标的条形对比（橙=Opus，绿=上游原板）：PB05 丝印 0.17/0.37、PB13 铜到板边 0.37/0.45、PB16 去耦距离 0.64/0.62、S1 晶振与串阻紧凑 0.90/0.90、PB08 过孔-焊盘距 0.99/0.91。 | 图表区块（小图，别放大） | 无 |
| `detail-pcb-routing-dark.png` | 610×407 | 深色主题 PCB 布线特写：FPGA（U1）到 U15 之间的多组等长走线，左下角有 5 mm 比例尺。全站唯一一张深色底图。 | 深色区块背景 / 小卡片；**只有 610 px，不要放大用** | 无 |
| `anim-pose-sweep.gif` | 660×576 | 机械臂位姿序列动画，零件按颜色分开，角标 `REST_POSE (0.73,180.0,0.0)`。 | 案例页动图 | 无。提醒：这份动画由 deck_v6 的 dummy 题试做生成，没有回到题包核对它是哪一次交付，别在文案里指认具体模型。 |

## 来源

| 文件 | 来源绝对路径 |
|---|---|
| `hero-hand-16x9.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/hackberry_hand_opus_delivery_iso.png` |
| `hero-epaper-cutaway.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/renders/epaper_case_front.png` |
| `case-hand-start-iso.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/hackberry_hand_iso.png` |
| `case-hand-delivery-iso.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/hackberry_hand_opus_delivery_iso.png` |
| `case-hand-top.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/hackberry_hand_top.png` |
| `case-pifinder-iso.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/case_renders/pifinder_delivery_iso.png` |
| `case-pifinder-baffle-below.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/case_renders/pifinder_delivery_baffle_below.png` |
| `case-dummy-arm-iso.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/dummy_arm_iso.png` |
| `case-optics-tower.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/ligra_bench_iso.png` |
| `case-bearing-exploded.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/ligra_bench_side.png` |
| `case-seal-stack.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/moss_seal_stack_iso.png` |
| `case-chassis-reference.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/renders/quiver_chassis_reference.png` |
| `case-chassis-upstream-flat.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/renders/quiver_chassis_upstream4mm.png` |
| `case-chassis-opus-2p5d.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/renders/quiver_chassis_opus25d.png` |
| `case-pdu-reference.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/renders/quiver_pdu_reference_top.png` |
| `case-sheetmetal-door.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/openlpbf_door_iso.png` |
| `case-keyboard-shells.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/corne_case_iso.png` |
| `case-positron-gantry.jpg` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/positron_gantry_iso.png` |
| `case-cycloidal-parts.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v5_draft/mech_cycloidal_dualstage_drive/neon_parts_3d_gallery.png` |
| `case-cycloidal-sections.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v5_draft/mech_cycloidal_dualstage_drive/neon_assembly_sections.png` |
| `fig-jack-interference.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/07_14_Picture_33.png` |
| `fig-unconnected-nets.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/09_14_Picture_33.png` |
| `fig-route-3way.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/17_10_Picture_32.png` |
| `fig-astar-route.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/17_12_Picture_34.png` |
| `fig-firmware-include.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/08_14_Picture_33.png` |
| `fig-plane-crossing.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/16_04_fig_253.png` |
| `fig-decoupling-multimeter.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/16_07_fig_256.png` |
| `fig-hand-gt-vs-base.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/case_renders/hackberry_gt_vs_base.png` |
| `fig-hand-neon-vs-reference.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/case_renders/relay_hackberry_neon_vs_reference.png` |
| `fig-optics-gap.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/case_renders/joint_ligra_cob_optics_thermal_neon_stage_zoom.png` |
| `fig-cob-clamp.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/case_renders/joint_ligra_cob_optics_thermal_neon_cob_clamp.png` |
| `fig-taxonomy-sankey.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/taxonomy_sankey.png` |
| `fig-motherbus-chain.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/pwrman_signal.png` |
| `fig-rc-rise.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/08_17_Picture_36.png` |
| `fig-taste-bars.png` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_20261211/assets_v4/09_20_Picture_39.png` |
| `detail-pcb-routing-dark.png` | `/Users/qly/QLY/code/QLYYLQ.github.io/omnifex/glider-routing/glider.png` |
| `anim-pose-sweep.gif` | `/Users/qly/QLY/code/pcb_cad_gym_research/data/deck_v6/renders/dummy_trial_poses.gif` |

说明文字（"这是这是什么"里的数字）出自这些文件，不是看图猜的：
`data/deck_v6/research/cool_cases.json`、`data/deck_v6/case_dossiers/*.md|json`、
`data/deck_20261211/work/slides_dump.json`（第 7/8/9/16/17 页标题与图注）、
`data/deck_v6/render/render_heroes.py`（各渲染件对应哪个题包、什么颜色）、
`data/deck_20261211/work/cad_render_20261211/render_epaper.py`、`render_chassis.py`、
`data/deck_v6/research/taxonomy.json`（Sankey 的节点和计数）。

## 可以直接并排的三组

1. **起点 → 交付**：`case-hand-start-iso.jpg` + `case-hand-delivery-iso.jpg`。同一相机、同一比例，不用重排就能比出传动舱为什么变挤。
2. **参考解 / 上游 / 模型**：`case-chassis-reference.jpg`、`case-chassis-upstream-flat.jpg`、`case-chassis-opus-2p5d.jpg`。同样同相机同比例，三张等宽并排最直观（平板 → 网格筋 → 带窗口的加强筋）。
3. **左右对照图**：`fig-jack-interference`、`fig-unconnected-nets`、`fig-route-3way`、`fig-astar-route`、`fig-plane-crossing`、`fig-decoupling-multimeter`、`fig-firmware-include`、`fig-hand-neon-vs-reference` 本身已经是左/右或三联构图，整张放，不要再裁一半。

## taxonomy_sankey 能不能直接用

能用，但有上限，判断如下。

可以直接用的理由：2400×1500 原生、白底、三列结构清楚，五类领域、十二类题型、四档难度的计数都标在节点上，配色也能区分领域（深绿/绿/棕/橙/紫）。裁掉右侧 409 px 空白后是 1991×1500，按 1200 CSS px 宽放，2x 屏下仍有余量。

不好的地方：

- 只有中文标签。英文版页面或双语站要重画。
- hard/mid/easy 三档的流带大量是浅绿 `#B9D3BE` 一类的浅色，在白底上对比偏弱，缩到手机宽度后会糊成一片。
- "未定 1" 是一根孤零零的浅灰流带，视觉上像出错，建议页面上加一句注或干脆不画。
- 位图，不能跟着站点的深浅色模式走，也不能 hover。

结论：作为"构成图"放在桌面宽度可**直接使用**；如果页面要做全宽大图、深色模式、双语或交互，让页面 agent 用 SVG 重画。重画要的数据是全的：`data/deck_v6/research/taxonomy.json` 里 `summary`（n=130、`l1_counts`、`l2_counts`、`tier_by_l2`）和 `sankey.nodes` / `sankey.links` 就是这张图的原始节点和流量，不用再从图片反推。

## 没收录的图

- `data/d5012_public_20261126/` 里**没有位图**：463 个文件是 107 个 zip（Gerber / 嘉立创源 / 3D OBJ）、91 个 PDF、87 个 SVG、json/csv 等，README 和 MANIFEST.json 之外一张 png/jpg 都没有。PDF 和 SVG 是每块板的 PCB 与原理图预览，可以渲成图，但这台机器上没有 pdftoppm / mutool / gs / rsvg-convert，Pillow 也不吃 PDF，sips 只能按 72 dpi 出 595 px 宽，不够用。D5012 那条叙事要配图，得在装了 poppler 或 KiCad 的环境里重渲一块板，这次没做，别拿别的板冒充。
- `data/oss/alkaidmount/interference/shots/` 22 张 SolidWorks 截图：件上刻着 "rafted by JZ"，属于个人署名；而且是 SW 界面白底截图，质感不如图里其他渲染。
- `data/deck_20261211/renders/hackrf_reference_top.png`：丝印还是 `${TITLE}` / `${DATE}` / `${VERSION}` 占位符，看着像渲染没做完，容易让人以为产品有问题。
- `data/deck_20261211/renders/quiver_pdu_public_top.png`：与收录的那张同一块板，元件更少，作为"起点"说服力不强；需要 PCB 顶面图用 `case-pdu-reference.jpg`。
- `data/deck_v6/renders/positron_gantry_front.png`：正视图只剩几块板叠在一起，看不出机构。
- `data/deck_20261211/assets_v4/_orphan_media/image4/5/9/10.png`：局部放大图，粉/红高亮和青色斜线具体代表什么在现有材料里没有说明，不能猜，所以不收。
- `data/deck_20261211/assets_v4/*_icon_*.png` 7 张 256×256：PPT 里的小图标，不是技术图。
- `data/deck_20261211/renders/qzsi_reference_top.png`：板面渲染，效果一般且没有配套说明，暂不收。

## 已知问题

- 目录里有两个并行产物：`hackberry-gt-vs-base.jpg`（1500×1000）、`hackberry-neon-vs-reference.jpg`（1500×752），00:01 写入，不是本清单生成的。前者丢了左边标题，后者丢了全部标注。两套并存时可以并存，但页面里只用一套。
- `fig-hand-gt-vs-base.png` 底部一行写着 `layer2b/public/hand`、`grader_only/reference` 这类内部目录名。不是个人信息，但对外发布前自己判断要不要裁。
- `case-pdu-reference.jpg` 右下角有 `jfw.engineering`（公开项目作者的板面丝印）。同样不是账号，裁掉不影响图。
- `fig-optics-gap.png`、`fig-cob-clamp.png` 背景是米黄 `#FFFFE5`。放在白底卡片里会看到一圈色差，建议放进深色区块，或用 CSS `mix-blend-mode: multiply` 吃掉底色。
- `fig-taste-bars.png` 只有 652×355，`detail-pcb-routing-dark.png` 只有 610×407，都别按大图用。
- `case-keyboard-shells.jpg` 和 `case-cycloidal-sections.png` 信息量偏低，只在需要凑版式时用。
- 没有一张图能当"深色模式全宽 hero"：唯一深色的是 610 px 宽的布线特写。深色首页要用的话，让页面 agent 用 CSS 渐变 + `detail-pcb-routing-dark` 做局部，别整屏铺。
