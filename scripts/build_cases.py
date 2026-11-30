#!/usr/bin/env python3
"""从 omnifex/cases/data/*.json 生成案例详情页和案例索引。

用法：python3 scripts/build_cases.py

每个案例一份 JSON，字段见 omnifex/cases/data/README.md。图片放 omnifex/cases/img/<id>/，
JSON 里写相对 omnifex/cases/ 的路径。正文是段落列表，支持 `代码`、**加粗**、[文字](链接)。
"""
import html
import json
import pathlib
import re
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
CASES = ROOT / "omnifex" / "cases"
DATA = CASES / "data"

GROUPS = [
    ("grader", "判分本身会出错", "A 批 15 道里有 10 道的检查要修。误判有两个方向：太严会拒掉合理解，太松会放过错误解。题面本身也会写错。"),
    ("hard", "模型真做不到的", "修好检查后仍失败的几道里，最典型的三类：整板布线、板与外壳的空间关系、缩板。"),
    ("round2", "第二轮的新问题", "11-12 第二轮试做里最能说明问题的几道：检查全过但审计推翻、检查误判却另有真错、复核员判错、工作区泄题。"),
    ("source", "题源、加工与核验", "来自稚晖君仓库和专有格式重筛，逐例区分材料核实、题包加工、开发试做和构题撤回。"),
]
TIERS = [
    ("hard", "hard：强模型（Opus）也做不下来", "Opus 开发期试探没过，并经复判确认是真失败，不是判分器或题面的问题。定档规矩见案例里的出处。"),
    ("mid", "mid：Opus 能做，Sonnet 做不了", "Opus 过、Sonnet 挂（按 11-29 的规矩：差得远且挂得真就直接定，差一点再跑一次）。"),
    ("easy", "easy：Sonnet 也能做", "Sonnet 开发期试探一次通过，或复测后翻成通过。"),
    ("待定", "档位待定", "还在试做，或只有估计、没有实测的档位记录。拿不准的一律放这里，不猜。"),
    ("非题目", "方法、校准和工具（不是题目）", "案例讲的是方法、工具核实或材料调研，没有档位。"),
]
FOLDED_TIERS = {"待定"}
TIER_TONE = {"hard": "bad", "mid": "warn", "easy": "good", "待定": "info", "非题目": None}
TONES = {"good", "bad", "warn", "info"}

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700'
         '&family=Noto+Serif+SC:wght@600;700&family=JetBrains+Mono:wght@400;500&display=swap">')
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' "
        "height='32' fill='%23173a2d'/%3E%3Cpath d='M6 22h8l4-6h8' stroke='%23e0894c' stroke-width='3' fill='none'/%3E"
        "%3Ccircle cx='26' cy='16' r='3' fill='%23e0894c'/%3E%3C/svg%3E")
MODEL_VIEWER = '<script type="module" src="../../assets/vendor/model-viewer/model-viewer.min.js"></script>'

COMPARE_JS = """<script>
document.querySelectorAll('.compare input[type=range]').forEach(function (r) {
  var box = r.closest('.compare');
  function set() { box.style.setProperty('--pos', r.value + '%'); }
  r.addEventListener('input', set); set();
});
document.querySelectorAll('model-viewer').forEach(function (mv) {
  mv.addEventListener('load', function () { mv.classList.add('is-loaded'); });
  mv.addEventListener('error', function () { mv.classList.remove('is-loaded'); });
});
document.querySelectorAll('.mvtabs').forEach(function (tabs) {
  var mv = document.getElementById(tabs.dataset.for);
  tabs.querySelectorAll('button').forEach(function (b) {
    b.addEventListener('click', function () {
      if (b.getAttribute('aria-pressed') === 'true') return;
      tabs.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      mv.classList.remove('is-loaded');
      mv.setAttribute('src', b.dataset.src);
      mv.setAttribute('alt', b.textContent + ' · 3D 模型');
      var fallback = mv.parentElement.querySelector('.model-fallback');
      if (b.dataset.poster) {
        mv.setAttribute('poster', b.dataset.poster);
        fallback.src = b.dataset.poster;
        fallback.alt = b.textContent + ' · 静态预览';
      }
      var cap = document.getElementById(tabs.dataset.for + '-cap');
      if (cap) cap.innerHTML = b.dataset.cap + '（可拖动旋转、滚轮缩放）';
    });
  });
});
</script>"""

CAMERA_LOCK_JS = """<script>
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('model-viewer[data-lock-camera]').forEach(function (mv) {
    function apply() {
      var orbit = mv.getAttribute('camera-orbit');
      if (orbit) mv.cameraOrbit = orbit;
      var target = mv.getAttribute('camera-target');
      if (target) mv.cameraTarget = target;
    }
    mv.addEventListener('load', apply);
    if (mv.loaded) apply();
  });
});
</script>"""


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    def link(match):
        target = html.unescape(match[2])
        if "\\" in target or any(ord(c) < 32 or ord(c) == 127 for c in target):
            return match[0]
        try:
            parts = urlsplit(target)
        except ValueError:
            return match[0]
        remote = parts.scheme in ("http", "https") and bool(parts.netloc) and parts.username is None
        relative = (not parts.scheme and not parts.netloc and not target.startswith("/")
                    and ":" not in target.split("/", 1)[0]
                    and parts.path.endswith((".html", ".json")))
        if not (remote or relative):
            return match[0]
        return '<a href="%s">%s</a>' % (html.escape(target, quote=True), match[1])
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|[^)\s]+\.(?:html|json)[^)\s]*)\)", link, s)
    return s


def paras(items):
    out = []
    for p in items or []:
        if isinstance(p, list):
            out.append("<ul>" + "".join("<li>%s</li>" % inline(x) for x in p) + "</ul>")
        else:
            out.append("<p>%s</p>" % inline(p))
    return "\n".join(out)


def chip(text, tone=None, cls=None):
    c = ["chip"]
    if tone in TONES:
        c.append(tone)
    if cls:
        c.append(cls)
    return '<span class="%s">%s</span>' % (" ".join(c), html.escape(text))


def figure(f):
    src = html.escape(f["src"])
    alt = html.escape(f.get("alt", f.get("caption", "")))
    cap = f.get("caption")
    img = '<img src="%s" alt="%s" loading="lazy">' % (src, alt)
    if f.get("zoomable", True):
        img = '<a href="%s" title="打开原图">%s</a>' % (src, img)
    return ('<figure><div class="frame">%s</div>%s</figure>'
            % (img, "<figcaption>%s</figcaption>" % inline(cap) if cap else ""))


def compare(c, uid):
    return ('<figure><div class="compare" style="--pos:50%%">'
            '<img src="%s" alt="%s">'
            '<div class="after"><img src="%s" alt="%s"></div>'
            '<div class="bar"></div><span class="tag l">%s</span><span class="tag r">%s</span>'
            '<input type="range" min="0" max="100" value="50" aria-label="拖动对比" id="%s"></div>'
            '<figcaption>%s</figcaption></figure>'
            % (html.escape(c["before"]), html.escape(c.get("before_label", "改前")),
               html.escape(c["after"]), html.escape(c.get("after_label", "改后")),
               html.escape(c.get("before_label", "改前")), html.escape(c.get("after_label", "改后")),
               uid, inline(c.get("caption", "左右拖动对比。"))))


def model(m, uid):
    first = m["models"][0]
    tabs = ""
    if len(m["models"]) > 1:
        bs = []
        for i, x in enumerate(m["models"]):
            bs.append('<button type="button" aria-pressed="%s" data-src="%s" data-poster="%s" data-cap="%s">%s</button>'
                      % ("true" if i == 0 else "false", html.escape(x["src"]), html.escape(x.get("poster", "")),
                         html.escape(inline(x.get("caption", ""))), html.escape(x["label"])))
        tabs = '<div class="mvtabs" data-for="%s">%s</div>' % (uid, "".join(bs))
    attrs = ""
    for key, attr in (("orbit", "camera-orbit"), ("target", "camera-target"),
                      ("fov", "field-of-view"), ("min_orbit", "min-camera-orbit")):
        if m.get(key):
            attrs += ' %s="%s"' % (attr, html.escape(m[key]))
    if m.get("lock_camera"):
        attrs += ' data-lock-camera="1"'
    return ('<figure>%s<div class="model-frame"><model-viewer id="%s" class="mv" src="%s" poster="%s" camera-controls touch-action="pan-y" '
            'shadow-intensity="0.6" exposure="1.05" environment-image="neutral" interaction-prompt="none" '
            'alt="%s"%s></model-viewer><img class="model-fallback" src="%s" alt="%s" loading="lazy"></div>'
            '<figcaption id="%s-cap">%s</figcaption><p class="model-help">3D 加载前显示静态图。拖动旋转，双指或滚轮缩放。</p></figure>'
            % (tabs, uid, html.escape(first["src"]), html.escape(first.get("poster", "")),
               html.escape(m.get("alt", "3D 模型")), attrs,
               html.escape(first.get("poster", "")), html.escape(first.get("label", "3D 模型") + " · 静态预览"),
               uid, inline(first.get("caption", "") + "（可拖动旋转、滚轮缩放）")))


def checks_table(rows):
    body = []
    for r in rows:
        st = r.get("status", "pass" if r.get("ok") else "fail")
        tone = {"pass": "good", "fail": "bad", "miss": "warn", "fixed": "info"}.get(st, None)
        label = r.get("status_label") or {"pass": "通过", "fail": "不过", "miss": "漏判", "fixed": "已修"}.get(st, st)
        body.append('<tr><td class="id">%s</td><td>%s</td><td class="st">%s</td><td>%s</td></tr>'
                    % (html.escape(r.get("id", "")), inline(r.get("what", "")), chip(label, tone),
                       inline(r.get("note", ""))))
    return ('<div class="tablebox"><table><thead><tr><th>检查</th><th>查什么</th><th>结果</th><th>说明</th></tr>'
            '</thead><tbody>%s</tbody></table></div>' % "".join(body))


def page(title, body, desc, depth, extra_head=""):
    pre = "../" * depth
    return """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<link rel="icon" href="%s">
%s
<link rel="stylesheet" href="%sassets/site.css">
%s
</head>
<body>
%s
</body>
</html>
""" % (html.escape(title), html.escape(desc), ICON, FONTS, pre, extra_head, body)


def load():
    cases = []
    for p in sorted(DATA.glob("*.json")):
        if p.name.startswith("_"):
            continue
        c = json.loads(p.read_text(encoding="utf-8"))
        c.setdefault("order", 999)
        cases.append(c)
    gi = {g[0]: i for i, g in enumerate(GROUPS)}
    ti = {t[0]: i for i, t in enumerate(TIERS)}
    for c in cases:
        if c.get("tier") not in ti:
            raise ValueError("%s 缺少合法的 tier 字段（hard/mid/easy/待定/非题目）" % c["id"])
    cases.sort(key=lambda c: (ti[c["tier"]], gi.get(c["group"], 99), c["order"], c["id"]))
    return cases


def thumb(c):
    if (CASES / "img" / c["id"] / "thumb.jpg").exists():
        return "img/%s/thumb.jpg" % c["id"]
    t = c.get("thumb")
    if not t:
        for s in c.get("steps", []):
            for f in s.get("figures", []):
                t = f["src"]
                break
            if not t and s.get("compare"):
                t = s["compare"]["after"]
            if not t and s.get("model"):
                t = s["model"]["models"][0].get("poster")
            if t:
                break
    return t


# ---- 评分（11-30）：必过和品味两部分并排，同一个 0 到 100 的尺度。数字全部来自脚本取的 scoring 字段
def fnum(x, nd=1):
    if x is None:
        return "—"
    t = ("%." + str(nd) + "f") % x
    return t.rstrip("0").rstrip(".") if "." in t else t


def headline_run(c):
    runs = (c.get("scoring") or {}).get("runs") or []
    for r in runs:
        if r.get("headline"):
            return r
    return runs[0] if runs else None


def score_badge(r):
    if not r:
        return ""
    ok = r["critical"]["all_passed"]
    crit = "必过 %s %d/%d" % ("✓" if ok else "✗", r["critical"]["passed"], r["critical"]["total"])
    tst = ("品味 %s/20" % fnum(r["taste"]["points"])) if r.get("taste") else "品味 —"
    return '<span class="sbadge %s" title="开发期试探，单次；必过没全过时品味照常计算">%s · %s</span>' % ("ok" if ok else "no", crit, tst)


def meter(pct, kind):
    return '<div class="meter %s" role="img" aria-label="%s 分（满分 100）"><i style="width:%s%%"></i></div>' % (kind, fnum(pct), fnum(max(0, min(100, pct or 0)), 1))


def stat(k, v, sub=""):
    return '<div class="st"><span class="k">%s</span><span class="v">%s</span>%s</div>' % (k, v, ('<span class="sub">%s</span>' % sub) if sub else "")


def score_run(r, open_=True):
    cr, ts = r["critical"], r.get("taste")
    ok = cr["all_passed"]
    marker = '<span class="allpass %s">%s</span>' % ("ok" if ok else "no", "必过全过" if ok else "必过没全过")
    stats = [stat("必过分", fnum(cr["score"]), "%d/%d 项通过" % (cr["passed"], cr["total"])),
             stat("品味分", fnum(ts["score"]) if ts else "—", ("%s/20" % fnum(ts["points"])) if ts else "旧判分器没有"),
             stat("合计（参考）", fnum(r.get("total")), "两者平均，只作参考" if r.get("total") is not None else "缺一项，不算"),
             '<div class="st mark">%s</div>' % marker]
    fails = [i for i in cr["items"] if i["status"] != "pass"]
    okn = [i for i in cr["items"] if i["status"] == "pass"]
    cl = "".join('<li><div class="it"><span class="cd">%s</span><b>%s</b><span class="chip %s">%s</span></div><p>%s</p></li>'
                 % (html.escape(i["code"]), html.escape(i["name"]), "bad" if i["status"] == "fail" else "warn",
                    "没过" if i["status"] == "fail" else "没有运行", inline(i.get("why", ""))) for i in fails)
    cpane = ('<div class="pane"><h4>必过 <span>%d/%d</span></h4>%s%s%s</div>'
             % (cr["passed"], cr["total"], meter(cr["score"], "crit"),
                ('<ul class="why">%s</ul>' % cl) if fails else '<p class="muted">每一项都通过了。</p>',
                ('<details class="okl"><summary>通过的 %d 项</summary><p>%s</p></details>' % (len(okn), "、".join(html.escape(i["name"]) for i in okn))) if okn else ""))
    if ts:
        lose = [i for i in ts["items"] if i["credit"] < 1 or i["status"] == "not_run"]
        full = [i for i in ts["items"] if i not in lose]
        def got(i):  # 11-30 主会话：系数 < 1 但两位小数会显示成满分（如 0.9994 → "1/1"）时多给一位
            p, m = fnum(i["points"], 2), fnum(i["points_max"], 2)
            return ("%.3f" % i["points"]) if (i["credit"] < 1 and p == m) else p
        tl = "".join('<li><div class="it"><span class="cd">%s</span><b>%s</b><span class="chip %s">拿 %s/%s 分</span></div><p>%s</p></li>'
                     % (html.escape(i["code"]), html.escape(i["name"]), "warn" if i["credit"] > 0 else "bad", got(i), fnum(i["points_max"], 2), inline(i.get("why", "")))
                     for i in lose)
        tpane = ('<div class="pane"><h4>品味 <span>%s/20</span></h4>%s%s%s</div>'
                 % (fnum(ts["points"]), meter(ts["score"], "taste"),
                    ('<ul class="why">%s</ul>' % tl) if lose else '<p class="muted">每一项都拿满。</p>',
                    ('<details class="okl"><summary>拿满的 %d 项</summary><p>%s</p></details>' % (len(full), "、".join(html.escape(i["name"]) for i in full))) if full else ""))
    else:
        tpane = '<div class="pane"><h4>品味 <span>—</span></h4><p class="muted">%s。</p></div>' % html.escape(r.get("taste_note") or "没有品味分")
    og = r.get("original") or {}
    det = ["判分器版本：%s" % html.escape(str(r.get("grader") or "未记录"))]
    if og.get("score") is not None:
        det.append("原计分（必过全过得 80 底，另加品味 20 分；有一项必过没过记 0）：%s" % fnum(og["score"], 2))
    elif og.get("rule") is None:
        det.append("原计分：旧判分器只给通过/不通过，没有分数")
    det.append("出处：%s" % html.escape(r["source"]))
    meta = " · ".join(x for x in [r["model"], r["harness"], r["date"], r.get("task")] if x)
    return ('<div class="srun"><div class="srun-h"><b>%s</b><span class="muted">%s</span></div><div class="sstats">%s</div>'
            '<div class="spanes">%s%s</div><details class="sdet"><summary>详情：原计分和出处</summary><p>%s</p></details></div>'
            % (html.escape(r["label"]), html.escape(meta), "".join(stats), cpane, tpane, "<br>".join(det)))


def scoring_section(c):
    runs = (c.get("scoring") or {}).get("runs") or []
    if not runs:
        return ""
    body = "".join(score_run(r) for r in runs)
    return ('<section class="scoring"><h2><span class="no">评分</span>必过和品味分开看</h2>'
            '<p class="muted">两部分用同一个 0 到 100 的尺度。必过分 = 必过项通过数 ÷ 总数；品味分 = 各品味项（权重 × 得分系数）之和 ÷ 权重之和，括号里是原来 20 分制的写法；'
            '合计（参考）是两者的平均，只作参考，必过没全过时不清零。通过只认必过全过。必过没过的交付，品味照常计算、照常列出。数字都由脚本从判分输出里取出。开发期试探，单次，不是排行。</p>%s</section>' % body)


def index_summary(cases):
    rows, agg = [], []
    for c in cases:
        for r in (c.get("scoring") or {}).get("runs") or []:
            ok = r["critical"]["all_passed"]
            ts = r.get("taste")
            rows.append('<tr><td><a href="%s.html">%s</a></td><td>%s</td><td>%s</td><td>%d/%d</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                        % (c["id"], html.escape(c["short"]), html.escape(r["label"]), chip("全过" if ok else "没全过", "good" if ok else "bad"),
                           r["critical"]["passed"], r["critical"]["total"], fnum(r["critical"]["score"]),
                           ("%s（%s/20）" % (fnum(ts["score"]), fnum(ts["points"]))) if ts else "—", fnum(r.get("total"))))
            if ts:
                agg.append((ok, ts["score"], ts["points"]))
    if not rows:
        return ""
    n = len(agg)
    k = sum(1 for a in agg if a[0])
    mean = lambda xs: (sum(xs) / len(xs)) if xs else None
    allt = [a[1] for a in agg]
    pt = [a[1] for a in agg if a[0]]
    ap = [a[2] for a in agg]
    pp = [a[2] for a in agg if a[0]]
    stats = "".join([stat("通过率（必过全过）", "%d/%d" % (k, n), fnum(100.0 * k / n) + "%" if n else ""),
                     stat("所有交付的平均品味", fnum(mean(allt)), "%s/20" % fnum(mean(ap))),
                     stat("通过交付的平均品味", fnum(mean(pt)), ("%s/20" % fnum(mean(pp))) if pp else "没有通过的交付")])
    return ('<section class="cgroup"><h2>评分汇总<span class="no">%d 次试做</span></h2>'
            '<p>下面三个口径只统计有品味分的新判分器试做（%d 次，含同一题的不同模型、不同轮次，判分器版本不完全相同）；A 批旧判分器的试做没有品味分，只列在表里。开发期试探、单次，不是排行。</p>'
            '<div class="sstats">%s</div>'
            '<div class="tablebox"><table class="stbl"><thead><tr><th>案例</th><th>试做</th><th>必过全过</th><th>必过</th><th>必过分</th><th>品味分</th><th>合计（参考）</th></tr></thead><tbody>%s</tbody></table></div></section>'
            % (len(rows), n, stats, "".join(rows)))


def build_case(c, prev, nxt):
    uid = 0
    tags = [chip("档位：" + c["tier"], TIER_TONE.get(c["tier"]))]
    tags += [chip(d, cls="dom") for d in c.get("domain", [])]
    if c.get("level"):
        tags.append(chip(c["level"]))
    for v in c.get("verdict", []):
        tags.append(chip(v["label"], v.get("tone")))
    gname = dict((g[0], g[1]) for g in GROUPS).get(c["group"], "")
    head = """<header class="top">
  <div class="crumb"><a href="../../">QLYYLQ</a><span>/</span><a href="../">omnifex</a><span>/</span><a href="./">案例</a><span>/</span><span>%s</span></div>
  <div class="eyebrow">%s · %s</div>
  <h1>%s</h1>
  <div class="chips">%s</div>
  %s
  <div class="text" style="display:grid;gap:10px">%s</div>
</header>""" % (html.escape(c["id"]), html.escape(gname), html.escape(c["project"]), inline(c["title"]),
                "".join(tags),
                ('<p class="tiernote">档位依据：%s</p>' % inline(c["tier_note"])) if c.get("tier_note") else "",
                paras(c.get("summary", [])))

    parts = [head]
    if c.get("numbers"):
        parts.append('<div class="figures">%s</div>' % "".join(
            '<div><span class="v">%s%s</span><span class="k">%s</span></div>' % (
            inline(n["v"]), ("<small>/%s</small>" % inline(n["of"])) if n.get("of") else "", inline(n["k"]))
            for n in c["numbers"]))
    parts.append(scoring_section(c)) if c.get("scoring") else None
    t = c.get("task")
    if t:
        rows = []
        for k, v in t.get("rows", []):
            val = paras(v) if isinstance(v, list) else inline(v)
            rows.append('<div class="k">%s</div><div>%s</div>' % (html.escape(k), val))
        parts.append('<section><h2><span class="no">题</span>%s</h2>%s<div class="ticket">%s</div></section>'
                     % (html.escape(t.get("heading", "题目")), paras(t.get("intro", [])), "".join(rows)))
    steps = []
    for i, s in enumerate(c.get("steps", []), 1):
        inner = ['<div class="label">%s</div><h3>%s</h3>' % (html.escape(s.get("label", "")), inline(s["title"]))]
        if s.get("text"):
            inner.append('<div class="text">%s</div>' % paras(s["text"]))
        if s.get("compare"):
            uid += 1
            inner.append(compare(s["compare"], "cmp%d" % uid))
        figs = s.get("figures", [])
        if figs:
            if s.get("figrow") and len(figs) > 1:
                inner.append('<div class="figrow">%s</div>' % "".join(figure(f) for f in figs))
            else:
                inner.extend(figure(f) for f in figs)
        if s.get("model"):
            uid += 1
            inner.append(model(s["model"], "mv%d" % uid))
        if s.get("checks"):
            inner.append(checks_table(s["checks"]))
        if s.get("after_text"):
            inner.append('<div class="text">%s</div>' % paras(s["after_text"]))
        steps.append('<li class="step"><div class="num">%02d</div><div class="main">%s</div></li>' % (i, "".join(inner)))
    if steps:
        parts.append('<section><h2><span class="no">过程</span>一步一步</h2><ol class="steps">%s</ol></section>'
                     % "".join(steps))
    if c.get("lesson"):
        parts.append('<div class="lesson"><div class="eyebrow">看点</div>%s</div>' % paras(c["lesson"]))
    if c.get("sources"):
        items = []
        for s in c["sources"]:
            if s.startswith("http"):
                items.append('<span><a href="%s">%s</a></span>' % (html.escape(s), html.escape(s)))
            else:
                items.append("<span>%s</span>" % html.escape(s))
        parts.append('<section><h3>出处</h3><div class="srcs">%s</div><p class="muted" style="font-size:.84rem">'
                     'C/ 指 Omnifex 工程里的 data/answer_mining_20261107/construct/；其余 data/ 路径相对项目根目录，'
                     '为本地证据索引。原生文件渲染与按证据绘制的示意图在各图注中区分。</p></section>' % "".join(items))
    pg = []
    pg.append('<a href="%s.html"><span class="eyebrow">上一个</span><span>%s</span></a>'
              % (prev["id"], html.escape(prev["short"])) if prev else "<span></span>")
    pg.append('<a href="%s.html"><span class="eyebrow">下一个</span><span>%s</span></a>'
              % (nxt["id"], html.escape(nxt["short"])) if nxt else "<span></span>")
    parts.append('<nav class="pager">%s</nav>' % "".join(pg))
    parts.append('<footer class="site"><a href="./">全部案例</a><a href="../">Omnifex</a><a href="../../">QLYYLQ</a></footer>')
    has_model = any(s.get("model") for s in c.get("steps", []))
    has_lock = any((s.get("model") or {}).get("lock_camera") for s in c.get("steps", []))
    scripts = COMPARE_JS + (("\n" + CAMERA_LOCK_JS) if has_lock else "")
    body = '<div class="wrap">%s</div>\n%s' % ("\n".join(parts), scripts)
    return page("%s · %s" % (c["short"], c["project"]), body, c.get("description", c["short"]), 2,
                MODEL_VIEWER if has_model else "")


def build_index(cases):
    parts = ["""<header class="top">
  <div class="crumb"><a href="../../">QLYYLQ</a><span>/</span><a href="../">omnifex</a><span>/</span><span>案例</span></div>
  <div class="eyebrow">Omnifex · 试做和题源案例</div>
  <h1>Omnifex 案例</h1>
  <p class="lead">基准仿照 SWE-bench：从开源硬件仓库的真实修订里取“改前状态 + 需求 + 上游答案”，让 agent 在原生 KiCad / CAD 文件上完成需求，再用自动检查判分。试做案例按实际顺序展开题目、模型提交、自动检查和复核；新题源案例说明版本变化与待验证的条件。配图包含原生文件渲染和按证据绘制的示意图。</p>
</header>"""]
    by = {}
    for c in cases:
        by.setdefault(c["tier"], []).append(c)
    for gid, gname, gdesc in TIERS:
        cs = by.get(gid, [])
        if not cs:
            continue
        cards = []
        for c in cs:
            t = thumb(c)
            tag = '<span class="pic-tag">示意图</span>' if c.get("thumb_kind") == "chart" else ""
            pic = ('<div class="pic"><img src="%s" alt="" loading="lazy">%s</div>' % (html.escape(t), tag)) if t else \
                '<div class="pic none">文字案例</div>'
            vs = "".join(chip(v["label"], v.get("tone")) for v in c.get("verdict", [])[:2])
            doms = "".join(chip(d, cls="dom") for d in c.get("domain", []))
            cards.append('<a class="card" href="%s.html">%s<div class="body"><span class="id">%s</span>'
                         '<span class="ttl">%s</span><span class="proj">%s</span><div class="chips">%s%s</div>%s</div></a>'
                         % (c["id"], pic, html.escape(c["id"]), html.escape(c["short"]), html.escape(c["project"]),
                            doms, vs, score_badge(headline_run(c))))
        grid = '<div class="cards">%s</div>' % "".join(cards)
        if gid in FOLDED_TIERS:
            # qly 11-29：待定案例默认折叠，首页先看 hard、mid、easy
            grid = '<details class="fold"><summary>展开 %d 个待定案例</summary>%s</details>' % (len(cs), grid)
        parts.append('<section class="cgroup"><h2>%s<span class="no">%d 例</span></h2><p>%s</p>%s</section>'
                     % (html.escape(gname), len(cs), html.escape(gdesc), grid))
    parts.append(index_summary(cases))
    parts.append('<footer class="site"><a href="../">Omnifex</a><a href="../progress.html">进展页</a><a href="../../">QLYYLQ</a></footer>')
    body = '<div class="wrap">%s</div>' % "\n".join(parts)
    return page("Omnifex 案例", body, "Omnifex 基准试做和题源案例，带原生文件渲染图。", 2)


def main():
    cases = load()
    for i, c in enumerate(cases):
        prev = cases[i - 1] if i > 0 else None
        nxt = cases[i + 1] if i + 1 < len(cases) else None
        (CASES / ("%s.html" % c["id"])).write_text(build_case(c, prev, nxt), encoding="utf-8")
    (CASES / "index.html").write_text(build_index(cases), encoding="utf-8")
    project_index = ROOT / "omnifex" / "index.html"
    project_text = project_index.read_text(encoding="utf-8")
    project_text, count = re.subn(
        r'data-case-count="\d+">\d+ 个案例',
        'data-case-count="%d">%d 个案例' % (len(cases), len(cases)), project_text,
    )
    if count != 1:
        raise ValueError("项目页应有且只有一个 data-case-count 案例计数")
    project_index.write_text(project_text, encoding="utf-8")
    print("built %d cases" % len(cases))


if __name__ == "__main__":
    main()
