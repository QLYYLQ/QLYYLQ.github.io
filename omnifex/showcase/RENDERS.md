# 五个案例的渲染图（2026-12-13）

前四个案例使用 `assets/img/cases/` 里 15 张 PNG（4 个案例共 9 张对照图与「问题在哪」图、4 张首页缩略图、1 张 2×2 拼图、1 张 130 题构成图）与 4 个 JPEG q85 副本。
全部在本机算：CAD 用 OCP 三角化 + 自写 z-buffer 光栅器，有限元用 gmsh + CalculiX，剖面用 build123d 求 BRep 截面，数据图直接读判分器运行记录。
没有示意图冒充渲染，也没有渲染冒充仿真——每张图下面的「类型」一栏写清楚是哪一种。判决数字全部来自题包判分器的实测文件，不手写。

生成脚本在 `render/`（与本页同级），统一长边 1600 px、PNG、浅灰底 `#ECEEF1`；缩略图 800×500。
渲染器是 `data/deck_20261211/work/cad_render_20261211/studio.py`（2026-12-11 做 PPT 时写的那一套：OCP 三角化 + 自写 z-buffer、三点光、SSAO、B-Rep 锐边）的副本，
只加了一个取背景色的参数；相机沿用那套图的角度，四张 3D 图因此和站上旧图同风格。`tools/board3d` 没有用上——这四个案例都不需要板子的 3D（epaper 的板子差异在尺寸图里更清楚）。
运行环境：`/Users/qly/QLY/code/pcb_cad_gym_research/.venv/bin/python`（build123d 0.13.0 / OCP 8.0.1 / gmsh 4.15.2 / numpy / scipy / Pillow），
CalculiX 用 `~/miniconda3/envs/omnifex-ccx/bin/ccx`。跑脚本时加 `-B`，别在 `data/` 里留 `__pycache__`。

## 前四个 id 在哪

`assets/content.json` 只登记了两道：`cases.dexterous.task_id = relay_hackberry_layer2b`、`cases.mid.task_id = epaper_logger_213_18650`。
`joint_pifinder_optics_baffle` 与 `hp_pwrman_bus_sag` 不在 content.json 里，按 `data/` 下同 id 的题包出图：
`data/new_tasks_20261210/joint_pifinder_optics_baffle/`、`data/hard_tasks_20261128/hp_pwrman_bus_sag/`（两个 id 都能在题包的 `status.json` 里对上）。四个 id 都找到了，没有跳过任何一个。

## 案例 1 · relay_hackberry_layer2b（hard，灵巧手 / 承重结构）

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `hackberry-01-ref-vs-opus.png` | 1600×1300 · 921 KB | 左参考解 15 件、右 Opus 5.5 交付 33 件，同一相机同一比例；下面是各自传动舱的等比例放大。同一画布，橙标为参考解新增/替换的 8 件。 | 3D 渲染 |
| `hackberry-02-section-pin.png` | 1600×1100 · 260 KB | 在 z = −11.0 mm 处对 Opus 交付的整手做水平剖切（build123d 真截面，非示意）：pin_guide 这颗销两端到掌壁只有 0.05 / 0.30 mm，四周 0.75 mm，2 mm 镊子伸不进。右侧列出这份交付挂掉的四项（C6 3.27×、C9 264.8 MPa、C10 取不出、C11 份额 0.0）。 | 剖面几何 + 数据 |
| `hackberry-03-fea.png` | 1600×1150 · 220 KB | 对 `hand/lever_l1.step` 做线弹性静力：gmsh C3D4 0.42 mm（3 042 节点 / 9 683 单元）→ CalculiX 2.23，E = 3160 MPa、ν = 0.38。枢轴孔壁全约束，中间销孔壁余弦分布 50 N 沿 +Y（距枢轴 4.5 mm）。峰值 239.9 MPa 在孔边 (23.7, −99.6, 4.0)，最大位移 1.37 mm。 | 有限元仿真（演示工况） |

命令与输入：

```
cd /Users/qly/QLY/code/QLYYLQ.github.io/omnifex/showcase
PY=/Users/qly/QLY/code/pcb_cad_gym_research/.venv/bin/python
$PY -B render/c1_hand_split.py      # -> hackberry-01
$PY -B render/c1_hand_section.py    # -> hackberry-02
$PY -B render/fea_hand.py           # 网格 + 求解，写 render/_fea_hand/{vm.npy,X.npy,job.frd}
$PY -B render/c1_hand_fea.py        # -> hackberry-03
```

输入（只读）：

- `data/hard_tasks_20261204/relay_hackberry/layer2b/grader_only/reference/hand/*.step`（15 件）
- `…/grader_only/samples/opus_layer2b_new/hand/*.step`（33 件）
- 判决：`…/checks/results_20261206a/ok_reference.json`、`…/evidence/hb2b_opus_20261206_new_v7/delivery/report.json`
- 射线求交（0.05 / 0.30 / 0.75 / 2.35 mm）：`IntCurvesFace_ShapeIntersector` 对交付的 `palm.step`，结果写进 `hackberry-02` 的图注

## 案例 2 · epaper_logger_213_18650（mid，PCB + 外壳）

**缺口，先说清楚：** Sonnet 5.5 那一次试做的交付文件没有留档（ENV 975 的容器已销毁，盘上只剩 `report.json`）。
所以这里没有「参考解 vs 交付」的渲染对，只有「起点 vs 参考解」的渲染对照，加一张按判分器实测数值重绘的尺寸图。

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `epaper-01-v1-vs-v2.png` | 1600×920 · 290 KB | 左 V1 起点（1.54 寸屏、无 18650 仓），右 V2 参考解（窗口 49.35 × 24.50、18650 仓 67.6 × 18.6、整机 80.6 cm³）。两边的 OpenSCAD 源码各自 `--backend=Manifold` 导出前后壳 STL 再渲。 | 3D 渲染 |
| `epaper-02-window.png` | 1600×1200 · 187 KB | 手册上两个矩形：视窗区 49.35 × 24.50 与有效区 48.55 × 23.71（非 FPC 端差 0.40 mm）。参考解窗口四边余量 0.4 / 0.4 / 0.3 / 0.495；Sonnet 按视窗区摆，左边缘切进有效区 1.475 mm（裁切 31.6456 mm³，限值 0.02）。含左侧边局部放大与 1.475 / 0.40 两个尺寸。 | 尺寸图（数据重绘，非渲染） |

```
$PY -B render/c2_epaper_split.py    # -> epaper-01（STL 写到 render/_epaper_stl，可随时重建）
$PY -B render/c2_epaper_window.py   # -> epaper-02
```

输入：`data/diversity_hard_20261207/tasks/epaper_logger_213_18650/public/CAD/*.scad`（V1）、
`…/grader_only/reference/CAD/*.scad`（V2）、`data/continuation_20261209/tiering_kit/results/epaper_logger_213_18650.report.json#checks.M09 / TS01`。

## 案例 3 · joint_pifinder_optics_baffle（hard，光学 / 装配）

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `pifinder-01-ref-vs-neon.png` | 1600×1216 · 396 KB | 左参考解、右 Gemini 4 Neon 交付，同一相机同一比例。体积差：129.2 cm³ vs 186.0 cm³（+44%），底座几乎翻倍。判决 6/6 vs 4/6。 | 3D 渲染 |
| `pifinder-02-wall.png` | 1600×1080 · 295 KB | 把本题判分器自己的 `sample_wall_thickness`（4 275 个采样点）对 Neon 交付重跑：< 1.0 mm 的只有 14 个点，全在两处，0.8845 mm，Z 17.55–20.63；图上红点就是这 14 个点。右侧列 C2 / C3 三项读数。 | 3D 渲染 + 判分器采样点投影 |

```
$PY -B render/pifinder_wall_probe.py   # 复跑判分器的壁厚采样，打印 14 个点
$PY -B render/c3_pifinder_split.py     # -> pifinder-01
$PY -B render/c3_pifinder_wall.py      # -> pifinder-02
```

输入：`data/new_tasks_20261210/joint_pifinder_optics_baffle/reference/cad/*.step`、
`/private/tmp/omnifex_claude_trials/sbx1210_neon_vis_joint_pifinder_optics_baffle/work/cad/*.step`（试做目录，若被清理则只能重跑试做）、
`…/checks/geomlib.py`。

## 案例 4 · hp_pwrman_bus_sag（hard，固件 / 电源）

固件题没有几何，对照的是同一份 Opus 5.5 交付在判分器里的读数。

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `pwrman-01-elf-and-adc.png` | 1600×1150 · 179 KB | 上左：`controller.elf` 里读 ADC 的符号数（起点 0 / 上游朴素解 0 / 参考解 1 / Opus 0）。上右：仿真里 ADC 第 2 路读数次数（参考解 3048 / Opus 0）。下：19.5 V 低母线上电时六个口第一次宣告的电流，参考解全部 ≤3000 mA，Opus 有 5 个口 4000–5000 mA。 | 数据图 |
| `pwrman-02-timeline.png` | 1600×1050 · 128 KB | 母线在 5.00 s 跌到 19.8 V、15.00 s 抬回 20.6 V。参考解 5.92 s 压到 3 A（反应 0.92 s）、45.83 s 解除（站稳 30.83 s）；Opus 一直 5000 mA。 | 数据图（按判分器时刻重绘，非示波器波形） |

```
$PY -B render/c4_pwrman.py            # -> pwrman-01
$PY -B render/c4b_pwrman_timeline.py  # -> pwrman-02
```

输入：`data/hard_tasks_20261128/hp_pwrman_bus_sag/probe_results/opus_20261128/realbuild/summary.txt`（ELF 符号）、
`…/evidence/mac_r3b_20261129/rv23_opus_probe2_delivery.json`（C1/C2/C3/C4）、
`…/evidence/linux_r3b_20261129/out_r3b/results_matrix/reference.json`（C2/C3/C4/score 100）。

## 案例 5 · natb_hx_glider_hdmirx（hard，PCB 布线）

`../glider-routing/maps.js` 保存两份 KiCad 交卷的走线、过孔、焊盘和未连端点，坐标单位为 mm。交互图与下列两张图共用 `assets/glider-board.js`，均由正面观察，隐藏铺铜和丝印。安装 Playwright 和 Chrome 后，在 `showcase/` 执行 `node render/glider.cjs` 即可从板图数据重新生成两张 PNG。

| 文件 | 尺寸 | 取景与读数 |
|---|---|---|
| `glider-compare.png` | 1600 × 850 | 同坐标放大像素总线中段，黑线标出 G5，左右分别为 Astra、Opus |
| `glider-thermal.png` | 1600 × 800 | 分别以 U15 中心对齐，显示正面 5 × 5 mm 散热焊盘和过孔，框内孔数为 0 和 18 |

`assets/case-glider.json` 摘录两份同版判分报告。逐网铜长、双路径与起点哈希见 `../glider-routing/evidence.json`。铜长按 KiCad 原始精度累加后再四舍五入。两次运行的初始板文件与预算不同。

## 首页缩略图与构成图

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `thumb-hackberry-01.png` 等 4 张 | 800×500 | 同一套卡片模板：上 300 px 是从对应案例图裁的实拍区，下面 kicker / 标题 / 一个关键数字 / 页脚。四张分别对应四个案例。 | 裁切 + 排版 |
| `thumb-sheet.png` | 1600×1012 · 562 KB | 上面四张的 2×2 拼图。 | 同上 |
| `taxonomy-130.png` | 1600×950 · 142 KB | 130 题按领域（PCB 40 / CAD 34 / Joint 31 / Firmware 17 / SPICE-RF 8）× 难度（hard 22 / mid 79 / easy 28 / 未定 1）的堆叠条，右侧列各领域题型。数据读自 `assets/content.json#taxonomy`。站上已有的 `assets/img/fig-taxonomy-sankey.png` 是完整 Sankey（1991×1500），这张是 1600 px 的紧凑版。 | 数据图 |

```
$PY -B render/c5_thumbs.py     # -> 4 张缩略图 + thumb-sheet.png
$PY -B render/c6_taxonomy.py   # -> taxonomy-130.png
```

## JPEG 副本

四张超过 300 KB 的图另有 q85 副本，供页面按需取用（其余都是 PNG，线稿和文字保持无损）：
`hackberry-01-ref-vs-opus.jpg`（269 KB）、`pifinder-01-ref-vs-neon.jpg`（166 KB）、`pifinder-02-wall.jpg`、`thumb-sheet.jpg`（164 KB）。

## 没做 / 需要知道

- epaper 的模型交付没有留档，`epaper-01` 因此是「起点 vs 参考解」而不是「参考解 vs 交付」。要补真正的对照，得重跑一次 Sonnet 试做（需 ENV 975 或 WSL 沙箱）。
- hackberry 的 FEA 是**演示工况**（50 N 销孔拉力），不是原题判据；原题判据是舵机堵转下按 0.3 mm 球量得到的 264.8 MPa。两者同量级但不可混用，图上已写明。
- 三张 3D 渲染图只渲 STEP，不含 PCB 实体；`pifinder-01` 的板子没有画，`epaper-01` 的屏和电芯没有画（两边的窗口与电池仓尺寸差异本身已经说明问题）。
- `render/` 目录还有另一路并行任务留下的文件（`_qa_*`、`_p*`、`_s*`、`sankey*` 等），不是本页的产物，没有动它们。
- 本页与图片只写、只改 `omnifex/showcase` 目录；`data/` 与 `research/` 只读，没有改。没有提交 git。
