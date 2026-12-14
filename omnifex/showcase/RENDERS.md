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

## 案例 1 · relay_hackberry_layer2b（hard，灵巧手 / 承重结构）

| 文件 | 尺寸 | 内容 | 类型 |
|---|---|---|---|
| `hackberry-01-ref-vs-opus.png` | 1600×1300 | 左参考解 15 件、右 Opus 5.5 交付 33 件，同一相机同一比例；下面是各自传动舱的等比例放大。同一画布，橙标为参考解新增/替换的 8 件。 | 3D 渲染 |
| `hackberry-02-section-pin.png` | 1600×1100 | 在 z = −11.0 mm 处对 Opus 交付的整手做水平剖切（build123d 真截面，非示意）：pin_guide 这颗销两端到掌壁只有 0.05 / 0.30 mm，四周 0.75 mm，2 mm 镊子伸不进。右侧列出这份交付未通过的四项（C6 3.27×、C9 264.5 MPa、C10 取不出、C11 份额 0.0）。 | 剖面几何 + 数据 |
| `hackberry-03-fea.png` | 1600×1150 | 对 `hand/lever_l1.step` 做线弹性静力：gmsh C3D4 0.42 mm（3 042 节点 / 9 683 单元）→ CalculiX 2.23，E = 3160 MPa、ν = 0.38。枢轴孔壁全约束，中间销孔壁余弦分布 50 N 沿 +Y（距枢轴 4.5 mm）。峰值 239.9 MPa 在孔边 (23.7, −99.6, 4.0)，最大位移 1.37 mm。 | 有限元仿真（演示工况） |

命令与输入：

```
$PY -B render/c1_hand_split.py "$PROJECT"      # -> hackberry-01
$PY -B render/c1_hand_section.py "$PROJECT"    # -> hackberry-02
$PY -B render/fea_hand.py           # 网格 + 求解，写 render/_fea_hand/{vm.npy,X.npy,job.frd}
$PY -B render/c1_hand_fea.py "$PROJECT"        # -> hackberry-03
```

输入（只读）：

- `data/hard_tasks_20261204/relay_hackberry/layer2b/grader_only/reference/hand/*.step`（15 件）
- `…/grader_only/samples/opus_layer2b_new/hand/*.step`（33 件）
- 判分见 `assets/case-dexterous.json`。50 N 静力演示和 C9 的舵机堵转测试使用不同载荷，两组应力分开报告。
- 射线求交（0.05 / 0.30 / 0.75 / 2.35 mm）：`IntCurvesFace_ShapeIntersector` 对交付的 `palm.step`，结果写进 `hackberry-02` 的图注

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
