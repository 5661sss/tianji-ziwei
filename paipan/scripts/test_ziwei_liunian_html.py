#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ziwei_liunian_html.py 渲染测试（纯盘面流年盘）。

fixture：1990-05-15 午时 阳男，默认天纪口径，目标流年 2072 壬辰（虚岁 83）。
该年流年干壬，所行大限为壬午限，故流年四化、大限四化均为：
天梁化禄、紫微化权、左辅化科、武曲化忌（左辅为宫格内的辅星，不能被漏标）。
运行：python test_ziwei_liunian_html.py
"""
import datetime as _dt
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ziwei_pan as zp  # noqa: E402
import ziwei_liunian_html as zl  # noqa: E402

FAILS = []
CHECKS = [0]


def check(label, got, want):
    CHECKS[0] += 1
    if got != want:
        FAILS.append("%s：期望 %r，实得 %r" % (label, want, got))


def ok(label, cond, detail=""):
    CHECKS[0] += 1
    if not cond:
        FAILS.append("%s%s" % (label, ("：" + detail) if detail else ""))


REN_TUP = ("天梁", "紫微", "左辅", "武曲")
FORBIDDEN = ["全" + "书", "判" + "读", "断" + "语", "解" + "读", "解" + "盘",
             "吉" + "凶", "建" + "议", "化" + "解", "主" + "贵", "主" + "富",
             "为" + "福", "南北斗" + "应期", "十二支" + "所忌", "纳音" + "忌宫",
             "解灾" + "检查", "借" + "对宫", "天府" + "化科", "--" + "interpret",
             "md_" + "to_html", "SLO" + "TS", "解" + "释性", "命" + "例"]


def ren_fixture(**over):
    kw = dict(birth_solar=_dt.date(1990, 5, 15), hour=12, minute=0, sex="男",
              target_year=2072)
    kw.update(over)
    return zp.build(**kw)


_R = ren_fixture()
_H = zl.build_html(_R, 2072, month=1)


def split_palaces(html):
    """返回 {area: (class, body)}；body 为该宫 div 开头到下一个宫 div 之前。"""
    ms = list(re.finditer(r'<div class="(p(?: ln-ming)?)" style="grid-area:([^;"]+);">', html))
    chart_end = html.index('<div class="center">', ms[-1].end())
    out = {}
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else chart_end
        out[m.group(2)] = (m.group(1), html[m.end():end])
    return out


class BalanceParser(HTMLParser):
    VOID = {"meta", "br", "hr", "img", "input", "link", "area", "base", "col", "embed", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.starts = []
        self.ends = []

    def handle_starttag(self, tag, attrs):
        self.starts.append(tag)
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.starts.append(tag)

    def handle_endtag(self, tag):
        self.ends.append(tag)
        if tag in self.VOID:
            return
        if not self.stack:
            self.errors.append("多余闭合 </%s>" % tag)
        elif self.stack[-1] != tag:
            self.errors.append("闭合错位：栈顶 <%s>，遇到 </%s>" % (self.stack[-1], tag))
        else:
            self.stack.pop()


def validate_html(label, html):
    p = BalanceParser()
    p.feed(html)
    p.close()
    check(label + " 解析错误", p.errors, [])
    check(label + " 未闭合标签", p.stack, [])
    for tag in ("div", "span", "table", "tr", "td", "th", "button", "b"):
        opened = html.count("<b>") if tag == "b" else html.count("<" + tag)
        check(label + " <%s>数量" % tag, opened, html.count("</" + tag + ">"))
    for tag in ("html", "head", "body", "style", "script", "title", "header", "footer"):
        check(label + " 含<%s>" % tag, ("<" + tag) in html and ("</" + tag + ">") in html, True)


def test_fixture_and_document():
    r = _R
    check("默认口径为天纪", r["daxian_convention"], "tianji")
    check("流年壬辰", r["current_gz"], "壬辰")
    check("虚岁", r["age"], 83)
    check("当前大限在午", (r["cur_daxian"]["zhi"], r["cur_daxian"]["palace"], r["cur_daxian"]["range"]),
          ("午", "疾厄", (75, 84)))
    check("大限宫干为壬", next(p["gan"] for p in r["palaces"] if p["zhi"] == "午"), "壬")
    check("当前小限在寅", (r["cur_xiaoxian"]["zhi"], r["cur_xiaoxian"]["palace"], 83 in r["cur_xiaoxian"]["ages"]),
          ("寅", "田宅", True))
    check("壬干天纪四化", zp.MUTAGEN["壬"], REN_TUP)
    html = _H
    ok("DOCTYPE 开头", html.startswith("<!DOCTYPE html>"))
    check("lang", '<html lang="zh-CN">' in html, True)
    check("charset", '<meta charset="UTF-8">' in html, True)
    check("viewport", 'name="viewport"' in html, True)
    check("标题", "<title>2072 壬辰 流年紫微盘 · 天纪排盘口径：大限自命宫本宫起顺行</title>" in html, True)
    check("页眉标题", "<h1>2072 壬辰 · 流年紫微盘</h1>" in html, True)
    check("页眉副题", '<div class="sub">虚岁 83 · 流年命宫 辰 · 大限 75–84 午 · 小限 寅</div>' in html, True)
    check("页眉印章", '<div class="seal">天纪排盘口径：大限自命宫本宫起顺行 · 流月正月</div>' in html, True)
    check("页脚", '<footer>“2072 壬辰 流年盘” · 天纪排盘口径：大限自命宫本宫起顺行 · 生成脚本 ziwei_liunian_html.py</footer>' in html, True)
    for banned in FORBIDDEN:
        ok("不含禁词 %s" % banned, banned not in html)
    validate_html("月1", html)


def test_meta_and_sections():
    html = _H
    meta = [
        ("流年", "2072 年 壬辰（虚岁 83）"),
        ("流年命宫", "辰（本命奴仆宫）"),
        ("大限", "75–84 岁 行 午（疾厄宫）"),
        ("小限", "83 岁 行 寅（田宅宫）"),
        ("斗君 / 流月", "斗君 未 · 正月 壬寅（未）"),
        ("本命", "庚午年 午时 男命"),
        ("生年四化", "太阳禄·武曲权·太阴科·天同忌"),
        ("流年四化", "天梁禄·紫微权·左辅科·武曲忌"),
    ]
    for k, v in meta:
        check("元信息 %s" % k, '<div><span>%s</span><b>%s</b></div>' % (k, v) in html, True)
    titles = [
        "流年十二宫 · 2072 壬辰（虚岁 83）",
        "流年四化 · 大限四化 · 生年四化",
        "流曜落宫（2072 壬辰）",
        "流年十二宫速查（以流年命宫 辰 起）",
        "2072 十二流月速查（斗君 未，流月命宫自 未 顺行）",
    ]
    for t in titles:
        check("章节 %s" % t, '<div class="sec-title">%s</div>' % t in html, True)
    check("有流月切换条", '<div class="ly-bar">' in html and "流月切换（点击月份）" in html, True)


def test_grid_and_layers():
    r = _R
    html = _H
    cells = split_palaces(html)
    check("宫格数为12", len(cells), 12)
    expected_areas = {"%d/%d/%d/%d" % (row, col, row + 1, col + 1)
                      for row, col in
                      [ (1, 1), (1, 2), (1, 3), (1, 4),
                        (2, 1), (2, 4), (3, 1), (3, 4),
                        (4, 1), (4, 2), (4, 3), (4, 4) ]}
    check("宫格坐标集合", set(cells), expected_areas)
    dx_names = zp.palace_names_by_branch(r["cur_daxian"]["zhi"])
    ln_names = zp.palace_names_by_branch(r["current_gz"][1])
    xx_names = zp.palace_names_by_branch(r["cur_xiaoxian"]["zhi"])
    dj = zl.doujun(r["current_gz"][1], r["info"]["lunar"][1], r["info"]["hour_zhi"])
    check("斗君为未", dj, "未")
    ly_names = zp.palace_names_by_branch(dj)  # 默认正月：流月命宫即斗君
    for p in r["palaces"]:
        zhi = p["zhi"]
        row, col = zl.zh.ZHI_GRID[zhi]
        area = "%d/%d/%d/%d" % (row, col, row + 1, col + 1)
        cls, body = cells[area]
        check("%s宫类名" % zhi, cls, "p ln-ming" if zhi == "辰" else "p")
        ok("%s宫名" % zhi, '<span class="p-name%s">%s</span>' % (" ming" if zhi == "亥" else "", zp.palace_label(p["name"])) in body)
        ok("%s宫干支" % zhi, '<span class="p-gan">%s%s</span>' % (p["gan"], zhi) in body)
        ok("%s宫大限层" % zhi, '<div class="l dx"><b>大限</b>%s</div>' % zp.palace_label(dx_names[zhi]) in body)
        ok("%s宫流年层" % zhi, '<div class="l ln"><b>流年</b>%s</div>' % zp.palace_label(ln_names[zhi]) in body)
        ok("%s宫小限层" % zhi, '<div class="l xx"><b>小限</b>%s</div>' % zp.palace_label(xx_names[zhi]) in body)
        ok("%s宫流月层初始" % zhi, '<div class="l ly"><b>流月</b><span class="ly-val" data-zhi="%s">%s</span></div>'
           % (zhi, zp.palace_label(ly_names[zhi])) in body)
    check("流年命宫蓝框唯一", html.count('class="p ln-ming"'), 1)
    check("流年命标签唯一", html.count('<span class="badge ln">流年命</span>'), 1)
    check("大限命标签唯一", html.count('<span class="badge dxl">大限命</span>'), 1)
    check("小限命标签唯一", html.count('<span class="badge xxl">小限命</span>'), 1)
    ok("辰宫（2/1）为流年命宫", '<span class="badge ln">流年命</span>' in cells["2/1/3/2"][1])
    check("辰宫不带大限/小限命角标", "badge dxl" in cells["2/1/3/2"][1] or "badge xxl" in cells["2/1/3/2"][1], False)
    ok("午宫（1/2）为大限命", '<span class="badge dxl">大限命</span>' in cells["1/2/2/3"][1])
    ok("寅宫（4/1）为小限命", '<span class="badge xxl">小限命</span>' in cells["4/1/5/2"][1])
    ok("午宫大限岁数高亮", '<span class="p-dx cur">75–84</span>' in cells["1/2/2/3"][1])
    check("当前大限角标唯一", html.count('<span class="p-dx cur">'), 1)
    check("阳男为命宫身宫同宫（亥）", '<span class="badge">命宫◆身宫</span>' in cells["4/4/5/5"][1], True)


def test_four_hua_left_fu():
    html = _H
    cells = split_palaces(html)
    wei = cells["1/3/2/4"][1]
    hai = cells["4/4/5/5"][1]
    xu = cells["3/4/4/5"][1]
    wu = cells["1/2/2/3"][1]
    si = cells["1/1/2/2"][1]
    # 左辅为未宫辅星：流年化科与限化科必须都在同一个辅星 span 内
    ok("左辅带流科", '<span class="st minor">左辅<span class="si ln ke">流科</span>' in wei)
    ok("左辅带限科", '左辅<span class="si ln ke">流科</span><span class="si dx ke">限科</span></span>' in wei)
    ok("左辅不带生年科（庚年左辅不化）", '<span class="st minor">左辅<span class="si ke">科</span>' not in wei)
    # 天梁：壬干化禄（流年 + 大限），1990 庚年生年不带化
    ok("天梁流禄", '<span class="st major">天梁<sup class="miao">落陷</sup><span class="si ln lu">流禄</span>' in hai)
    ok("天梁限禄", '天梁<sup class="miao">落陷</sup><span class="si ln lu">流禄</span><span class="si dx lu">限禄</span></span>' in hai)
    # 紫微：壬干化权（流年 + 大限）
    ok("紫微流权", '<span class="st major">紫微<sup class="miao">得地</sup><span class="si ln quan">流权</span>' in xu)
    ok("紫微限权", '紫微<sup class="miao">得地</sup><span class="si ln quan">流权</span><span class="si dx quan">限权</span></span>' in xu)
    # 武曲：庚年生年化权 + 壬干流忌/限忌，三层叠加
    ok("武曲生年权", '<span class="st major">武曲<sup class="miao">旺</sup><span class="si quan">权</span>' in wu)
    ok("武曲流忌限忌", '武曲<sup class="miao">旺</sup><span class="si quan">权</span><span class="si ln ji">流忌</span><span class="si dx ji">限忌</span></span>' in wu)
    # 天府在午宫为庙旺，绝不能被当成壬干化科而挂 mark
    ok("天府旁无四化标记", '<span class="st major">天府<sup class="miao">旺</sup></span>' in wu)
    ok("天府旁无流科/限科", re.search(r'天府(?:<sup[^>]*>[^<]*</sup>)?<span class="si ', wu) is None)
    # 庚年生年四化仍正确
    ok("太阳生年禄", '<span class="st major">太阳<sup class="miao">得地</sup><span class="si lu">禄</span></span>' in wei)
    ok("太阴生年科", '<span class="st major">太阴<sup class="miao">不得地</sup><span class="si ke">科</span></span>' in wei)
    ok("天同生年忌", '<span class="st major">天同<sup class="miao">庙</sup><span class="si ji">忌</span></span>' in si)
    # 宫格星曜区域（图例之前）的四化标记总数与分色：生年 4 + 流年 4 + 大限 4
    legend_at = html.index('<div class="legend">')
    grid_part = html[:legend_at]
    check("星曜区四化标记总数", grid_part.count('<span class="si '), 12)
    for cls in ("lu", "quan", "ke", "ji"):
        check("生年%s标记唯一" % cls, grid_part.count('<span class="si %s">' % cls), 1)
        check("流年%s标记唯一" % cls, grid_part.count('<span class="si ln %s">' % cls), 1)
        check("大限%s标记唯一" % cls, grid_part.count('<span class="si dx %s">' % cls), 1)
    check("整页无旧天府科", "天府" + "化科" in html, False)


def test_four_hua_cards_and_legend():
    html = _H
    flow_card = ('<div class="ln-card"><b>流年四化（壬干）</b>'
                 '禄：天梁 → 亥（命宫·疾厄位）<br>权：紫微 → 戌（兄弟宫·迁移位）'
                 '<br>科：左辅 → 未（财帛宫·田宅位）<br>忌：武曲 → 午（疾厄宫·福德位）</div>')
    dx_card = flow_card.replace("流年四化（壬干）", "大限四化（壬午限）")
    natal_card = ('<div class="ln-card"><b>生年四化（庚干）</b>'
                  '禄：太阳 → 未（财帛宫·田宅位）<br>权：武曲 → 午（疾厄宫·福德位）'
                  '<br>科：太阴 → 未（财帛宫·田宅位）<br>忌：天同 → 巳（迁移宫·父母位）</div>')
    ok("流年四化卡逐星核对", flow_card in html)
    ok("大限四化卡逐星核对", dx_card in html)
    ok("生年四化卡逐星核对", natal_card in html)
    check("流科左辅在两张壬干卡出现", html.count("科：左辅 → 未（财帛宫·田宅位）"), 2)
    check("卡片无天府科", "科：天府" in html or "科：天" + "府" in html, False)
    for line in ("流年四化按壬干（天梁禄、紫微权、左辅科、武曲忌）",
                 "大限四化按大限宫干壬（天梁禄、紫微权、左辅科、武曲忌）"):
        ok("图例四化行 %s" % line, line in html)
    for leg in ('<span class="si ln lu">流禄</span>', '<span class="si dx lu">限禄</span>'):
        ok("图例示例 %s" % leg, leg in html)
    ok("图例有生年/流年/大限三色说明", "单字四化色块＝生年四化" in html and "式＝流年四化" in html and "虚线框）＝大限四化" in html)
    ok("图例有流年命宫蓝框说明", "蓝色实线框＝流年命宫" in html)
    ok("图例有大限/小限命宫角标", "紫/绿角标＝大限/小限命宫" in html)


def test_center_and_flow_stars():
    html = _H
    cells = split_palaces(html)
    center_start = html.index('<div class="center">')
    center = html[center_start:html.index('<div class="ly-bar">')]
    rows = [
        ("流年", "2072 壬辰（虚岁 83）"),
        ("流年命宫", "辰（本命奴仆宫）"),
        ("大限", "75–84 午（疾厄宫）"),
        ("小限", "83岁 寅（田宅宫）"),
        ("流年四化", "天梁禄·紫微权·左辅科·武曲忌"),
        ("大限四化", "天梁禄·紫微权·左辅科·武曲忌"),
        ("生年四化", "太阳禄·武曲权·太阴科·天同忌"),
        ("流禄/流羊", "亥 / 子"),
        ("流陀/流马", "戌 / 寅"),
        ("流魁/流钺", "卯 / 巳"),
        ("流鸾/流喜", "亥 / 巳"),
        ("太岁/岁破", "辰 / 戌"),
    ]
    for k, v in rows:
        check("中宫行 %s" % k, '<div class="row"><span>%s</span><span>%s</span></div>' % (k, v) in center, True)
    ok("中宫流月行", '<div class="row"><span>流月</span><span id="row-ly-val">正月 未（斗君未）</span></div>' in center)
    # 流曜按宫落位
    expected = {
        "亥": [("流禄", "ly "), ("流鸾", "ly ")],
        "子": [("流羊", "ly sha")],
        "戌": [("流陀", "ly sha"), ("岁破", "ly sha")],
        "卯": [("流魁", "ly ")],
        "巳": [("流钺", "ly "), ("流喜", "ly ")],
        "寅": [("流马", "ly ")],
        "辰": [("太岁", "ly tai")],
    }
    for zhi, items in expected.items():
        row, col = zl.zh.ZHI_GRID[zhi]
        body = cells["%d/%d/%d/%d" % (row, col, row + 1, col + 1)][1]
        for label, cls in items:
            ok("%s宫落%s" % (zhi, label), '<span class="%s">%s</span>' % (cls, label) in body)
    # 每个宫格的流曜都在 .liuyao 内
    for area, (_cls, body) in cells.items():
        if '<div class="liuyao">' in body:
            ok("%s流曜条在星曜层之后" % area, body.index('<div class="liuyao">') < body.index('<div class="layers">'))
    # 流曜表：10 行数据
    table_start = html.index('<table class="ln-table"><tr><th>流曜</th>')
    table = html[table_start:html.index('</table>', table_start)]
    check("流曜表数据行数", table.count("<tr>") - 1, 10)
    ok("流曜表含流禄亥", "<tr><td>流禄</td><td>亥</td>" in table)
    ok("流曜表含太岁辰", "<tr><td>太岁</td><td>辰</td>" in table)
    # 流年十二宫速查 12 行，首行流年命宫辰，次行兄弟卯
    t2 = html.index('<table class="ln-table"><tr><th>流年宫</th>')
    tab2 = html[t2:html.index('</table>', t2)]
    check("流年十二宫速查数据行数", tab2.count("<tr>") - 1, 12)
    ok("速查首行命宫在辰", "<tr><td>命宫</td><td>辰</td>" in tab2)
    ok("速查次行兄弟在卯", "<tr><td>兄弟</td><td>卯</td>" in tab2)
    # 十二流月速查 12 行，含各月干支
    t3 = html.index('<table class="ln-table"><tr><th>流月</th>')
    tab3 = html[t3:html.index('</table>', t3)]
    check("十二流月速查数据行数", tab3.count("<tr>") - 1, 12)
    for m, gz in ((1, "壬寅"), (2, "癸卯"), (3, "甲辰"), (4, "乙巳"), (5, "丙午"), (6, "丁未"),
                  (7, "戊申"), (8, "己酉"), (9, "庚戌"), (10, "辛亥"), (11, "壬子"), (12, "癸丑")):
        ok("流月%d月干支%s" % (m, gz), "<td>%s</td><td>%s</td>" % (zl.zh.format_lunar_month(m) + "月", gz) in tab3,
           "见流月速查表")


def test_month_switching():
    r = _R
    h1 = _H
    check("12个月份按钮", h1.count('<button type="button" class="ly-btn'), 12)
    ok("默认正月按钮 active", '<button type="button" class="ly-btn active" data-idx="0">正月 壬寅</button>' in h1)
    ok("默认流月切换条", '<span id="ly-cur">流月：正月 壬寅 · 流月命宫 未（本命财帛宫）</span>' in h1)
    ok("默认脚本选中 idx0", "ap(0);})();</script>" in h1)
    h7 = zl.build_html(r, 2072, month=7)
    check("月7 HTML变化", h7 == h1, False)
    ok("月7按钮 active", '<button type="button" class="ly-btn active" data-idx="6">七月 戊申</button>' in h7)
    check("月7只有一个active", h7.count("ly-btn active"), 1)
    ok("月7中宫流月行", '<div class="row"><span>流月</span><span id="row-ly-val">七月 丑（斗君未）</span></div>' in h7)
    ok("月7切换条头部", '<span id="ly-cur">流月：七月 戊申 · 流月命宫 丑（本命福德宫）</span>' in h7)
    ok("月7脚本选中 idx6", "ap(6);})();</script>" in h7)
    # 月7流月层逐宫更新为丑起命宫
    ly_names7 = zp.palace_names_by_branch("丑")
    cells = split_palaces(h7)
    for zhi in "子丑寅卯辰巳午未申酉戌亥":
        row, col = zl.zh.ZHI_GRID[zhi]
        body = cells["%d/%d/%d/%d" % (row, col, row + 1, col + 1)][1]
        ok("月7 %s宫流月层" % zhi, '<span class="ly-val" data-zhi="%s">%s</span>'
           % (zhi, zp.palace_label(ly_names7[zhi])) in body)
    # 流月层以外的静态数据不随所选月份变（同一 r）
    for tag in ('<h1>2072 壬辰 · 流年紫微盘</h1>', '<div class="row"><span>流年四化</span>'):
        ok("月7保留 %s" % tag, tag in h7)
    # 月参数越界钳制
    check("month=0 等价于正月", zl.build_html(r, 2072, month=0) == h1, True)
    h12 = zl.build_html(r, 2072, month=12)
    ok("month=12 选中腊月", 'data-idx="11">腊月 癸丑</button>' in h12 and "ap(11);})();</script>" in h12)
    check("month=13 钳制到腊月", zl.build_html(r, 2072, month=13) == h12, True)
    validate_html("月7", h7)
    validate_html("腊月", h12)


def test_purity_and_script_safety():
    html = _H
    check("仅一段内联脚本", html.count("<script"), 1)
    check("脚本闭合", html.count("</script>"), 1)
    for token in ("<script src", "<link", "<img", "<iframe", "http://", "https://", "url(",
                  "fetch(", "XMLHttpRequest", "eval(", "document.write", "localStorage", "cookie"):
        ok("无外部/危险引用 %s" % token, token not in html)
    script = html[html.index("<script>"):html.index("</script>")]
    ok("脚本为流月切换数据", "var D=" in script and 'querySelectorAll(".ly-btn")' in script)
    ok("脚本数据含十二个月", all(('"label": "%s"' % (zl.zh.format_lunar_month(m) + "月")) in script for m in range(1, 13)))
    ok("脚本数据不含HTML闭合", "</" not in script and "<!--" not in script)
    # 文本节点中无解释性段落：只检查 div/card 文案关键词
    for word in ("断语", "解盘", "建议", "化解", "主贵", "主富", "吉凶"):
        ok("文案无 %s" % word, word not in html)


def test_quanshu_contrast():
    r = ren_fixture(daxian_convention="quanshu")
    check("对照口径大限首宫为父母，83岁在未", (r["cur_daxian"]["zhi"], r["cur_daxian"]["palace"], r["cur_daxian"]["range"]),
          ("未", "财帛", (75, 84)))
    html = zl.build_html(r, 2072, month=1)
    check("对照口径标题标明", "对照口径（quanshu）：大限自父母宫起顺行" in html, True)
    ok("对照口径不冒充天纪", "大限自命宫本宫起顺行" not in html)
    # 流年干仍是壬，流年四化仍为左辅科
    ok("对照页流年四化仍用左辅科", "流年四化按壬干（天梁禄、紫微权、左辅科、武曲忌）" in html)
    ok("对照页流年四化卡", '<b>流年四化（壬干）</b>禄：天梁 → 亥' in html and "科：左辅 → 未" in html)
    # 大限宫干为癸，限四化应取癸干表（不是壬）
    dx_gan = next(p["gan"] for p in r["palaces"] if p["zhi"] == "未")
    check("对照大限宫干", dx_gan, "癸")
    dx_tup = zp.MUTAGEN[dx_gan]
    check("癸干四化表未被改动", dx_tup, ("破军", "巨门", "太阴", "贪狼"))
    ok("对照页大限四化卡标题", "<b>大限四化（癸未限）</b>" in html)
    seg = html.split("<b>大限四化（癸未限）</b>", 1)[1].split("</div>", 1)[0]
    ok("癸限化科为太阴", "科：%s → " % dx_tup[2] in seg and dx_tup[2] == "太阴")
    ok("癸限不含左辅科", "科：左辅" not in seg)
    for k, star in zip(("禄", "权", "科", "忌"), dx_tup):
        ok("癸限%s星%s" % (k, star), "%s：%s → " % (k, star) in seg)
    ok("对照页蓝框仍随流年命宫辰", 'class="p ln-ming" style="grid-area:2/1/3/2;"' in html)
    validate_html("对照口径", html)


def test_determinism():
    r1 = ren_fixture()
    r2 = ren_fixture()
    h1 = zl.build_html(r1, 2072, month=1)
    h2 = zl.build_html(r1, 2072, month=1)
    h3 = zl.build_html(r2, 2072, month=1)
    check("重复渲染同HTML", h1 == h2, True)
    check("重新排盘同HTML", h1 == h3, True)
    check("与模块级缓存一致", h1 == _H, True)
    check("输出为str且非空", isinstance(h1, str) and len(h1) > 20000, True)


def main():
    tests = [test_fixture_and_document, test_meta_and_sections, test_grid_and_layers,
             test_four_hua_left_fu, test_four_hua_cards_and_legend, test_center_and_flow_stars,
             test_month_switching, test_purity_and_script_safety, test_quanshu_contrast,
             test_determinism]
    for fn in tests:
        before = CHECKS[0]
        fn()
        print("  %-32s %3d 项断言" % (fn.__name__, CHECKS[0] - before))
    print("\ntest_ziwei_liunian_html: %d 通过 / %d 失败（共 %d 断言）"
          % (CHECKS[0] - len(FAILS), len(FAILS), CHECKS[0]))
    for f in FAILS:
        print("  FAIL " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
