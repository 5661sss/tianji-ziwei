#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""天纪口径流年紫微盘（4×4 方盘）：本命星曜 + 大限/流年/小限/流月叠宫 + 流年四化 + 流曜。

用法：
  python ziwei_liunian_html.py --solar 2002-01-21 --shichen 亥 --sex 男 --year 2027 \
      --place "海南儋州/琼海" --out 流年盘.html
"""
import argparse
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ziwei_pan as zp
import ziwei_html as zh

ZHI = list("子丑寅卯辰巳午未申酉戌亥")

LU_CUN = {"甲": "寅", "乙": "卯", "丙": "巳", "丁": "午", "戊": "巳",
          "己": "午", "庚": "申", "辛": "酉", "壬": "亥", "癸": "子"}
KUI_YUE = {"甲": ("丑", "未"), "乙": ("子", "申"), "丙": ("亥", "酉"),
           "丁": ("亥", "酉"), "戊": ("丑", "未"), "己": ("子", "申"),
           "庚": ("丑", "未"), "辛": ("午", "寅"), "壬": ("卯", "巳"),
           "癸": ("卯", "巳")}
MA_GROUP = {"寅午戌": "申", "申子辰": "寅", "巳酉丑": "亥", "亥卯未": "巳"}
LUAN = {"子": "卯", "丑": "寅", "寅": "丑", "卯": "子", "辰": "亥", "巳": "戌",
        "午": "酉", "未": "申", "申": "未", "酉": "午", "戌": "巳", "亥": "辰"}

EXTRA_CSS = r"""
/* ---------- 流年盘附加 ---------- */
.p.ln-ming{box-shadow:inset 0 0 0 2px #2a608f;}
.badge.ln{color:#2a608f;border-color:#2a608f;background:rgba(42,96,143,.06);}
.badge.dxl{color:#63417f;border-color:#63417f;background:rgba(99,65,127,.06);}
.badge.xxl{color:#37693f;border-color:#37693f;background:rgba(55,105,63,.06);}
.si.ln,.si.dx{font-size:10px;padding:0 2px;letter-spacing:0;}
.si.ln.lu{color:#1f5130;background:#dcefe0;}
.si.ln.quan{color:#51306b;background:#e8ddf0;}
.si.ln.ke{color:#1f4f79;background:#dbe9f5;}
.si.ln.ji{color:#fff;background:#b23a2e;}
.si.dx{border:1px dashed currentColor;background:transparent !important;}
.si.dx.lu{color:#37693f;}
.si.dx.quan{color:#63417f;}
.si.dx.ke{color:#2a608f;}
.si.dx.ji{color:#9e2318;}
.liuyao{margin-top:2px;display:flex;flex-wrap:wrap;gap:1px 3px;}
.ly{font-size:9.5px;line-height:1.35;padding:0 3px;border-radius:2px;white-space:nowrap;
    background:rgba(55,105,63,.09);color:#2f5e38;border:1px solid rgba(55,105,63,.25);}
.ly.sha{background:rgba(158,35,24,.08);color:#9e2318;border-color:rgba(158,35,24,.3);}
.ly.tai{background:rgba(168,128,31,.12);color:#8a6426;border-color:rgba(168,128,31,.35);}
.layers{margin-top:2px;display:flex;flex-direction:column;gap:0;font-size:10px;line-height:1.5;color:var(--ink-2);}
.layers .l b{font-weight:600;letter-spacing:.04em;}
.layers .l.dx b{color:#63417f;}
.layers .l.ln b{color:#2a608f;}
.layers .l.xx b{color:#37693f;}
.layers .l.ly b{color:#8a6426;}
.ln-table td:first-child{font-weight:600;white-space:nowrap;}
.ln-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-top:12px;}
.ln-card{background:var(--paper-2);border:1px solid var(--line);border-left:4px solid var(--red-2);
         border-radius:4px;padding:10px 12px;font-size:13px;line-height:1.75;}
.ln-card b{display:block;font-size:12px;letter-spacing:.12em;color:var(--ink-3);margin-bottom:3px;}
.legend{font-size:12px;color:var(--ink-3);line-height:1.9;margin:10px 0 4px;}
.legend .si{font-size:10px;}
@media (max-width:880px){
  .layers{font-size:9.5px;}
  .ly{font-size:9px;}
}
@media (max-width:560px){
  .si.ln,.si.dx{font-size:8px;padding:0 1px;}
  .ly{font-size:8px;padding:0 2px;line-height:1.3;}
  .layers{font-size:8px;line-height:1.4;gap:0;}
  .ln-card{font-size:12px;padding:8px 10px;}
  .legend{font-size:11px;line-height:1.8;}
}
.ly-bar{margin:8px 0 4px;background:var(--paper-2);border:1px solid var(--line);border-radius:4px;padding:8px 10px;}
.ly-bar-head{font-size:11px;color:var(--ink-3);letter-spacing:.06em;margin-bottom:6px;display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;}
.ly-bar-head span{color:var(--red);font-weight:600;letter-spacing:0;}
.ly-btns{display:flex;flex-wrap:wrap;gap:4px;}
.ly-btn{font:inherit;font-size:11px;padding:2px 7px;border:1px solid var(--line);background:var(--paper);border-radius:3px;color:var(--ink-2);cursor:pointer;line-height:1.5;white-space:nowrap;}
.ly-btn.active{background:var(--red);color:#fff;border-color:var(--red);}
.layers .l b{margin-right:2px;}
@media (max-width:560px){
  .ly-bar{padding:6px 8px;margin:6px 0 2px;}
  .ly-btn{font-size:10px;padding:2px 5px;}
  .ly-bar-head{font-size:10px;}
}
@media print{
  body{-webkit-print-color-adjust:exact;print-color-adjust:exact;}
}
"""


def esc(s):
    return zh.esc(s)


def star_mut_map(stars_tuple):
    """四化 tuple -> {星: 禄/权/科/忌}"""
    return {star: key for key, star in zip(("禄", "权", "科", "忌"), stars_tuple)}


GAN = list("甲乙丙丁戊己庚辛壬癸")
_MONTH_START = {"甲": 2, "己": 2, "乙": 4, "庚": 4, "丙": 6, "辛": 6,
                "丁": 8, "壬": 8, "戊": 0, "癸": 0}


def month_gz(year_gan, m):
    """五虎遁：正月天干 + 寅月顺推。"""
    return GAN[(_MONTH_START[year_gan] + m - 1) % 10] + ZHI[(2 + m - 1) % 12]


def find_zhi_of_star(r, star):
    out = []
    for p in r["palaces"]:
        if any(s[0] == star for s in p["stars"]):
            out.append(p["zhi"])
    return out


def render_stars(stars, major_names, ln_mut, dx_mut):
    if not stars:
        return '<span class="st tiny">（空宫）</span>'
    out = []
    ordered = ([s for s in stars if s[0] in major_names]
               + [s for s in stars if s[0] not in major_names])
    for name, b, m in ordered:
        is_major = name in major_names
        cls = zh._star_cls(name, is_major)
        h = '<span class="%s">%s' % (cls, esc(name))
        if b:
            h += '<sup class="miao">%s</sup>' % esc(b)
        if m:
            h += '<span class="si %s">%s</span>' % (zh.MUTAGEN_CLS.get(m, "ke"), esc(m))
        if name in ln_mut:
            k = ln_mut[name]
            h += '<span class="si ln %s">流%s</span>' % (zh.MUTAGEN_CLS.get(k, "ke"), k)
        if name in dx_mut:
            k = dx_mut[name]
            h += '<span class="si dx %s">限%s</span>' % (zh.MUTAGEN_CLS.get(k, "ke"), k)
        h += "</span>"
        out.append(h)
    return "".join(out)


def doujun(flow_zhi, lunar_month, hour_zhi):
    """流年太岁宫起正月，逆至生月；又从生月起子，顺数至生时。"""
    p1 = zp.shift(flow_zhi, -(lunar_month - 1))
    return zp.shift(p1, ZHI.index(hour_zhi))


def build_html(r, target_year, month=1):
    info = r["info"]
    meta = r["meta"]
    month = max(1, min(12, int(month)))
    flow_gz = r["current_gz"]
    flow_gan, flow_zhi = flow_gz[0], flow_gz[1]
    dx_zhi = r["cur_daxian"]["zhi"]
    xx_zhi = r["cur_xiaoxian"]["zhi"]
    dx_gan = next((p["gan"] for p in r["palaces"] if p["zhi"] == dx_zhi), "")

    # 流月斗君 + 十二流月数据
    dj = doujun(flow_zhi, info["lunar"][1], info["hour_zhi"])
    ly_all = []
    for m in range(1, 13):
        z = zp.shift(dj, m - 1)
        nm = zp.palace_names_by_branch(z)
        ly_all.append({
            "m": m,
            "label": zh.format_lunar_month(m) + "月",
            "gz": month_gz(flow_gan, m),
            "zhi": z,
            "benming": zp.palace_label(next(p["name"] for p in r["palaces"] if p["zhi"] == z)),
            "map": {k: zp.palace_label(v) for k, v in nm.items()},
        })
    sel = ly_all[month - 1]
    ly_zhi = sel["zhi"]
    ly_names = zp.palace_names_by_branch(ly_zhi)

    ln_names = zp.palace_names_by_branch(flow_zhi)
    dx_names = zp.palace_names_by_branch(dx_zhi)
    xx_names = zp.palace_names_by_branch(xx_zhi)

    ln_tuple = zp.MUTAGEN[flow_gan]
    dx_tuple = zp.MUTAGEN[dx_gan] if dx_gan else ("", "", "", "")
    ln_mut = star_mut_map(ln_tuple)
    dx_mut = star_mut_map(dx_tuple)

    # 流曜
    lu_zhi = LU_CUN[flow_gan]
    yang_zhi = zp.shift(lu_zhi, 1)
    tuo_zhi = zp.shift(lu_zhi, -1)
    kui_zhi, yue_zhi2 = KUI_YUE[flow_gan]
    ma_zhi = None
    for grp, mz in MA_GROUP.items():
        if flow_zhi in grp:
            ma_zhi = mz
            break
    luan_zhi = LUAN[flow_zhi]
    xi_zhi = zp.shift(luan_zhi, 6)
    suipo_zhi = zp.shift(flow_zhi, 6)

    liao = {z: [] for z in ZHI}
    def add(z, label, cls=""):
        if z:
            liao[z].append((label, cls))
    add(lu_zhi, "流禄")
    add(yang_zhi, "流羊", "sha")
    add(tuo_zhi, "流陀", "sha")
    add(kui_zhi, "流魁")
    add(yue_zhi2, "流钺")
    add(ma_zhi, "流马")
    add(luan_zhi, "流鸾")
    add(xi_zhi, "流喜")
    add(flow_zhi, "太岁", "tai")
    add(suipo_zhi, "岁破", "sha")

    # 大限岁数表
    dx_rows = r["yun"]["daxian"]
    dx_of_zhi = {row["zhi"]: row["range"] for row in dx_rows}
    cur_dx_zhi = r["cur_daxian"]["zhi"] if r.get("cur_daxian") else None
    mode_label = zp.daxian_mode_label(r)

    # 星曜所在宫（流年/大限四化落宫）
    def where_of(star):
        zs = find_zhi_of_star(r, star)
        return "、".join(zs) if zs else "—"

    A = []
    A.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">')
    A.append('<meta name="viewport" content="width=device-width, initial-scale=1.0">')
    A.append('<title>%d %s 流年紫微盘 · %s</title>' % (target_year, flow_gz, esc(mode_label)))
    A.append('<style>%s\n%s</style></head><body><div class="wrap">' % (zh.CSS, EXTRA_CSS))

    # header
    A.append('<header><h1>%d %s · 流年紫微盘</h1>' % (target_year, flow_gz))
    A.append('<div class="sub">虚岁 %d · 流年命宫 %s · 大限 %d–%d %s · 小限 %s</div>' % (
        r["age"], flow_zhi,
        r["cur_daxian"]["range"][0], r["cur_daxian"]["range"][1],
        dx_zhi, xx_zhi))
    A.append('<div class="seal">%s · 流月%s</div></header>' % (esc(mode_label), esc(sel["label"])))

    # meta
    A.append('<div class="meta">')
    meta_items = [
        ("流年", "%d 年 %s（虚岁 %d）" % (target_year, flow_gz, r["age"])),
        ("流年命宫", "%s（本命%s）" % (flow_zhi, zp.palace_label(r["palaces"][[p["zhi"] for p in r["palaces"]].index(flow_zhi)]["name"]))),
        ("大限", "%d–%d 岁 行 %s（%s）" % (r["cur_daxian"]["range"][0], r["cur_daxian"]["range"][1], dx_zhi, zp.palace_label(r["cur_daxian"]["palace"]))),
        ("小限", "%d 岁 行 %s（%s）" % (r["age"], xx_zhi, zp.palace_label(r["cur_xiaoxian"]["palace"]))),
        ("斗君 / 流月", "斗君 %s · %s %s（%s）" % (dj, sel["label"], sel["gz"], ly_zhi)),
        ("本命", "%s年 %s时 %s命" % (info["year_gan"] + info["year_zhi"], info["hour_zhi"], r["sex"])),
        ("生年四化", "%s禄·%s权·%s科·%s忌" % meta["mutagen"]),
        ("流年四化", "%s禄·%s权·%s科·%s忌" % ln_tuple),
    ]
    for k, v in meta_items:
        A.append('<div><span>%s</span><b>%s</b></div>' % (esc(k), esc(v)))
    A.append('</div>')

    A.append('<div class="sec-title">流年十二宫 · %d %s（虚岁 %d）</div>' % (target_year, flow_gz, r["age"]))
    A.append('<div class="chart">')

    for p in r["palaces"]:
        zhi = p["zhi"]
        if zhi not in zh.ZHI_GRID:
            continue
        row, col = zh.ZHI_GRID[zhi]
        is_ming = zhi == info["ming_zhi"]
        is_shen = zhi == info["shen_zhi"]
        cls = "p"
        if zhi == flow_zhi:
            cls += " ln-ming"
        A.append('<div class="%s" style="grid-area:%d/%d/%d/%d;">' % (cls, row, col, row + 1, col + 1))
        A.append('<div class="p-h">')
        nm = zp.palace_label(p["name"])
        A.append('<span class="p-name%s">%s</span>' % (" ming" if is_ming else "", esc(nm)))
        A.append('<span class="p-gan">%s%s</span>' % (esc(p["gan"]), esc(zhi)))
        A.append('</div>')
        A.append('<div class="stars">%s</div>' % render_stars(p["stars"], zp.MAJOR_STARS, ln_mut, dx_mut))
        if liao[zhi]:
            A.append('<div class="liuyao">%s</div>' % "".join(
                '<span class="ly %s">%s</span>' % (c, esc(t)) for t, c in liao[zhi]))
        A.append('<div class="layers">')
        A.append('<div class="l dx"><b>大限</b>%s</div>' % esc(zp.palace_label(dx_names[zhi])))
        A.append('<div class="l ln"><b>流年</b>%s</div>' % esc(zp.palace_label(ln_names[zhi])))
        A.append('<div class="l xx"><b>小限</b>%s</div>' % esc(zp.palace_label(xx_names[zhi])))
        A.append('<div class="l ly"><b>流月</b><span class="ly-val" data-zhi="%s">%s</span></div>' % (esc(zhi), esc(zp.palace_label(ly_names[zhi]))))
        A.append('</div>')
        foot = []
        if zhi in dx_of_zhi:
            lo, hi = dx_of_zhi[zhi]
            cur = " cur" if zhi == cur_dx_zhi else ""
            foot.append('<span class="p-dx%s">%d–%d</span>' % (cur, lo, hi))
        if is_ming or is_shen:
            mark = "命宫◆身宫" if (is_ming and is_shen) else ("命宫" if is_ming else "身宫")
            foot.append('<span class="badge">%s</span>' % mark)
        if zhi == flow_zhi:
            foot.append('<span class="badge ln">流年命</span>')
        if zhi == dx_zhi:
            foot.append('<span class="badge dxl">大限命</span>')
        if zhi == xx_zhi:
            foot.append('<span class="badge xxl">小限命</span>')
        A.append('<div class="p-foot">%s</div>' % "".join(foot))
        A.append('</div>')

    # 中宫
    A.append('<div class="center">')
    A.append('<h2>%d %s 流年盘</h2>' % (target_year, flow_gz))
    rows = [
        ("流年", "%d %s（虚岁 %d）" % (target_year, flow_gz, r["age"])),
        ("流年命宫", "%s（本命%s）" % (flow_zhi, zp.palace_label(next(p["name"] for p in r["palaces"] if p["zhi"] == flow_zhi)))),
        ("大限", "%d–%d %s（%s）" % (r["cur_daxian"]["range"][0], r["cur_daxian"]["range"][1], dx_zhi, zp.palace_label(r["cur_daxian"]["palace"]))),
        ("小限", "%d岁 %s（%s）" % (r["age"], xx_zhi, zp.palace_label(r["cur_xiaoxian"]["palace"]))),
        ("流月", "%s %s（斗君%s）" % (sel["label"], ly_zhi, dj)),
        ("流年四化", "%s禄·%s权·%s科·%s忌" % ln_tuple),
        ("大限四化", "%s禄·%s权·%s科·%s忌" % dx_tuple if dx_gan else "—"),
        ("生年四化", "%s禄·%s权·%s科·%s忌" % meta["mutagen"]),
        ("流禄/流羊", "%s / %s" % (lu_zhi, yang_zhi)),
        ("流陀/流马", "%s / %s" % (tuo_zhi, ma_zhi or "—")),
        ("流魁/流钺", "%s / %s" % (kui_zhi, yue_zhi2)),
        ("流鸾/流喜", "%s / %s" % (luan_zhi, xi_zhi)),
        ("太岁/岁破", "%s / %s" % (flow_zhi, suipo_zhi)),
    ]
    for k, v in rows:
        if k == "流月":
            A.append('<div class="row"><span>%s</span><span id="row-ly-val">%s</span></div>' % (esc(k), esc(v)))
        else:
            A.append('<div class="row"><span>%s</span><span>%s</span></div>' % (esc(k), esc(v)))
    A.append('</div></div>')  # .chart

    # 流月切换条（JS）
    A.append('<div class="ly-bar"><div class="ly-bar-head"><span style="color:var(--ink-3);font-weight:400;">流月切换（点击月份）</span>'
             '<span id="ly-cur">流月：%s %s · 流月命宫 %s（本命%s）</span></div><div class="ly-btns">' % (
                 esc(sel["label"]), esc(sel["gz"]), esc(sel["zhi"]), esc(sel["benming"])))
    for i, item in enumerate(ly_all):
        A.append('<button type="button" class="ly-btn%s" data-idx="%d">%s %s</button>' % (
            " active" if i == month - 1 else "", i, esc(item["label"]), esc(item["gz"])))
    A.append('</div></div>')
    ly_json = json.dumps([{"label": it["label"], "gz": it["gz"], "zhi": it["zhi"],
                           "benming": it["benming"], "map": it["map"]} for it in ly_all],
                         ensure_ascii=False)
    A.append('<script>(function(){var D=%s;function ap(i){var d=D[i];'
             'document.querySelectorAll(".ly-val").forEach(function(el){el.textContent=d.map[el.dataset.zhi]||"";});'
             'document.querySelectorAll(".ly-btn").forEach(function(b,j){b.classList.toggle("active",j===i);});'
             'var c=document.getElementById("ly-cur");if(c)c.textContent="流月："+d.label+" "+d.gz+" · 流月命宫 "+d.zhi+"（本命"+d.benming+"）";'
             'var r=document.getElementById("row-ly-val");if(r)r.textContent=d.label+" "+d.zhi+"（"+d.gz+"）";}'
             'document.querySelectorAll(".ly-btn").forEach(function(b){b.addEventListener("click",function(){ap(+b.dataset.idx);});});ap(%d);})();</script>'
             % (ly_json, month - 1))

    # 四化卡
    A.append('<div class="sec-title">流年四化 · 大限四化 · 生年四化</div>')
    A.append('<div class="ln-cards">')
    for title, tup in (("流年四化（%s干）" % flow_gan, ln_tuple), ("大限四化（%s%s限）" % (dx_gan, dx_zhi), dx_tuple), ("生年四化（%s干）" % info["year_gan"], meta["mutagen"])):
        lines = []
        for k, star in zip(("禄", "权", "科", "忌"), tup):
            zs = find_zhi_of_star(r, star)
            zname = []
            for z in zs:
                pp = next(p for p in r["palaces"] if p["zhi"] == z)
                zname.append("%s（%s·%s）" % (z, zp.palace_label(pp["name"]), ln_names[z] + "位"))
            lines.append("%s：%s" % (k, star + " → " + ("、".join(zname) if zname else "—")))
        A.append('<div class="ln-card"><b>%s</b>%s</div>' % (esc(title), "<br>".join(esc(x) for x in lines)))
    A.append('</div>')

    # 流曜表
    A.append('<div class="sec-title">流曜落宫（%d %s）</div>' % (target_year, flow_gz))
    A.append('<table class="ln-table"><tr><th>流曜</th><th>落支</th><th>本命宫</th><th>流年宫</th><th>大限宫</th></tr>')
    zhi2p = {p["zhi"]: p for p in r["palaces"]}
    for label, z in (("流禄", lu_zhi), ("流羊", yang_zhi), ("流陀", tuo_zhi),
                     ("流魁", kui_zhi), ("流钺", yue_zhi2), ("流马", ma_zhi),
                     ("流鸾", luan_zhi), ("流喜", xi_zhi),
                     ("太岁", flow_zhi), ("岁破", suipo_zhi)):
        if not z:
            continue
        A.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            esc(label), esc(z), esc(zp.palace_label(zhi2p[z]["name"])),
            esc(zp.palace_label(ln_names[z])), esc(zp.palace_label(dx_names[z]))))
    A.append('</table>')

    # 流年十二宫速查
    A.append('<div class="sec-title">流年十二宫速查（以流年命宫 %s 起）</div>' % flow_zhi)
    A.append('<table class="ln-table"><tr><th>流年宫</th><th>地支</th><th>本命宫</th><th>本宫星曜（节选）</th></tr>')
    order = ["命宫", "兄弟", "妻妾", "子女", "财帛", "疾厄", "迁移", "奴仆", "官禄", "田宅", "福德", "父母"]
    for i, nm in enumerate(order):
        z = zp.shift(flow_zhi, -i)
        pp = zhi2p[z]
        stars = [s[0] + (("·" + s[2]) if s[2] else "") + (("(" + s[1] + ")") if s[1] and s[0] in zp.MAJOR_STARS else "")
                 for s in pp["stars"] if s[0] in zp.MAJOR_STARS or s[2]]
        A.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            esc(nm), esc(z), esc(zp.palace_label(pp["name"])), esc("、".join(stars) or "空宫")))
    A.append('</table>')

    A.append('<div class="sec-title">%d 十二流月速查（斗君 %s，流月命宫自 %s 顺行）</div>' % (target_year, esc(dj), esc(dj)))
    A.append('<table class="ln-table"><tr><th>流月</th><th>月干支</th><th>流月命宫支</th><th>本命宫</th><th>流年宫</th></tr>')
    for item in ly_all:
        A.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            esc(item["label"]), esc(item["gz"]), esc(item["zhi"]),
            esc(item["benming"]), esc(zp.palace_label(ln_names[item["zhi"]]))))
    A.append('</table>')

    A.append('<div class="legend"><b>图例：</b>单字四化色块＝生年四化；<span class="si ln lu">流禄</span> 式＝流年四化；<span class="si dx lu">限禄</span> 式（虚线框）＝大限四化；蓝色实线框＝流年命宫；紫/绿角标＝大限/小限命宫。'
             ' 流年四化按%s干（%s禄、%s权、%s科、%s忌）；大限四化按大限宫干%s（%s禄、%s权、%s科、%s忌）。</div>'
             % (flow_gan, ln_tuple[0], ln_tuple[1], ln_tuple[2], ln_tuple[3], dx_gan, dx_tuple[0], dx_tuple[1], dx_tuple[2], dx_tuple[3]))
    A.append('<footer>“%d %s 流年盘” · %s · 生成脚本 ziwei_liunian_html.py</footer>' % (target_year, flow_gz, esc(mode_label)))
    A.append('</div></body></html>')
    return "\n".join(A)


def main():
    ap = argparse.ArgumentParser(description="天纪口径流年紫微盘 HTML（4×4 方盘）")
    ap.add_argument("--solar", required=True, help="阳历 YYYY-MM-DD")
    ap.add_argument("--shichen", choices=ZHI, help="时辰地支")
    ap.add_argument("--hour", help="HH:MM")
    ap.add_argument("--sex", required=True, choices=("男", "女"))
    ap.add_argument("--place", default="")
    ap.add_argument("--year", type=int, required=True, help="流年 公历年份")
    ap.add_argument("--month", type=int, choices=range(1, 13), default=1,
                    help="流月（农历月 1-12，默认正月）")
    ap.add_argument("--daxian", choices=zp.DAXIAN_CHOICES, default=zp.DAXIAN_DEFAULT,
                    help="大限起宫：tianji=天纪，自命宫本宫起（默认）；quanshu=旧起法对照；common=tianji 兼容别名")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    y, m, d = (int(x) for x in args.solar.split("-"))
    r = zp.build(datetime.date(y, m, d), shichen=args.shichen, hour=None if args.hour is None else int(args.hour.split(":")[0]),
                 minute=None if args.hour is None else int(args.hour.split(":")[1]),
                 sex=args.sex, place=args.place, daxian_convention=args.daxian, target_year=args.year)
    html = build_html(r, args.year, month=args.month)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("流年盘已生成：%s（%.1f KB）" % (os.path.abspath(args.out), len(html.encode("utf-8")) / 1024.0))


if __name__ == "__main__":
    main()
