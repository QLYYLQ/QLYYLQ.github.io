# Omnifex 展示页的构成图与案例图

题目分布按当前清单的唯一题号统计。难度取自同一次导出。历史试做与案例按各自的记录时间展示。每项检查的分数和测量值见 `assets/content.json` 中 `cases.list` 对应的 `evidence` 文件。

## 核对案例图

在 `omnifex/showcase/` 下运行 `python3 -B render/case_images.py`，核对十二个案例、首页封面、Quiver 和 Corne 的图片。清单 `assets/case-images.json` 按页面列出原始数据类型、出图脚本、证据文件和 SHA-256，包含切换视角后显示的图、夹爪开合的每一帧和灵巧手的 GLB 模型。更新图后，先检查生成结果，再用 `python3 -B render/case_images.py --write` 更新清单。

## 构成与试做统计

在 `omnifex/showcase` 目录运行。保留当前快照时，直接从站内 JSON 重建。

```sh
python3 render/sankey_build.py
"$PROJECT/.venv/bin/python" -B render/c6_taxonomy.py
python3 render/sync_rollouts.py
python3 -I render/novelty_check.py
```

需要刷新数据时，先运行 `python3 render/tier_snapshot.py "$PROJECT"`。其中 `PROJECT` 是本地 Omnifex 工程根目录。题号按 `data/registry/RELEASED.json` 与 Harbor 的 `build/tasks_meta.json` 逐一核对。只读取本次导出的难度和对应的公开题名、分类。旧题名只保留在 `render/task_titles.txt`，不会单独计入题库。两份清单不一致、难度未确认或缺少公开题名时，脚本会提示需要核对的内容。

- `assets/mix.json` 生成 06 / MIX、题目清单、按领域和题型的数量表，以及 `render/sankey.svg`。小屏保留五个领域与难度，展开明细表可查看 18 类题型。色带端点与相应色块共用一套坐标。
- `assets/rollouts.json` 保留 2026 年 12 月 14 日 10:16 的历史样本。刷新当前题库不改变这组记录。只统计当时 Neon 已通过且 Sonnet 5.5 也有明确结果的同题试做。每道题只计一次。四组配对品味分附两份报告的 SHA-256。
- `assets/img/cases/taxonomy.png` 由 `render/c6_taxonomy.py` 读取同一份构成数据生成。此图和下列渲染脚本使用本地工程的 Python 环境。

## 出图环境

```sh
PROJECT=../../../pcb_cad_gym_research
PY="$PROJECT/.venv/bin/python"
"$PY" -B render/c6_taxonomy.py
```

CAD 图由 `render/studio.py` 读取 STEP 或 STL、三角化并渲染。脚本使用 OCP、build123d、NumPy、SciPy 和 Pillow，有限元演示另需 gmsh 和 CalculiX。页面上的仿真数据均标明出处和测量条件。

## 案例 1 · relay_hackberry_layer2b（hard，HACKberry 义手）

`assets/case-dexterous.json` 保留原分和输入校验值。页面用交回的 STEP、姿势表和绳路渲染。上游是 exiii Inc. 设计、Mission ARM Japan 维护的 [HACKberry 左手](https://github.com/mission-arm/HACKberry/tree/de1e6d2e)，相关派生内容沿用 CC BY-NC-SA 4.0。题包内的署名说明见 `public/ATTRIBUTION.md`。

| 检查 | 图片和数据 | 怎么读 |
|---|---|---|
| C6 | `hb-grip-*.webp`、`assets/hb-grip.json` | 六张图对应六个交付姿势。判分计算了 27 组角度下的三指净力矩。 |
| C6 交互 | `hb-live.glb`、`assets/hb-live-poses.json` | 45 个独立零件。原判 27 个姿势和补算的 702 个姿势分别存入 `poses` 和 `extra`。转动时按各自销轴插值。力矩始终显示最近一个 10° 刻度的解。|
| C9 | `hb-stress*.png`、`hb-stress.glb`、`assets/hb-stress.json` | 三指都伸直，舵机向合拢方向堵转。按 C9 原载荷重算最大主拉应力。旧的 50 N 示意图没有用于本页。 |
| C10 | `hb-view-*.webp`、`hb-view-cut.svg` | 整手、零件、同视角对照和 z = −11 毫米的掌壁剖面。 |
| C11 | `hb-break-*.webp`、`assets/hb-break.json` | 完好和三种断绳姿势。复算的最小张力下限只用于解释平衡条件。 |
| Astra | `hb-astra-*.webp`、`assets/hb-astra.json` | 对照销在槽内的滑动和导向销的真实倾角。单销复核不改变原始成绩。 |

在与归档判分器一致的 CAD 环境中运行。有限元求解还需要 CalculiX，渲染器使用 macOS 字体。在工程外建临时目录，避免写入已发布的题包。

```sh
PKG="$PROJECT/data/hard_tasks_20261204/relay_hackberry/layer2b"
WORK=$(mktemp -d)
cp -R "$PKG/checks" "$PKG/grader_only/samples/opus_layer2b_new" "$WORK/"
rsync -a --exclude=/public "$PKG/public/" "$WORK/public/"
mkdir "$WORK/tools"
cp -R "$PROJECT/tools/taste" "$WORK/tools/"
cp "$PROJECT/data/continuation_20261214/showcase_regrade_t35/dexterous/opus.json" "$WORK/"
export OMNIFEX_TASTE_DIR="$WORK/tools/taste"
"$PY" -B render/hb_explorer.py "$PROJECT"
"$PY" -B render/hb_cut.py "$PROJECT"
"$PY" -B render/hb_grip_data.py "$WORK"
"$PY" -B render/hb_grip.py "$WORK"
"$PY" -B render/hb_live_mesh.py "$PROJECT"
"$PY" -I -B render/hb_live_poses.py "$WORK"
"$PY" -B render/hb_break_probe.py "$WORK" "$WORK/opus_layer2b_new" "$WORK/opus.json"
"$PY" -B render/hb_break_render.py "$WORK/opus_layer2b_new"
"$PY" -I -B render/hb_stress_solve.py "$PROJECT" "$WORK/stress"
"$PY" -I -B render/hb_stress.py "$WORK/stress"
```

首页和案例 01 共用 `assets/hb-live.js`。用本地 HTTP 服务预览。WebGL 2 读取模型和逐档数据，`hb-cords.js` 按各姿势的鼓轮切点和绕向画三根闭合绳。红圈链接到单独计算的 C9 堵转应力图。

Astra 的脚本另需解压后的原始工作区 `ASTRA`。C10 单销复查只保留导向销和题目规定不能拆的零件。

```sh
REPORT="$PROJECT/data/continuation_20261212/astra63_hard/results/relay_hackberry_layer2b/release/verifier/report.json"
"$PY" -B render/hb_astra_probe.py "$ASTRA" "$WORK" "$REPORT"
"$PY" -B render/hb_astra.py "$ASTRA"
"$PY" -B render/hb_astra_live.py "$ASTRA" "$PKG"
```

Astra 小窗加载 `hb-astra-live.glb` 和 `assets/hb-astra-live.json`。58 个零件中有 56 个带姿势矩阵，另两件为固定机身和背盖。脚本用交卷的销轴中心、齿条行程和指关节几何重建动作，核对六个指定姿势下的全部矩阵。长槽剖面以推杆为基准。试拔图把销与掌壁在同一平面内切开，红色表示截面重叠。3 mm 处的体积来自独立的三维布尔求交。演示不补算五项缺失的受力结果。

C9 应力图的 GLB 保留了毫米坐标、原始着色和每个顶点的应力与判分掩码。滑杆在固定接触条件下按比例缩放线弹性解，随后按原色标着色。100% 对应归档工况。网页不预测裂纹扩展或寿命。

首页的义手封面用 `"$PY" -B render/hb_explorer.py "$PROJECT" --cover` 单独生成。画面取自小指被挡住时的姿势，移去背盖以便看清传动件。

## 案例 2 · epaper_logger_213_18650（mid，PCB + 外壳）

`NEON` 和 `SONNET` 各指向一份解包后的交卷，里面有 CAD 和 PCB 两个子目录。`PROBE` 是尚未创建的实验目录。外壳由 OpenSCAD Manifold 导出，再用 Blender 5 渲染。主板由 KiCad 10 直接渲染，元件库里缺少立体模型的地方能看到焊盘。

```sh
PKG="$PROJECT/data/diversity_hard_20261207/tasks/epaper_logger_213_18650"
python3 -B render/mid_window.py "$PROJECT" "$SONNET" "$PROBE"
"$PY" -B render/epaper_product.py --v1 "$PKG/public/CAD" --reference "$PKG/grader_only/reference/CAD" \
    --neon "$NEON/CAD" --sonnet "$SONNET/CAD" --shifted "$PROBE/test/CAD" --recheck "$PROBE/recheck.json"
"$PY" -B render/mid_board.py "$PROJECT" "$NEON" "$SONNET"
```

测试屏上的温湿度为示意数字。按判分器规定的位置放置屏幕，在同一视角观察左边框。原件挡住了 1.475 mm。只把副本的前壳窗口左移 1.90 mm，显示区与前壳的重叠体积就从 31.6456 mm³ 降至零。原分见 `assets/case-mid.json`，实验读数见 `assets/mid-window.json`，各视图和屏幕坐标见 `assets/epaper-render.json`。副本不计入试做。

## 案例 3 · joint_pifinder_optics_baffle（hard，光学 / 装配）

`PIFINDER_NEON` 指向 Neon 交卷的 work 目录。两组 STEP 用相同的相机和比例渲染。装配、拆解、底座及局部剖面对应的读数见 `assets/case-pifinder.json`。

```sh
"$PY" -I -B render/pifinder_models.py "$PROJECT" "$PIFINDER_NEON"
"$PY" -I -B render/pifinder_details.py "$PROJECT" "$PIFINDER_NEON"
```

C2 的 14 条短射线从实体内部出发，长度不能当作完整壁厚。C3 的排线穿过顶盖，仍会导致装配失败。页面保留原判并单列复核结果。

## 案例 4 · hp_pwrman_bus_sag（hard，固件 / 电源）

`case-pwrman.html#pw-ports` 用六个接口图标对照 19.5 V 开机时的电流上限。`#pw-time` 回放 52 秒仿真，能查看母线跌压、限流和恢复各发生在何时。两图由页面内的 SVG 和 `assets/case-pwrman.js` 绘制，读数来自 `assets/case-pwrman.json` 的 `regrade`。运行 `"$PY" -B render/c4_pwrman.py` 可重建首页缩略图。

## 案例 5 · natb_hx_glider_hdmirx（hard，PCB 布线）

安装 Playwright 和 Chrome，设置 `KICAD_PYTHON` 为 KiCad 10.0.7 随附的 Python。运行 `node render/glider.cjs "$GLIDER"`，其中 `GLIDER` 目录下的 `astra/` 和 `opus/` 分别包含 `board/pcb.kicad_pcb` 和 `drc.json`。脚本提取铜线、过孔、焊盘和未连端点，核对坐标后绘制封面和两张局部图。省略路径时使用已经核对的 `../glider-routing/maps.js`。页面和静态图共用 `assets/glider-board.js`。

| 文件 | 尺寸 | 取景与读数 |
|---|---|---|
| `glider-compare.png` | 1600 × 850 | 同坐标放大像素总线中段，黑线标出 G5，左右分别为 Astra、Opus |
| `glider-thermal.png` | 1600 × 800 | 分别以 U15 中心对齐，显示正面 5 × 5 mm 散热焊盘和过孔，框内孔数为 0 和 18 |

`assets/case-glider.json` 摘录两份同版判分报告。逐网铜长、双路径与起点哈希见 `../glider-routing/evidence.json`。铜长按 KiCad 原始精度累加后再四舍五入。两次运行的初始板文件与预算不同。

## 案例 6 至 12

| 案例 | 文件 | 画面和来源 |
|---|---|---|
| SSG-48 夹爪 | `gripper.py`、`gripper_section.py`、`gripper_live.py` | `gripper_live.py` 和 `gripper.py` 接收相同的题包与 Neon 试做目录。浏览器读取 `assets/gripper-live.bin` 中的八件 STEP 网格和四连杆参数，按曲柄角实时求解。碰撞判分和无 WebGL 时的渲染图仍用原来的 11 档。 |
| BekantX 桌沿控制器 | `enclosure.py` | 从两份交卷的 STEP 渲染护罩、装配和拆开后的零件。 |
| MRF2 测距罩 | `rangefinder.py` | 遮光罩正反两面和电容槽底厚度。 |
| LGAL 加药泵 | `doser.py` | 按原始模型显示盖板、按键和开口的位置。单独的朝向诊断保留在数据文件中。 |
| 吉他效果器 | `assets/case-pedal.js` | 按交卷仿真记录回放踏板、静音和继电器切换的时刻。试听由浏览器合成，旋钮不改变 C5 的输入。 |
| Sensor Watch 计步表 | `assets/case-watch.json` | 表侧按键控制回放。表盘按一分钟内的活跃占比折算处理器工作时间。电流是估算均值。 |
| Racer 赛车 | `racer.py` | 用两份交卷的原始 STEP 通过光心剖切，按 K07 检查的光线方向投影。Astra 的发布包无法解析判分器的报告格式，两份交卷用相同的检查器复核。 |

踏板和手表的示意图、时刻与电流可用 `python3 -B render/watch_pedal_check.py` 核对。脚本文件头列出了与原始仿真报告交叉核对的方法。

## 首页和新颖性页中的例子

- Quiver PT3 用 `"$PY" -B render/chassis_quiver.py "$QUIVER" "$NEON_TRIAL"` 从题包和 Neon 的试做目录重建三张底板图。同一视角依次展示上游零件、参考解、Neon 交卷。输入校验值见 `assets/chassis-quiver.json`。
- Corne 用 `"$PY" -B render/corne.py "$CORNE"` 从 hp_corne_v4 题包的三份 KiCad 工程重画双侧板图和时钟线。坐标和统计见 `assets/corne-routing.json`。

## Taste · 五道题，十二份模型设计

首页和详情共用 `render/taste/products.py`，分组保留在 `assets/taste-measurements.json`。报告摘要按原始字节计算。试做条件不同，仅比较交付设计。雷达图每条轴独立以本题的最大观测值为外圈，未测量项不画。折线和标记用来对应模型，面积不参与判断。

- HACKberry 使用上文两套 STEP 网格和关节约束。同步弯曲、挡住小指和传动特写共用同一角度。两侧力矩取最近的 0°、40°、80° 计算点。27 个姿势见 `assets/hand-poses-check.json`，复判检查摘要和报告校验值见 `assets/hand-review.json`。同步操作代码在 `assets/taste-hands.js`，两套模型仍沿用原项目许可。
- 存储机箱和 JXY1 的 DeepSeek 交卷取自 12 月 16 日归档，Sonnet 支撑板取自本题工作区。Neon 的两份 CAD 按当次文件写入和编辑记录隔离重建。每个 STEP 的体积、面数与当次报告逐件核对。俯视图的橙圈标示原生几何识别出的底面孔。
- 支撑板在同一几何和网格下各算两次，分别固定全部孔和仅侧孔。图中坐标按实际有限元节点位移放大六倍，三角面按顶点位移幅值的均值着色，三件共用视角和色标。雷达和表格仍列原判。存储机箱的展开图检查针对整套交付。
- moteus 用两份完成验收的固件报告逐个故障显示停机响应时间，空白区是余下的周期。时线不推断任何模拟信号波形。

五组对照和 21 组单项说明、74 种规则来自不同记录。更新后在展示目录运行以下检查。

```sh
python3 -B render/taste/build.py --check
python3 -B render/case_images.py
```

### 参考解、替代解与判据原页

五个案例各带三条可切换的对照线。数据在 `assets/taste-controls.json`，不与模型交卷混算。所有方案共用固定的轴上限。未测值只断线，不在图形中闭合，也不用零替代。灵巧手的应力比按各零件相应材料限值取最不利结果。替代解与对抗样本的零件数和重量按同一口径从各自的 STEP 和材料声明复算，力矩、应力和凸出量来自各自的验题报告。

`python3 -B render/taste/force.py "$LOADS"` 读取两份 C9 求解导出目录 `opus` 和 `astra` 中的 `field.npz`、`mesh.inp` 及 C6 的 `poses.json`。独立重建外表面，用各自的材料上限归一化，树脂取最大主拉应力，钢件取 von Mises 应力。生成 `load-link.webp`、`load-bore.webp`、`load-fork.webp` 和力矩表。原案例页中 12 月 14 日的交互应力图仍对应历史网格，勿与当前仿真混用。

ORCA Hand V2 的三套模型按相同视角从交付的 STEP 绘制。运行 `python3 -B render/taste/wrist.py "$INPUTS"`，目录下 `astra, opus, neon, ref, alt, adv` 各放三件 STEP。Astra 完成交卷，Opus 为到时留卷，Neon 从定档试做最终写入记录重建。交互网格保留源文件哈希，依次绕腕心的 Y 轴和 X 轴转动，未模拟实时应力。复核实验固定腕骨桥，对四指各取 0°、22.5°、45°、67.5°、90°，保留每个角度四指中最大的重叠体积。仅翻转四指绕 X 轴旋转的符号，不含拇指，不改原判。棘爪应变取最大主应变，未取百分位。对抗样本的棘爪脱离安装面，拨力和应变留空。

五张原页节选的 PDF 文件名、页号、裁剪框和摘要见 `assets/taste-sources.json`，坐标原点为 PDF 页面的左上角，单位为点。仅选与判据相关的局部。手册提供材料和器件数据，题内的验收线另列。出处图不引用案例页面或截图。
