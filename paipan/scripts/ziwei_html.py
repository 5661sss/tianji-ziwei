#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""天纪口径紫微斗数命盘 HTML 渲染（零第三方依赖，仅标准库）。

由 ziwei_pan.py 调用，把排盘结果渲染为一份自包含的单文件 HTML：
  - 4×4 十二宫盘（传统方位：巳午未申 / 辰··酉 / 卯··戌 / 寅丑子亥）
  - 基本信息、四化、大限、小限、童限、当前运限、历法提示

设计原则：
  1. 盘面数据全部由 ziwei_pan.py 算出，HTML 只是表现形式。
  2. 输出单文件、内嵌 CSS、无外部依赖，可直接打开或打印为 PDF。
  3. 纯盘面渲染：不接收、不生成任何解读文字或占位段落。
"""

# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------

# 传统命盘方位：地支在 4×4 网格中的位置（行, 列），1 起。
# 寅居左下，顺时针 寅→卯→…→丑
ZHI_GRID = {
    "巳": (1, 1), "午": (1, 2), "未": (1, 3), "申": (1, 4),
    "辰": (2, 1), "酉": (2, 4),
    "卯": (3, 1), "戌": (3, 4),
    "寅": (4, 1), "丑": (4, 2), "子": (4, 3), "亥": (4, 4),
}

MUTAGEN_CLS = {"禄": "lu", "权": "quan", "科": "ke", "忌": "ji"}
MUTAGEN_CN = {"禄": "化禄", "权": "化权", "科": "化科", "忌": "化忌"}

CSS = r"""
:root{
  --ink:#241f1a; --ink-2:#4e463c; --ink-3:#8a7f72; --ink-4:#a89e90;
  --paper:#f6f2e9; --paper-2:#fffdf8;
  --line:#d6cab3; --line-2:#e8dfcd;
  --red:#9e2318; --red-2:#c0523c;
  --gold:#a8801f; --gold-2:#d0ab52;
  --green:#37693f; --purple:#63417f; --blue:#2a608f; --gray:#9a9186;
  --shadow:0 1px 2px rgba(60,45,25,.05),0 10px 28px -14px rgba(60,45,25,.16);
}
*{box-sizing:border-box;}
html{-webkit-text-size-adjust:100%;}
body{
  margin:0; padding:34px 18px 68px;
  background:
    radial-gradient(circle at 12% 6%, #fffdf8 0%, transparent 45%),
    radial-gradient(circle at 88% 94%, #f1eadc 0%, transparent 50%),
    var(--paper);
  color:var(--ink);
  font-family:"Songti SC","STSong","Noto Serif CJK SC","Source Han Serif SC",Georgia,"Microsoft YaHei",serif;
  font-size:15px; line-height:1.85;
  -webkit-font-smoothing:antialiased; text-rendering:optimizeLegibility;
}
.wrap{max-width:1140px;margin:0 auto;}

/* ---------- 头部 ---------- */
header{text-align:center;padding-bottom:24px;border-bottom:2px double var(--line);margin-bottom:30px;}
h1{font-size:31px;letter-spacing:.3em;margin:0 0 7px;font-weight:600;text-indent:.3em;line-height:1.5;}
.sub{color:var(--ink-3);letter-spacing:.16em;font-size:13.5px;}
.seal{
  display:inline-block;margin-top:14px;padding:4px 14px;border:1px solid var(--red-2);
  color:var(--red);font-size:12.5px;letter-spacing:.2em;border-radius:2px;
  background:rgba(158,35,24,.04);
}

/* ---------- 基本信息 ---------- */
.meta{
  display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1px;
  background:var(--line-2);border:1px solid var(--line-2);margin-bottom:34px;
  border-radius:4px;overflow:hidden;
}
.meta div{background:var(--paper-2);padding:12px 16px;font-size:14px;}
.meta span{display:block;color:var(--ink-4);font-size:12px;letter-spacing:.12em;margin-bottom:3px;}
.meta b{font-weight:600;color:var(--ink);letter-spacing:.03em;}

/* ---------- 命盘 ---------- */
.sec-title{
  font-size:19px;letter-spacing:.18em;margin:38px 0 17px;padding-left:14px;
  border-left:3px solid var(--red-2);font-weight:600;line-height:1.5;
}
.sec-title:first-of-type{margin-top:8px;}
.chart{
  display:grid;grid-template-columns:repeat(4,1fr);
  grid-template-rows:repeat(4,minmax(174px,auto));gap:1px;
  background:var(--line);border:2px solid var(--ink);padding:1px;border-radius:2px;
  box-shadow:var(--shadow),inset 0 0 40px rgba(180,160,120,.06);
}
.p{
  background:var(--paper-2);padding:9px 10px 10px;display:flex;flex-direction:column;
  min-height:174px;overflow:hidden;
}
.p-h{
  display:flex;justify-content:space-between;align-items:baseline;gap:6px;
  border-bottom:1px dotted var(--line);padding-bottom:5px;margin-bottom:7px;
}
.p-name{font-size:15px;font-weight:600;letter-spacing:.1em;white-space:nowrap;}
.p-name.ming{color:var(--red);}
.p-gan{font-size:12px;color:var(--ink-4);letter-spacing:.08em;}
.stars{display:flex;flex-wrap:wrap;gap:3px 8px;align-content:flex-start;flex:1;}
.st{font-size:14.5px;letter-spacing:.03em;line-height:1.6;}
.st.major{font-weight:600;}
.st.minor{font-size:13px;color:var(--ink-2);}
.st.tiny{font-size:11.5px;color:var(--ink-4);}
.miao{font-size:10px;color:var(--gold);vertical-align:super;margin-left:1px;letter-spacing:0;}
.si{font-weight:700;font-size:11px;padding:0 3px;border-radius:2px;margin-left:2px;line-height:1.6;}
.si.lu{color:var(--green);background:rgba(55,105,63,.1);}
.si.quan{color:var(--purple);background:rgba(99,65,127,.1);}
.si.ke{color:var(--blue);background:rgba(42,96,143,.1);}
.si.ji{color:#fff;background:var(--red);}
.p-foot{
  display:flex;align-items:flex-end;justify-content:space-between;
  gap:6px;flex:none;margin-top:6px;min-height:17px;
}
.p-dx{
  font-size:10.5px;color:var(--ink-3);letter-spacing:.05em;white-space:nowrap;
  background:var(--paper);border:1px solid var(--line-2);border-radius:3px;
  padding:0 5px;line-height:15px;
}
.p-dx.cur{background:var(--red);color:#fff;border-color:var(--red);}
.badge{
  font-size:10.5px;letter-spacing:.08em;white-space:nowrap;color:var(--red);
  border:1px solid var(--red-2);border-radius:3px;padding:0 5px;line-height:15px;
  background:rgba(158,35,24,.05);
}
.center{
  grid-column:2 / 4;grid-row:2 / 4;
  background:linear-gradient(158deg,#fffdf8 0%,#f3ecdd 100%);
  border:1px solid var(--line);padding:18px 20px;
  display:flex;flex-direction:column;justify-content:center;gap:4px;position:relative;
}
.center::before{
  content:"";position:absolute;top:7px;right:7px;bottom:7px;left:7px;
  border:1px solid var(--line-2);border-radius:2px;pointer-events:none;
}
.center h2{
  margin:0 0 9px;font-size:16.5px;letter-spacing:.3em;text-align:center;
  font-weight:600;text-indent:.3em;
}
.center .row{
  display:flex;justify-content:space-between;font-size:13.5px;
  border-bottom:1px dotted var(--line-2);padding:5px 2px;
}
.center .row:last-child{border-bottom:0;}
.center .row span:first-child{color:var(--ink-4);letter-spacing:.08em;}
.center .row span:last-child{font-weight:600;letter-spacing:.04em;}
.center .row.cur span:last-child{color:var(--red);}

/* ---------- 四化条 ---------- */
.sihua{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-top:18px;}
.sh{
  border:1px solid var(--line-2);border-left:3px solid var(--line);border-radius:3px;
  padding:10px 14px;background:var(--paper-2);
}
.sh b{display:block;font-size:12px;letter-spacing:.16em;margin-bottom:3px;}
.sh.lu{border-left-color:var(--green);}   .sh.lu b{color:var(--green);}
.sh.quan{border-left-color:var(--purple);}.sh.quan b{color:var(--purple);}
.sh.ke{border-left-color:var(--blue);}    .sh.ke b{color:var(--blue);}
.sh.ji{border-left-color:var(--red);}     .sh.ji b{color:var(--red);}
.sh p{margin:0;font-size:13.5px;color:var(--ink-2);}
.legend{
  font-size:12px;color:var(--ink-3);line-height:1.9;margin:12px 0 4px;
  padding:8px 12px;border:1px dashed var(--line);border-radius:3px;
  background:rgba(255,253,248,.55);
}
.legend b{color:var(--ink-2);}
.lg{font-weight:700;font-size:10.5px;padding:0 3px;border-radius:2px;margin:0 1px;line-height:1.6;}
.lg.lu{color:var(--green);background:rgba(55,105,63,.1);}
.lg.quan{color:var(--purple);background:rgba(99,65,127,.1);}
.lg.ke{color:var(--blue);background:rgba(42,96,143,.1);}
.lg.ji{color:#fff;background:var(--red);}

/* ---------- 卡片 ---------- */
.card{
  background:var(--paper-2);border:1px solid var(--line-2);border-radius:4px;
  padding:20px 24px;margin-bottom:16px;box-shadow:0 1px 2px rgba(60,45,25,.035);
}
.card h3{
  font-size:15.5px;margin:0 0 11px;letter-spacing:.1em;font-weight:600;
  display:flex;align-items:baseline;gap:9px;line-height:1.6;
}
.card h3 .n{
  font-size:11.5px;color:#fff;background:var(--ink-2);border-radius:2px;
  padding:1px 8px;letter-spacing:.08em;font-weight:400;flex:none;
}
.card p{margin:0 0 10px;}
.card p:last-child{margin-bottom:0;}
.card ul,.card ol{margin:8px 0 10px;padding-left:22px;}
.card li{margin-bottom:5px;}
/* ---------- 表格 ---------- */
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:12px 0;}
th,td{border:1px solid var(--line-2);padding:8px 12px;text-align:left;vertical-align:top;line-height:1.72;}
th{background:rgba(168,128,31,.08);font-weight:600;letter-spacing:.08em;font-size:12.5px;color:var(--ink-2);}
tr:nth-child(even) td{background:rgba(214,202,179,.1);}
td.dx-cur{background:rgba(158,35,24,.07) !important;font-weight:600;color:var(--red);}
td.g{color:var(--green);} td.r{color:var(--red);}

.warn{color:var(--red-2);font-size:13.5px;}
footer{
  margin-top:38px;padding-top:18px;border-top:1px solid var(--line);
  font-size:12.5px;color:var(--ink-4);text-align:center;line-height:2.05;
}

/* ---------- 窄屏 ---------- */
@media (max-width:880px){
  body{padding:18px 8px 44px;font-size:14px;}
  h1{font-size:22px;letter-spacing:.2em;text-indent:.2em;}
  .meta{grid-template-columns:repeat(auto-fit,minmax(140px,1fr));margin-bottom:22px;}
  .chart{grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:repeat(4,auto);}
  .p{padding:6px 6px 7px;min-height:120px;}
  .p-name{font-size:13px;}
  .p-gan{font-size:11px;}
  .st{font-size:12.5px;}
  .st.minor{font-size:11.5px;}
  .st.tiny{font-size:10px;}
  .center{padding:12px 14px;}
  .center h2{font-size:14px;margin-bottom:5px;}
  .center .row{font-size:12px;padding:3px 2px;}
  .card{padding:14px 15px;}
  .sec-title{font-size:17px;margin:26px 0 12px;}
}
@media (max-width:560px){
  body{padding:0 0 30px;}
  .wrap{padding:0 8px;}
  header,.meta{display:none;}
  .meta + .sec-title{display:none;}
  .chart{grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:repeat(4,minmax(21vh,auto));gap:1px;padding:0;border-left:0;border-right:0;border-top:1px solid var(--ink);border-bottom:1px solid var(--ink);border-radius:0;margin:0 -8px;box-shadow:none;}
  .p{padding:4px 4px 5px;min-height:0;}
  .p-h{gap:2px;padding-bottom:2px;margin-bottom:3px;}
  .p-name{font-size:12.5px;letter-spacing:0;}
  .p-gan{font-size:10px;letter-spacing:0;}
  .stars{gap:1px 3px;}
  .st{font-size:12px;line-height:1.4;letter-spacing:0;}
  .st.minor{font-size:11px;}
  .st.tiny{font-size:9.5px;}
  .miao{font-size:7px;}
  .si{font-size:8.5px;padding:0 1px;margin-left:1px;line-height:1.25;}
  .p-foot{gap:2px;margin-top:2px;min-height:0;flex-wrap:wrap;align-items:center;}
  .p-dx,.badge{font-size:8.5px;padding:0 3px;line-height:12px;letter-spacing:0;}
  .center{padding:4px 6px;gap:0;justify-content:center;}
  .center::before{display:none;}
  .center h2{font-size:12px;letter-spacing:.22em;text-indent:.22em;margin:0 0 2px;}
  .center .row{font-size:9.5px;padding:0;line-height:1.5;}
  .sec-title{font-size:15px;margin:20px 0 10px;}
  .card{padding:12px 12px;}
  .sihua{grid-template-columns:1fr;}
  table{font-size:11px;}
  th,td{padding:4px 4px;}
}

/* ---------- 打印 / 导出 PDF ---------- */
@media print{
  @page{margin:14mm 12mm;}
  body{background:#fff !important;padding:0;font-size:10.5pt;line-height:1.7;color:#000;
    -webkit-print-color-adjust:exact;print-color-adjust:exact;}
  .wrap{max-width:none;}
  header{padding-bottom:12px;margin-bottom:16px;}
  h1{font-size:21pt;}
  .meta{margin-bottom:16px;}
  .chart{box-shadow:none;border:1.5px solid #000;gap:.5px;padding:.5px;background:#000;}
  .p{min-height:auto;background:#fff;}
  .center{background:#fff;} .center::before{display:none;}
  .card,.sh{box-shadow:none;border-color:#b9b1a4;}
  .card,.sh,tr,li{break-inside:avoid;page-break-inside:avoid;}
  .sec-title{break-after:avoid;page-break-after:avoid;}
  .card{padding:12px 14px;margin-bottom:10px;}
  footer{margin-top:16px;}
}
"""


# ---------------------------------------------------------------------------
# 工具
# ---------------------------------------------------------------------------

def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _star_cls(name, major):
    if major:
        return "st major"
    if name in _LUCKY_OR_SHA:
        return "st minor"
    return "st tiny"


# 辅佐煞化诸星（用于分档渲染）
_LUCKY_OR_SHA = {
    "左辅", "右弼", "文昌", "文曲", "天魁", "天钺", "禄存", "天马",
    "擎羊", "陀罗", "火星", "铃星", "地空", "地劫",
    "天刑", "天姚", "红鸾", "天喜", "三台", "八座", "恩光", "天贵",
    "台辅", "凤阁", "龙池", "天虚", "天哭", "天福", "天官", "天厨",
    "咸池", "寡宿", "孤辰", "蜚廉", "破碎", "华盖", "天伤", "天使",
    "截空", "旬空", "天贵", "天才", "天寿", "封诰", "天巫", "阴煞",
    "解神", "天月", "大耗", "小耗", "官符", "贯索", "丧门", "白虎",
    "吊客", "病符", "岁建", "晦气", "飞廉",
}


def _render_stars(stars, major_names):
    """星曜渲染。stars 为 [(name, brightness, mutagen), ...]"""
    if not stars:
        return '<span class="st tiny">（空宫）</span>'
    out = []
    # 主星优先，其余按原序
    ordered = ([s for s in stars if s[0] in major_names]
               + [s for s in stars if s[0] not in major_names])
    for name, b, m in ordered:
        is_major = name in major_names
        cls = _star_cls(name, is_major)
        html = '<span class="%s">%s' % (cls, esc(name))
        if b:
            html += '<sup class="miao">%s</sup>' % esc(b)
        if m:
            html += '<span class="si %s">%s</span>' % (
                MUTAGEN_CLS.get(m, "ke"), esc(m))
        html += "</span>"
        out.append(html)
    return "".join(out)


# ---------------------------------------------------------------------------
# 主渲染
# ---------------------------------------------------------------------------

def render_html(r, gen_note=None):
    """把 build() 的结果渲染为完整 HTML 字符串（纯盘面）。"""
    from ziwei_pan import (JU_NAME, MAJOR_STARS, SOUL_STAR, BODY_STAR,
                           nayin_of, palace_label, format_lunar,
                           XIAOXIAN_START, daxian_mode_label)

    info, meta = r["info"], r["meta"]
    ly, lm, ld, leap = info["lunar"]
    si = info.get("solar_input", info["solar_date"])

    title = "紫微斗数命盘 · %s年%s月%s · %s时 · %s命" % (
        info["year_gan"] + info["year_zhi"], format_lunar_month(lm),
        format_lunar_num(ld), info["hour_zhi"], r["sex"])

    H = []
    A = H.append
    A('<!DOCTYPE html>')
    A('<html lang="zh-CN">')
    A('<head>')
    A('<meta charset="UTF-8">')
    A('<meta name="viewport" content="width=device-width, initial-scale=1.0">')
    A("<title>%s</title>" % esc(title))
    A("<style>%s</style>" % CSS.strip())
    A("</head>")
    A("<body><div class=\"wrap\">")

    # ---------- 头部 ----------
    A("<header>")
    A("<h1>紫微斗数命盘</h1>")
    clock = ("%02d:%02d（%s时）" % (info["hour"], info["minute"], info["hour_zhi"])
             if info["clock_known"] else "%s时（时刻未知）" % info["hour_zhi"])
    A('<div class="sub">%s年%s月%s · %s · %s</div>' % (
        info["year_gan"] + info["year_zhi"],
        format_lunar_month(lm), format_lunar_num(ld), clock, esc(r["sex"]) + "命"))
    A('<div class="seal">%s · %s · 命主%s</div>' % (
        esc(JU_NAME[meta["ju"]]),
        "%s%s命" % (meta["ming_gan"], info["ming_zhi"]),
        esc(SOUL_STAR[info["ming_zhi"]])))
    A("</header>")

    # ---------- 基本信息 ----------
    A('<div class="meta">')
    for label, val in (
        ("阳历", "%04d-%02d-%02d%s" % (si.year, si.month, si.day,
                                       "" if not info["clock_known"]
                                       else " %02d:%02d" % (info["hour"], info["minute"]))),
        ("农历", format_lunar(ly, lm, ld, leap)),
        ("时辰", info["hour_zhi"]),
        ("性别", r["sex"]),
        ("出生地", r.get("place") or "—"),
        ("生年干支", info["year_gan"] + info["year_zhi"]),
        ("命宫", meta["ming_gan"] + info["ming_zhi"]),
        ("身宫", info["shen_zhi"]),
        ("五行局", JU_NAME[meta["ju"]]),
        ("命主 / 身主", "%s / %s" % (SOUL_STAR[info["ming_zhi"]],
                                    BODY_STAR[info["year_zhi"]])),
        ("命宫纳音", "%s" % (nayin_of(meta["ming_gan"], info["ming_zhi"])[0])),
        ("运限年份", "%d 年（虚岁 %d）" % (r["current_year"], r["age"])),
    ):
        A("<div><span>%s</span><b>%s</b></div>" % (esc(label), esc(val)))
    A("</div>")

    # ---------- 命盘 ----------
    A('<div class="sec-title">十二宫盘</div>')
    A('<div class="chart">')

    # 大限岁数映射（地支 -> 岁数区间）
    dx_of_zhi = {}
    dx_rows = r["yun"]["daxian"]
    for row in dx_rows:
        dx_of_zhi[row["zhi"]] = row["range"]
    cur_dx_zhi = r["cur_daxian"]["zhi"] if r.get("cur_daxian") else None

    for p in r["palaces"]:
        zhi = p["zhi"]
        if zhi not in ZHI_GRID:
            continue
        row, col = ZHI_GRID[zhi]
        is_ming = zhi == info["ming_zhi"]
        is_shen = zhi == info["shen_zhi"]
        A('<div class="p" style="grid-area:%d/%d/%d/%d;">'
          % (row, col, row + 1, col + 1))
        A('<div class="p-h">')
        nm = palace_label(p["name"])
        A('<span class="p-name%s">%s</span>'
          % (" ming" if is_ming else "", esc(nm)))
        A('<span class="p-gan">%s%s</span>' % (esc(p["gan"]), esc(zhi)))
        A("</div>")
        A('<div class="stars">%s</div>' % _render_stars(p["stars"], MAJOR_STARS))
        # 底栏：大限岁数 + 角标
        foot = []
        if zhi in dx_of_zhi:
            lo, hi = dx_of_zhi[zhi]
            cur = " cur" if zhi == cur_dx_zhi else ""
            foot.append('<span class="p-dx%s">%d–%d</span>' % (cur, lo, hi))
        if is_ming or is_shen:
            mark = "命宫◆身宫" if (is_ming and is_shen) else ("命宫" if is_ming else "身宫")
            foot.append('<span class="badge">%s</span>' % mark)
        A('<div class="p-foot">%s</div>' % "".join(foot))
        A("</div>")

    # 中宫
    A('<div class="center">')
    A("<h2>紫微斗数</h2>")
    A('<div class="row"><span>阳历</span><span>%04d-%02d-%02d %s</span></div>'
      % (si.year, si.month, si.day, esc(clock)))
    A('<div class="row"><span>农历</span><span>%s</span></div>'
      % esc(format_lunar(ly, lm, ld, leap)))
    A('<div class="row"><span>生年</span><span>%s%s</span></div>'
      % (esc(info["year_gan"]), esc(info["year_zhi"])))
    A('<div class="row"><span>命宫</span><span>%s%s</span></div>'
      % (esc(meta["ming_gan"]), esc(info["ming_zhi"])))
    A('<div class="row"><span>身宫</span><span>%s</span></div>' % esc(info["shen_zhi"]))
    A('<div class="row"><span>五行局</span><span>%s</span></div>' % esc(JU_NAME[meta["ju"]]))
    A('<div class="row"><span>命主</span><span>%s</span></div>'
      % esc(SOUL_STAR[info["ming_zhi"]]))
    A('<div class="row"><span>身主</span><span>%s</span></div>'
      % esc(BODY_STAR[info["year_zhi"]]))
    A('<div class="row"><span>紫微</span><span>%s</span></div>' % esc(meta["ziwei_zhi"]))
    A('<div class="row"><span>天府</span><span>%s</span></div>' % esc(meta["tianfu_zhi"]))
    if r.get("current_gz"):
        A('<div class="row cur"><span>流年</span><span>%s（虚岁%d）</span></div>'
          % (esc(r["current_gz"]), r["age"]))
    _mut = meta["mutagen"]
    for _key, _star in zip(("禄", "权", "科", "忌"), _mut):
        _where = [palace_label(p["name"]) for p in r["palaces"]
                  if any(s[0] == _star for s in p["stars"])]
        A('<div class="row"><span>化%s</span><span>%s · %s</span></div>'
          % (_key, esc(_star), esc("、".join(_where) or "—")))
    A("</div>")
    A("</div>")     # .chart
    A('<div class="legend"><b>图例：</b>'
      '<span class="lg lu">禄</span> 化禄 · <span class="lg quan">权</span> 化权 · '
      '<span class="lg ke">科</span> 化科 · <span class="lg ji">忌</span> 化忌；'
      '星名粗体为主星，中号为辅佐煞星，小号为杂曜；主星名右上金色小字为庙旺；'
      '宫格底部红底岁数为当前大限，红框角标为命宫 / 身宫；'
      '表内红字行末尾标「← 当前」者为当前运限。本盘标生年四化，'
      '大限 / 流年四化与流曜见流年盘。</div>')

    # ---------- 四化 ----------
    lx, qx, kx, jx = meta["mutagen"]
    A('<div class="sec-title">四化（生年干 %s）</div>' % esc(info["year_gan"]))
    A('<div class="sihua">')
    for key, star in zip(("禄", "权", "科", "忌"), (lx, qx, kx, jx)):
        where = [palace_label(p["name"]) for p in r["palaces"]
                 if any(s[0] == star for s in p["stars"])]
        A('<div class="sh %s"><b>%s · %s</b><p>%s</p></div>'
          % (MUTAGEN_CLS[key], esc(MUTAGEN_CN[key]), esc(star),
             esc("、".join(where) or "不在盘上")))
    A("</div>")

    # ---------- 大限 ----------
    conv = daxian_mode_label(r)
    A('<div class="sec-title">大限 · %s</div>' % esc(conv))
    A("<table><tr><th>岁数</th><th>宫位</th><th>地支</th><th>宫干支</th></tr>")
    for row in dx_rows:
        lo, hi = row["range"]
        is_cur = (cur_dx_zhi == row["zhi"]
                  and r.get("cur_daxian")
                  and row["range"] == tuple(r["cur_daxian"]["range"]))
        tds = ["%d–%d%s" % (lo, hi, " ← 当前" if is_cur else ""),
               palace_label(row["palace"]), row["zhi"]]
        pobj = next((p for p in r["palaces"] if p["zhi"] == row["zhi"]), None)
        tds.append(pobj["gan"] + pobj["zhi"] if pobj else "—")
        A("<tr>%s</tr>" % "".join(
            '<td class="%s">%s</td>' % ("dx-cur" if is_cur else "", esc(t))
            for t in tds))
    A("</table>")

    # ---------- 小限 ----------
    A('<div class="sec-title">小限（不论阴阳，男顺女逆；生年支 %s 起 %s）</div>'
      % (esc(info["year_zhi"]), esc(XIAOXIAN_START[info["year_zhi"]])))
    A("<table><tr><th>地支</th><th>宫位</th><th>岁数</th></tr>")
    for row in r["yun"]["xiaoxian"]:
        is_cur = r["age"] in row["ages"]
        A("<tr>%s</tr>" % "".join(
            '<td class="%s">%s</td>' % ("dx-cur" if is_cur else "", esc(t))
            for t in (row["zhi"], palace_label(row["palace"]),
                      "、".join(str(a) for a in row["ages"])
                      + (" ← 当前" if is_cur else ""))))
    A("</table>")

    # ---------- 童限 ----------
    A('<div class="sec-title">童限（起大限前之过渡）</div>')
    A('<div class="card"><p>%s</p></div>'
      % "；".join("%d 岁 %s" % (t["age"], esc(t["palace"]))
                  for t in r["yun"]["tonglian"]))

    # ---------- 当前运限 ----------
    A('<div class="sec-title">当前运限</div>')
    A('<div class="card">')
    A("<p><b>%d 年（%s），虚岁 %d</b></p>"
      % (r["current_year"], esc(r["current_gz"]), r["age"]))
    if r.get("cur_daxian"):
        lo, hi = r["cur_daxian"]["range"]
        A("<p>大限：%d–%d 岁 行 <b>%s</b>（%s）</p>"
          % (lo, hi, esc(r["cur_daxian"]["zhi"]),
             esc(palace_label(r["cur_daxian"]["palace"]))))
    if r.get("cur_xiaoxian"):
        A("<p>小限：行 <b>%s</b>（%s）</p>"
          % (esc(r["cur_xiaoxian"]["zhi"]),
             esc(palace_label(r["cur_xiaoxian"]["palace"]))))
    A("</div>")

    # ---------- 警告 ----------
    if r.get("warnings"):
        A('<div class="sec-title">历法提示</div>')
        A('<div class="card">')
        seen = set()
        for w in r["warnings"]:
            if w in seen:
                continue
            seen.add(w)
            A('<p class="warn">· %s</p>' % esc(w))
        A("</div>")

    # ---------- 页脚 ----------
    A("<footer>")
    A("%s<br>" % esc(daxian_mode_label(r)))
    A("排盘由 <b>ziwei_pan.py</b> 计算，纯盘面数据，可复现<br>")
    if gen_note:
        A("%s<br>" % esc(gen_note))
    A("</footer>")

    A("</div></body></html>")
    return "\n".join(H)


_CN_NUM = "〇一二三四五六七八九十"


def format_lunar_month(n):
    """农历月的写法：正月 / 六月 / 十月 / 冬月 / 腊月。"""
    if n <= 0:
        return str(n)
    if n == 1:
        return "正"
    if n == 11:
        return "冬"
    if n == 12:
        return "腊"
    if n <= 10:
        return _CN_NUM[n]
    return str(n)


def format_lunar_num(n):
    """农历**日**的中文写法：初一 / 初十 / 十五 / 二十 / 廿一 / 三十。

    注意与月不同——日必须冠「初/廿/三」，如 1 日作「初一」而非「一」。
    若仅写作「一」，会与月份写法混淆（六月一日 → 「六月一」）。
    """
    if n <= 0:
        return str(n)
    if n <= 10:
        return "初" + (_CN_NUM[n] if n < 10 else "十")
    if n < 20:
        return "十" + _CN_NUM[n - 10]
    if n == 20:
        return "二十"
    if n < 30:
        return "廿" + _CN_NUM[n - 20]
    return "三十"
