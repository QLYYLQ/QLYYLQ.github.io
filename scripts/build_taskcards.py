#!/usr/bin/env python3
"""Build the Omnifex task-card pages from omnifex/taskcards/data/*.json.

Usage: python3 scripts/build_taskcards.py
Output: omnifex/taskcards/index.html and one <id>.html per card.
"""
import html
import json
import re
import pathlib
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS = ROOT / "omnifex" / "taskcards"
DATA = CARDS / "data"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700'
         '&family=Noto+Serif+SC:wght@600;700&family=JetBrains+Mono:wght@400;500&display=swap">')
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' "
        "height='32' fill='%23173a2d'/%3E%3Cpath d='M6 22h8l4-6h8' stroke='%23e0894c' stroke-width='3' fill='none'/%3E"
        "%3Ccircle cx='26' cy='16' r='3' fill='%23e0894c'/%3E%3C/svg%3E")
TONE = {"hard": "bad", "mid": "warn", "easy": "good", "待定": "info"}


def esc(s):
    return html.escape(s or "", quote=False)


def inline(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return s


def md(text):
    lines = text.splitlines()
    out, i, n = [], 0, len(lines)
    list_stack = []  # (indent, tag, li_open)

    def close_li_level(level):
        if level < len(list_stack) and list_stack[level][2]:
            out.append("</li>")
            list_stack[level] = (list_stack[level][0], list_stack[level][1], False)

    def close_lists(to=-1):
        while list_stack and list_stack[-1][0] > to:
            close_li_level(len(list_stack) - 1)
            out.append("</%s>" % list_stack.pop()[1])

    def is_block_start(j):
        if j >= n:
            return True
        ln = lines[j]
        if not ln.strip():
            return True
        if re.match(r"^#{1,6}\s", ln) or re.match(r"^\s*```", ln) or re.match(r"^\s*---+$", ln):
            return True
        if ln.lstrip().startswith("|"):
            return True
        if ln.lstrip().startswith(">"):
            return True
        if re.match(r"^\s*([-*+]|\d+\.)\s+", ln):
            return True
        return False

    while i < n:
        ln = lines[i]
        if not ln.strip():
            out.append("")
            i += 1
            continue
        # fenced code
        m = re.match(r"^\s*```(.*)$", ln)
        if m:
            close_lists()
            lang = m.group(1).strip()
            buf = []
            i += 1
            while i < n and not re.match(r"^\s*```", lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append('<pre class="md-code"><code%s>%s</code></pre>'
                       % (' class="language-%s"' % esc(lang) if lang else "", esc("\n".join(buf))))
            continue
        # heading
        m = re.match(r"^(#{1,6})\s+(.*)$", ln)
        if m:
            close_lists()
            level = min(6, len(m.group(1)) + 2)  # page h1 is the card title; prompt starts at h3
            out.append("<h%d>%s</h%d>" % (level, inline(m.group(2)), level))
            i += 1
            continue
        # hr
        if re.match(r"^\s*---+$", ln):
            close_lists()
            out.append('<hr class="md-hr">')
            i += 1
            continue
        # html comment marker (taste-hints) — keep visible and verbatim
        if re.match(r"^\s*<!--.*-->\s*$", ln):
            close_lists()
            out.append('<p class="md-marker">%s</p>' % esc(ln.strip()))
            i += 1
            continue
        # table
        if ln.lstrip().startswith("|") and i + 1 < n and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            close_lists()
            header = [c.strip() for c in ln.strip().strip("|").split("|")]
            rows = []
            i += 2
            while i < n and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th = "".join("<th>%s</th>" % inline(c) for c in header)
            body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows)
            out.append('<div class="tablebox md-table"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
                       % (th, body))
            continue
        # blockquote
        if ln.lstrip().startswith(">"):
            close_lists()
            buf = []
            while i < n and lines[i].lstrip().startswith(">"):
                buf.append(lines[i].lstrip()[1:].strip())
                i += 1
            out.append("<blockquote>%s</blockquote>" % inline(" ".join(buf)))
            continue
        # list item
        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", ln)
        if m:
            indent = len(m.group(1).replace("\t", "    "))
            kind = "ol" if m.group(2)[0].isdigit() else "ul"
            # dedent: close deeper levels (each closes its open li and tag)
            while list_stack and list_stack[-1][0] > indent:
                close_li_level(len(list_stack) - 1)
                out.append("</%s>" % list_stack.pop()[1])
            if not list_stack or list_stack[-1][0] < indent:
                # deeper list: parent li stays open, nesting inside it
                out.append("<%s>" % kind)
                list_stack.append((indent, kind, False))
            elif list_stack[-1][1] != kind:
                # same indent, different list type: close previous li and list
                close_li_level(len(list_stack) - 1)
                out.append("</%s>" % list_stack.pop()[1])
                out.append("<%s>" % kind)
                list_stack.append((indent, kind, False))
            else:
                close_li_level(len(list_stack) - 1)
            content = [m.group(3).strip()]
            i += 1
            while i < n and lines[i].strip() and not is_block_start(i):
                content.append(lines[i].strip())
                i += 1
            out.append("<li>%s" % inline(" ".join(content)))
            list_stack[-1] = (list_stack[-1][0], list_stack[-1][1], True)
            continue
        # paragraph
        close_lists()
        buf = [ln.strip()]
        i += 1
        while i < n and lines[i].strip() and not is_block_start(i):
            buf.append(lines[i].strip())
            i += 1
        joined = ""
        for k, piece in enumerate(buf):
            if k == 0:
                joined = piece
            elif re.search(r"[A-Za-z0-9]$", joined) and re.match(r"[A-Za-z0-9]", piece):
                joined += " " + piece
            else:
                joined += piece
        out.append("<p>%s</p>" % inline(joined))
    close_lists()
    return "\n".join(x for x in out if x)


def chip(text, tone=None):
    c = "chip" + (" " + tone if tone else "")
    return '<span class="%s">%s</span>' % (c, esc(text))


def page(title, desc, body):
    return """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<link rel="icon" href="%s">
%s
<link rel="stylesheet" href="../../assets/site.css">
<link rel="stylesheet" href="taskcards.css">
</head>
<body>
<div class="wrap">%s</div>
</body>
</html>
""" % (esc(title), esc(desc), ICON, FONTS, body)


def stat(k, v, sub=""):
    return '<div class="st"><span class="k">%s</span><span class="v">%s</span>%s</div>' % (
        esc(k), esc(v), '<span class="sub">%s</span>' % esc(sub) if sub else "")


def trial_row(t):
    passed = t.get("critical_passed")
    total = t.get("critical_total")
    crit = "—"
    if total and passed is not None:
        crit = "%d/%d" % (passed, total)
    taste = "—"
    if t.get("taste_points") is not None:
        taste = "%.2f/20" % t["taste_points"]
    outcome = t.get("outcome") or ("通过" if t.get("passed") else "未过")
    tone = "good" if outcome == "pass" else ("warn" if outcome in ("contaminated", "ungradeable") else "bad")
    label = {"pass": "通过", "fail": "未过", "contaminated": "污染", "ungradeable": "不可判",
             "no_delivery": "未交付", "error": "出错", "invalid_delivery_bug": "交付无效（运行器）"}.get(outcome, outcome)
    return ('<tr><td><b>%s</b><br><span class="muted">%s</span></td><td>%s</td><td>%s</td><td>%s</td>'
            '<td>%s</td><td>%s</td></tr>'
            % (esc(t.get("model") or ""), esc(str(t.get("round") or "")),
               esc(t.get("date") or ""), chip(label, tone), crit, taste,
               esc(", ".join(t.get("failed_critical") or []) or "—")))


def build_card(c, prev, nxt):
    line = c.get("line") or "待定"
    chips = [chip("档位：" + line, TONE.get(line))]
    if c.get("kind"):
        chips.append(chip(c["kind"].split("·")[0].strip()))
    if c.get("domain"):
        chips.append(chip("域：" + str(c["domain"])))
    if c.get("joint_type"):
        chips.append(chip("耦合：" + str(c["joint_type"])))
    crit = c.get("critical") or []
    taste = c.get("taste") or {}
    basic = [b for b in taste.get("basic") or [] if b.get("applies")]
    special = taste.get("special") or []
    header = """<header class="top">
  <div class="crumb"><a href="../../">QLYYLQ</a><span>/</span><a href="../">omnifex</a><span>/</span><a href="./">题卡</a><span>/</span><span>%s</span></div>
  <div class="eyebrow">题卡 · %s</div>
  <h1>%s</h1>
  <p class="lead">%s</p>
  <div class="chips">%s</div>
  <div class="text" style="display:grid;gap:10px">%s</div>
</header>""" % (esc(c["id"]), esc(c["id"]), inline(c["title"]), esc(c.get("project") or ""),
                "".join(chips), "".join("<p>%s</p>" % inline(p) for p in c.get("summary") or []))

    toc = ('<nav class="toc"><a href="#prompt">01 题面</a><a href="#intent">02 出题意图</a>'
           '<a href="#trials">03 模型解法</a><a href="#errors">04 错在哪</a><a href="#review">05 题面评审</a></nav>')

    # 01 prompt
    prompt = c.get("prompt") or ""
    s1 = ('<section id="prompt"><h2><span class="no">01</span>题面（完整中文版）</h2>'
          '<p class="muted">原文逐字保留，未做摘要或删节。来源：<code>%s</code>。'
          'HTML 注释标记（如 taste-hints）按原样显示。文中路径相对题包工作区。</p>'
          '<div class="promptbox md">%s</div></section>'
          % (esc(c.get("prompt_path") or ""), md(prompt)))

    # 02 intent
    rows = "".join('<tr><td class="id">%s</td><td>%s</td></tr>' % (esc(x["id"]), inline(x["name"]))
                   for x in crit)
    crit_table = ('<div class="tablebox"><table class="crit"><thead><tr><th>必过项</th><th>判什么</th></tr></thead>'
                  '<tbody>%s</tbody></table></div>' % rows) if crit else '<p class="muted">没有可解析的必过项清单。</p>'
    brows = "".join('<tr><td class="id">%s</td><td>%s</td><td>%s</td></tr>'
                    % (esc(b["id"]), inline(b["name"]), esc(b.get("why") or "")) for b in basic)
    srows = "".join('<tr><td class="id">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                    % (esc((s.get("old") + "→" if s.get("old") else "") + str(s.get("id"))),
                       inline(s.get("name") or ""), inline(s.get("pref") or ""), inline(s.get("source") or ""))
                    for s in special)
    s2 = ('<section id="intent"><h2><span class="no">02</span>出题意图与考察点</h2>'
          '<div class="facts">%s%s</div>'
          '<p>%s</p>'
          '<h3>必过项（critical）</h3><p class="muted">%s 任一不过即 0 分，不进分数统计。</p>%s'
          '<h3>品味项（taste，基础 + 专项）</h3><p class="muted">%s</p>'
          '<div class="tablebox"><table><thead><tr><th>基础项</th><th>名称</th><th>为什么适用</th></tr></thead><tbody>%s</tbody></table></div>'
          '<div class="tablebox"><table><thead><tr><th>专项项</th><th>判什么</th><th>优选值</th><th>出处</th></tr></thead><tbody>%s</tbody></table></div>'
          '</section>'
          % (stat("档位", line, c.get("line_basis") or ""),
             stat("必过 / 品味", "%d 项 / %d+%d 项" % (len(crit), len(basic), len(special)), "基础 + 专项，各 1 分"),
             inline(c.get("change_surface") or ""),
             esc(c.get("critical_note") or "按题包 status.json 与判分器参考结果。"), crit_table,
             esc(taste.get("note") or taste.get("scheme") or ""), brows, srows))

    # 03 trials
    trials = c.get("trials") or []
    if trials:
        trows = "".join(trial_row(t) for t in trials)
        ttable = ('<div class="tablebox"><table><thead><tr><th>模型 / 轮次</th><th>日期</th><th>结果</th><th>必过</th>'
                  '<th>品味</th><th>没过的必过项</th></tr></thead><tbody>%s</tbody></table></div>' % trows)
        notes = []
        for t in trials:
            k = str(t.get("round"))
            note = (c.get("trial_notes") or {}).get(k)
            if note:
                notes.append('<li><b>%s · %s</b>：%s</li>' % (esc(t.get("model") or ""), esc(k), inline(note)))
        tn = ('<ul class="notes">%s</ul>' % "".join(notes)) if notes else ""
        s3 = ('<section id="trials"><h2><span class="no">03</span>模型实际解法</h2>'
              '<p>%s</p>%s%s<p class="muted">分数是各次试做记录里的原值；必过 x/y 由该次记录的 failed_critical 与本题 critical 总数还原，'
              '记分口径不完全相同，不能横向比较。没有记录“用什么思路”的轮次只列结果，不补写过程。</p></section>'
              % (inline(c.get("trials_note") or "以下为已有试做记录。"), ttable, tn))
    else:
        s3 = ('<section id="trials"><h2><span class="no">03</span>模型实际解法</h2>'
              '<p class="muted">无试做记录。本题已发布，但还没有可计入的模型试做；不补造结果。</p></section>')

    # 04 errors
    errs = c.get("errors") or []
    if errs:
        items = []
        for e in errs:
            items.append('<li><div class="eh"><b>%s</b>%s</div><p>%s</p>%s</li>'
                         % (inline(e.get("what") or ""), chip(e.get("kind") or ""),
                            inline(e.get("detail") or ""),
                            ('<p class="src">证据：%s</p>' % inline(e["evidence"])) if e.get("evidence") else ""))
        s4 = ('<section id="errors"><h2><span class="no">04</span>错在哪</h2>'
              '<p>逐条列出失败或扣分项，并区分模型能力、题面歧义、判分器误判、环境问题。'
              '有复核记录的按复核结论写。</p><ul class="errs">%s</ul></section>' % "".join(items))
    else:
        s4 = ('<section id="errors"><h2><span class="no">04</span>错在哪</h2>'
              '<p class="muted">没有失败记录，或没有逐项复核材料。未把“没跑”写成“通过”。</p></section>')

    # 05 review
    rv = c.get("review") or {}

    def qlist(items, label):
        if not items:
            return '<p class="muted">没有发现。</p>'
        out = []
        for x in items:
            out.append('<li><blockquote>%s</blockquote><p>%s</p></li>'
                       % (inline(x.get("quote") or ""), inline(x.get("why") or "")))
        return '<ul class="quotes">%s</ul>' % "".join(out)

    def lines(items):
        if not items:
            return ""
        return "<ul>%s</ul>" % "".join("<li>%s</li>" % inline(x) for x in items)

    s5 = ('<section id="review"><h2><span class="no">05</span>Prompt 设计评审</h2>'
          '<p><b>泄漏答案或过多次优做法</b></p>%s'
          '<p><b>要求是否自洽 / 歧义</b></p>%s'
          '<p><b>信息量</b>　%s</p><p>%s</p>'
          '<p><b>品味提示（taste-hints）</b></p><p>%s</p>'
          '<p><b>建议保留</b></p>%s'
          '<p><b>建议删改</b></p>%s'
          '</section>'
          % (qlist(rv.get("leaks"), "泄漏"), qlist(rv.get("ambiguities"), "歧义"),
             esc(rv.get("info") or "—"), inline(rv.get("info_note") or ""),
             inline(rv.get("taste_hints") or "—"), lines(rv.get("keep")), lines(rv.get("cut"))))

    srcs = c.get("sources") or []
    src_html = ""
    if srcs:
        items = []
        for s in srcs:
            if s.startswith("http"):
                items.append('<span><a href="%s">%s</a></span>' % (esc(s), esc(s)))
            else:
                items.append("<span>%s</span>" % esc(s))
        src_html = '<section><h3>出处</h3><div class="srcs">%s</div></section>' % "".join(items)

    pager = []
    pager.append('<a href="%s.html"><span class="eyebrow">上一个</span><span>%s</span></a>'
                 % (prev["id"], esc(prev["short"])) if prev else "<span></span>")
    pager.append('<a href="%s.html"><span class="eyebrow">下一个</span><span>%s</span></a>'
                 % (nxt["id"], esc(nxt["short"])) if nxt else "<span></span>")
    body = "\n".join([header, toc, s1, s2, s3, s4, s5, src_html,
                      '<nav class="pager">%s</nav>' % "".join(pager),
                      '<footer class="site"><a href="./">全部题卡</a><a href="../">Omnifex</a><a href="../../">QLYYLQ</a></footer>'])
    return page("%s · %s" % (c["short"], c["project"]), c.get("short") or c["title"], body)


def build_index(cards):
    by = {}
    for c in cards:
        by.setdefault(c.get("line") or "待定", []).append(c)
    order = ["hard", "mid", "easy", "待定"]
    parts = ["""<header class="top">
  <div class="crumb"><a href="../../">QLYYLQ</a><span>/</span><a href="../">omnifex</a><span>/</span><span>题卡</span></div>
  <div class="eyebrow">Omnifex · 已发布题卡</div>
  <h1>Omnifex 题卡</h1>
  <p class="lead">每道已发布题一张卡：完整题面、出题意图与必过/品味项、模型试做记录、失败归因，以及题面本身的设计评审（是否泄漏答案、是否自洽、品味提示是否越界）。题面逐字保留，判分数字来自题包与试做记录。</p>
</header>"""]
    total = len(cards)
    ntrials = sum(1 for c in cards if c.get("trials"))
    parts.append('<div class="figures">%s%s%s</div>' % (
        stat("题卡", str(total)), stat("有试做记录", str(ntrials), "其余写“无试做记录”"),
        stat("必过项合计", str(sum(len(c.get("critical") or []) for c in cards)))))
    for line in order:
        cs = by.get(line, [])
        if not cs:
            continue
        rows = []
        for c in cs:
            crit = c.get("critical") or []
            taste = c.get("taste") or {}
            nb = sum(1 for b in taste.get("basic") or [] if b.get("applies"))
            ns = len(taste.get("special") or [])
            tr = c.get("trials") or []
            best = tr[0] if tr else None
            tr_txt = "—"
            if tr:
                tr_txt = "%d 次" % len(tr)
            rows.append('<tr><td><a href="%s.html"><b>%s</b></a><div class="muted">%s</div></td>'
                        '<td>%s</td><td>%s</td><td>%d / %d+%d</td><td>%s</td></tr>'
                        % (c["id"], esc(c.get("short") or c["title"]), esc(c.get("project") or ""),
                           chip(line, TONE.get(line)), esc(str(c.get("domain") or "")),
                           len(crit), nb, ns, tr_txt))
        parts.append('<section class="cgroup"><h2>%s<span class="no">%d 道</span></h2>'
                     '<div class="tablebox"><table><thead><tr><th>题卡</th><th>档位</th><th>域</th>'
                     '<th>必过 / 品味</th><th>试做</th></tr></thead><tbody>%s</tbody></table></div></section>'
                     % ({"hard": "hard", "mid": "mid", "easy": "easy", "待定": "档位待定"}[line], len(cs), "".join(rows)))
    parts.append('<footer class="site"><a href="../">Omnifex</a><a href="../cases/">案例</a><a href="../../">QLYYLQ</a></footer>')
    return page("Omnifex 题卡", "每道已发布题的完整题面、判分项、试做记录和题面评审。", "\n".join(parts))


def main():
    cards = []
    for p in sorted(DATA.glob("*.json")):
        if p.name.startswith("_"):
            continue
        cards.append(json.loads(p.read_text(encoding="utf-8")))
    order = {"hard": 0, "mid": 1, "easy": 2, "待定": 3}
    cards.sort(key=lambda c: (order.get(c.get("line"), 9), c.get("project") or "", c["id"]))
    for i, c in enumerate(cards):
        prev = cards[i - 1] if i else None
        nxt = cards[i + 1] if i + 1 < len(cards) else None
        (CARDS / ("%s.html" % c["id"])).write_text(build_card(c, prev, nxt), encoding="utf-8")
    (CARDS / "index.html").write_text(build_index(cards), encoding="utf-8")
    print("built %d task cards" % len(cards))


if __name__ == "__main__":
    main()
