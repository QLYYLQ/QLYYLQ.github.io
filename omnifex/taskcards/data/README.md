# 题卡数据

每道已发布题一份 `<id>.json`，由 `tools/taskcards/build_cards.py` 合成：

- `tools/taskcards/out/facts/<id>.json`：从题包只读抽取的事实（题面全文、判分项、品味项、试做、复核路径）。
- `tools/taskcards/judgments/<id>.json`：判断层写的出题意图、失败归因、题面评审。

站点侧由 `scripts/build_taskcards.py` 生成 `index.html` 和每题一个 `<id>.html`。改数据后先重建 HTML，再跑 `python3 scripts/check_site.py`。

字段：

| 字段 | 内容 |
| --- | --- |
| `id`、`package`、`title`、`project`、`short` | 题包标识、标题、项目、索引短标题 |
| `kind`、`line`、`domain`、`joint_type`、`operator` | 题型/层级/域/耦合/出题算子 |
| `summary`、`change_surface` | 出题意图段落和改动面 |
| `prompt` | 题包 `task.md` 全文，逐字保留 |
| `critical` | 必过项 `{id, name, passed}`，`name` 是中文短名或判分器原文 |
| `taste.basic`、`taste.special` | 11-30 基础+专项口径；专项含 `pref` 和 `source` |
| `trials` | 试做记录：模型、轮次、日期、结果、必过 x/y、品味、失败项 |
| `errors` | 失败/扣分归因，`kind` 区分模型能力、题面歧义、判分器误判、环境问题、题包问题（已修） |
| `review` | 题面评审：leaks、ambiguities、info、taste_hints、keep、cut |
| `thresholds`、`reviews`、`sources` | 阈值出处摘要、复核材料路径、出处 |

题面评审里的 `quote` 必须是 `prompt` 的逐字子串，`tools/taskcards/validate.py` 会校验。
