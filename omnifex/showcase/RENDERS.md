# Omnifex 展示页的构成图与案例图

页面、图表和判分摘录按 2026 年 12 月 14 日 10:16（北京时间）的记录生成。归档目录按题号去重。复核未结束时沿用最近一次确认的难度，还没有确认结果的题标为待定。每项检查的分数和测量值见 `assets/content.json` 中 `cases.list` 对应的 `evidence` 文件。

## 构成与试做统计

在 `omnifex/showcase` 目录运行。保留当前快照时，直接从站内 JSON 重建。

```sh
python3 render/sankey_build.py
python3 render/sync_rollouts.py
python3 -I render/novelty_check.py
```

需要刷新数据时，先运行 `python3 render/tier_snapshot.py "$PROJECT"`。其中 `PROJECT` 是本地 Omnifex 工程根目录。题名在 `render/task_titles.txt`。按题号合并已导出的难度、Neon 确认结果和 Sonnet 同题报告。总表尚未更新时，抽取有完整判分和明确复核结论的逐题报告。导出到网站的字段只有题号、题名、分类、难度及同题统计所需的读数。

- `assets/mix.json` 生成 06 / MIX、题目清单、按领域和题型的数量表，以及 `render/sankey.svg`。小屏保留五个领域与难度，展开明细表可查看 18 类题型。色带端点与相应色块共用一套坐标。
- `assets/rollouts.json` 只统计 Neon 已通过且 Sonnet 5.5 也有明确结果的同题试做。每道题只计一次。四组配对品味分附两份报告的 SHA-256。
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
"$PY" -B render/hb_break_probe.py "$WORK" "$WORK/opus_layer2b_new" "$WORK/opus.json"
"$PY" -B render/hb_break_render.py "$WORK/opus_layer2b_new"
"$PY" -I -B render/hb_stress_solve.py "$PROJECT" "$WORK/stress"
"$PY" -I -B render/hb_stress.py "$WORK/stress"
```

Astra 的两份脚本另需解压后的原始工作区 `ASTRA`。复核时只保留导向销和题目规定不能拆的零件。

```sh
REPORT="$PROJECT/data/continuation_20261212/astra63_hard/results/relay_hackberry_layer2b/release/verifier/report.json"
"$PY" -B render/hb_astra_probe.py "$ASTRA" "$WORK" "$REPORT"
"$PY" -B render/hb_astra.py "$ASTRA"
```

交互图的 GLB 保留了毫米坐标、原始着色和每个顶点的应力与判分掩码。滑杆在固定接触条件下按比例缩放线弹性解，随后按原色标着色。100% 对应归档工况。网页不预测裂纹扩展或寿命。

## 案例 2 · epaper_logger_213_18650（mid，PCB + 外壳）

Neon 和 Sonnet 的两份原始交卷都已从归档取回，同版本复评，摘要和原件哈希见 `assets/case-mid.json`。

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `epaper-01-v1-vs-v2.png` | 1600×920 | 左 V1 起点（1.54 寸屏、无 18650 仓），右 V2 参考解（窗口 49.35 × 24.50、18650 仓 67.6 × 18.6、整机 80.6 cm³）。两边的 OpenSCAD 源码各自 `--backend=Manifold` 导出前后壳 STL 再渲。 | 3D 渲染 |
| `epaper-02-window.png` | 1600×1200 | 以屏幕显示区为基准比较两扇同宽的窗口。Neon 左侧留 0.325 mm，Sonnet 左侧遮挡 1.475 mm。 | 判分数据尺寸图 |

```
$PY -B render/c2_epaper_split.py "$PROJECT"    # -> epaper-01（STL 写入临时目录）
$PY -B render/c2_epaper_window.py   # -> epaper-02
```

输入：`data/diversity_hard_20261207/tasks/epaper_logger_213_18650/public/CAD/*.scad`（V1）、
`…/grader_only/reference/CAD/*.scad`（V2）、`assets/case-mid.json#submissions`。

## 案例 3 · joint_pifinder_optics_baffle（hard，光学 / 装配）

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `pifinder-01-ref-vs-neon.png` | 1600×1216 | 左参考解、右 Gemini 4 Neon 交付，同一相机同一比例。体积差：129.2 cm³ vs 186.0 cm³（+44%），底座几乎翻倍。判决 6/6 vs 4/6。 | 3D 渲染 |
| `pifinder-02-wall.png` | 1600×1080 | 把本题判分器自己的 `sample_wall_thickness`（4 275 个采样点）对 Neon 交付重跑：< 1.0 mm 的只有 14 个点，全在两处，0.8845 mm，Z 17.55–20.63；图上红点就是这 14 个点。右侧列 C2 / C3 三项读数。 | 3D 渲染 + 判分器采样点投影 |

```
$PY -B render/pifinder_wall_probe.py   # 复跑判分器的壁厚采样，打印 14 个点
$PY -B render/c3_pifinder_split.py "$PROJECT"     # -> pifinder-01
$PY -B render/c3_pifinder_wall.py      # -> pifinder-02
```

输入：`data/new_tasks_20261210/joint_pifinder_optics_baffle/reference/cad/*.step`、
Neon 试做目录下的 `work/cad/*.step`、
`…/checks/geomlib.py`。

## 案例 4 · hp_pwrman_bus_sag（hard，固件 / 电源）

两幅图对照参考解与 Opus 5.5 第二次交卷，数据来自 `assets/case-pwrman.json` 的 `regrade`。

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `pwrman-01-elf-and-adc.png` | 1600×1150 | 40 秒内读取电压 3,048 次和 0 次，以及在 19.5 V 下六个端口各自报出的电流。 | 仿真读数 |
| `pwrman-02-timeline.png` | 1600×1050 | 母线在 5.00 s 跌到 19.8 V、15.00 s 抬回 20.6 V。参考解 5.92 s 压到 3 A（反应 0.92 s）、45.83 s 解除（站稳 30.83 s）；Opus 一直 5000 mA。 | 数据图（按判分器时刻重绘，非示波器波形） |

```
$PY -B render/c4_pwrman.py            # -> pwrman-01
$PY -B render/c4b_pwrman_timeline.py  # -> pwrman-02
```

## 案例 5 · natb_hx_glider_hdmirx（hard，PCB 布线）

`../glider-routing/maps.js` 保存两份 KiCad 交卷的走线、过孔、焊盘和未连端点，坐标单位为 mm。交互图与下列两张图共用 `assets/glider-board.js`，均由正面观察，隐藏铺铜和丝印。安装 Playwright 和 Chrome 后，在 `showcase/` 执行 `node render/glider.cjs` 即可从板图数据重新生成两张 PNG。

| 文件 | 尺寸 | 取景与读数 |
|---|---|---|
| `glider-compare.png` | 1600 × 850 | 同坐标放大像素总线中段，黑线标出 G5，左右分别为 Astra、Opus |
| `glider-thermal.png` | 1600 × 800 | 分别以 U15 中心对齐，显示正面 5 × 5 mm 散热焊盘和过孔，框内孔数为 0 和 18 |

`assets/case-glider.json` 摘录两份同版判分报告。逐网铜长、双路径与起点哈希见 `../glider-routing/evidence.json`。铜长按 KiCad 原始精度累加后再四舍五入。两次运行的初始板文件与预算不同。

## 案例 6 至 12

| 案例 | 文件 | 画面和来源 |
|---|---|---|
| SSG-48 夹爪 | `gripper.py`、`gripper_section.py` | 用判分器的 11 个开合姿势同步渲染两副夹爪，并对支架根部剖切。 |
| BekantX 桌沿控制器 | `enclosure.py` | 从两份交卷的 STEP 渲染护罩、装配和拆开后的零件。 |
| MRF2 测距罩 | `rangefinder.py` | 遮光罩正反两面和电容槽底厚度。 |
| LGAL 加药泵 | `doser.py` | 按原始模型显示盖板、按键和开口的位置。单独的朝向诊断保留在数据文件中。 |
| 吉他效果器 | `assets/case-pedal.js` | 按交卷仿真记录回放踏板、静音和继电器切换的时刻。 |
| Sensor Watch 计步表 | `assets/case-watch.json` | 以仿真中处理器的活跃时间估算平均电流。表和电池为 SVG 示意图。 |
| Racer 赛车 | `racer.py` | 用两份交卷的原始 STEP 通过光心剖切，按 K07 检查的光线方向投影。Astra 的发布包无法解析判分器的报告格式，两份交卷用相同的检查器复核。 |

前四张首页缩略图随各自案例出图。运行 `"$PY" -B render/c5_thumbs.py` 可重建拼图。其余脚本的文件头列出输入顺序。网页只提供渲染结果与判分摘录，原始交卷和完整判分报告保留在本地。
