#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ziwei_html.py 渲染测试：4×4 宫位坐标、星曜庙旺四化、高亮、图例、打印样式、确定性、纯盘面。

fixture 默认传天纪（daxian_convention="tianji"）。运行：python test_ziwei_html.py
"""
import datetime as _dt
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ziwei_pan as zp  # noqa: E402
import ziwei_html as zh  # noqa: E402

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


D = _dt.date
BASE = dict(birth_solar=D(1990, 5, 15), hour=12, sex="男",
            target_year=2026, daxian_convention="tianji")
REN = dict(birth_solar=D(1992, 5, 15), hour=12, sex="男",
           target_year=2026, daxian_convention="tianji")
FORBIDDEN = ["全" + "书", "判" + "读", "--" + "interpret", "SLO" + "TS",
             "md_" + "to_html", "为" + "福", "南北斗" + "应期",
             "十二支" + "所忌", "纳音" + "忌宫", "解灾" + "检查",
             "借" + "对宫", "天府" + "化科"]


def fixture(**over):
    kw = dict(BASE)
    kw.update(over)
    return zp.build(**kw)


def palace_blocks(html):
    """按宫格起点切块，返回 {grid_area: 块文本}。"""
    out = {}
    for chunk in html.split('<div class="p" style="grid-area:')[1:]:
        area = chunk.split(";", 1)[0]
        out[area] = chunk
    return out


def test_structure():
    r = fixture()
    html = zh.render_html(r)
    ok("DOCTYPE", html.startswith("<!DOCTYPE html>"))
    ok("html lang", '<html lang="zh-CN">' in html)
    ok("charset", '<meta charset="UTF-8">' in html)
    ok("viewport", 'name="viewport"' in html)
    ok("title", "<title>紫微斗数命盘 · 庚午年四月廿一 · 午时 · 男命</title>" in html)
    ok("完整闭合", html.rstrip().endswith("</div></body></html>"))
    ok("无脚本", "<script" not in html.lower())
    ok("无外链资源", not re.search(r'<(?:link|img|iframe)\b', html, re.I))
    ok("内嵌样式", "<style>" in html and "</style>" in html)
    check("宫格块数", len(palace_blocks(html)), 12)
    check("宫格div数", html.count('<div class="p" style="grid-area:'), 12)
    for title in ("十二宫盘", "四化（生年干 庚）", "小限", "童限", "当前运限"):
        ok("含章节 %s" % title, title in html)
    ok("命盘下方有图例", '<div class="legend"><b>图例：</b>' in html)
    for leg in ('<span class="lg lu">禄</span> 化禄', '<span class="lg quan">权</span> 化权',
                '<span class="lg ke">科</span> 化科', '<span class="lg ji">忌</span> 化忌',
                "粗体为主星", "金色小字为庙旺", "红底岁数为当前大限"):
        ok("图例说明 %s" % leg, leg in html)
    for banned in FORBIDDEN:
        ok("默认HTML不含%s" % banned, banned not in html)


def test_grid_placement():
    r = fixture()
    html = zh.render_html(r)
    blocks = palace_blocks(html)
    check("地支网格表", zh.ZHI_GRID, {
        "巳": (1, 1), "午": (1, 2), "未": (1, 3), "申": (1, 4),
        "辰": (2, 1), "酉": (2, 4), "卯": (3, 1), "戌": (3, 4),
        "寅": (4, 1), "丑": (4, 2), "子": (4, 3), "亥": (4, 4)})
    check("网格坐标集合", set(blocks), {"%d/%d/%d/%d" % (row, col, row + 1, col + 1)
                                      for row, col in zh.ZHI_GRID.values()})
    for p in r["palaces"]:
        row, col = zh.ZHI_GRID[p["zhi"]]
        area = "%d/%d/%d/%d" % (row, col, row + 1, col + 1)
        block = blocks.get(area, "")
        ok("%s宫在%s" % (p["zhi"], area), '<span class="p-gan">%s%s</span>'
           % (p["gan"], p["zhi"]) in block)
        nm = zp.palace_label(p["name"])
        ok("%s宫名%s" % (p["zhi"], nm), nm in block)
        ok("%s宫星曜渲染" % p["zhi"], all(s[0] in block for s in p["stars"]))
    # 四隅与中宫：中宫跨 2–3 行列，不覆盖宫格
    ok("中宫定位", "grid-area:2/2/4/4" in html or "grid-area:2 / 2 / 4 / 4" in html
       or ".center{" in html and "grid-area" in html)
    check("命宫格", "命宫" in blocks["4/4/5/5"], True)
    check("身宫角标同宫", "命宫◆身宫" in blocks["4/4/5/5"], True)
    check("命宫星曜天梁", "天梁" in blocks["4/4/5/5"], True)


def test_star_rendering():
    r = fixture()
    html = zh.render_html(r)
    blocks = palace_blocks(html)
    ok("主星样式", '<span class="st major">紫微<sup class="miao">得地</sup></span>' in blocks["3/4/4/5"])
    ok("辅星样式", '<span class="st minor">左辅</span>' in blocks["1/3/2/4"])
    ok("杂曜样式", '<span class="st tiny">病</span>' in blocks["4/1/5/2"])
    ok("辅煞星样式", '<span class="st minor">天刑</span>' in blocks["4/3/5/4"])
    ok("太阳化禄", '<span class="st major">太阳<sup class="miao">得地</sup><span class="si lu">禄</span></span>' in html)
    ok("武曲化权", '<span class="st major">武曲<sup class="miao">旺</sup><span class="si quan">权</span></span>' in html)
    ok("太阴化科", '<span class="st major">太阴<sup class="miao">不得地</sup><span class="si ke">科</span></span>' in html)
    ok("天同化忌", '<span class="st major">天同<sup class="miao">庙</sup><span class="si ji">忌</span></span>' in html)
    check("整盘生年四化标记数", html.count('<span class="si '), 4)
    check("禄权科忌样式齐全", all(('class="si %s"' % c) in html for c in ("lu", "quan", "ke", "ji")), True)
    # 中宫四化定位
    for line in ("<span>化禄</span><span>太阳 · 财帛宫</span>",
                 "<span>化权</span><span>武曲 · 疾厄宫</span>",
                 "<span>化科</span><span>太阴 · 财帛宫</span>",
                 "<span>化忌</span><span>天同 · 迁移宫</span>"):
        ok("中宫四化行 %s" % line, line in html)
    # 生年四化卡
    ok("四化卡标题", "四化（生年干 庚）" in html)
    for star, cname, cls in (("太阳", "化禄", "lu"), ("武曲", "化权", "quan"),
                             ("太阴", "化科", "ke"), ("天同", "化忌", "ji")):
        ok("四化卡 %s" % star, '<div class="sh %s"><b>%s · %s</b><p>' % (cls, cname, star) in html)
    # 庙旺：逐星核对 sup 文本
    for p in r["palaces"]:
        for name, bright, _m in p["stars"]:
            if bright:
                ok("%s庙旺%s" % (name, bright), "%s<sup class=\"miao\">%s</sup>" % (name, bright) in html)


def test_left_fu_mutagen():
    r = zp.build(**REN)
    check("fixture为壬年", r["info"]["year_gan"], "壬")
    check("fixture天纪默认", r["daxian_convention"], "tianji")
    check("壬年生年四化", r["meta"]["mutagen"], ("天梁", "紫微", "左辅", "武曲"))
    html = zh.render_html(r)
    ok("左辅带科标记", '<span class="st minor">左辅<span class="si ke">科</span></span>' in html)
    check("整盘四化标记数", html.count('<span class="si '), 4)
    ok("科标记紧跟左辅", re.search(r'左辅<span class="si ke">科</span>', html) is not None)
    ok("天府不带科标记", re.search(r'天府(?:<sup class="miao">[^<]*</sup>)?<span class="si ', html) is None)
    ok("中宫化科行", "<span>化科</span><span>左辅 · " in html)
    ok("四化卡化科左辅", '<div class="sh ke"><b>化科 · 左辅</b><p>' in html)
    ok("四化卡无天府科", '<b>化科 · 天府</b>' not in html)
    ok("天府仍在盘上", "天府" in html)
    # 左辅位置应在命盘宫格里、不是被漏掉
    blocks = palace_blocks(html)
    ok("左辅落在宫格内", any("左辅" in b for b in blocks.values()))
    # 庚年样本中辅星不带标记
    h2 = zh.render_html(fixture())
    ok("庚年左辅无化标记", '<span class="st minor">左辅</span>' in h2)


def test_highlights():
    r = fixture()
    html = zh.render_html(r)
    check("高亮当前大限", r["cur_daxian"]["zhi"], "寅")
    check("高亮当前大限岁段", r["cur_daxian"]["range"], (35, 44))
    check("高亮当前大限宫位", r["cur_daxian"]["palace"], "田宅")
    blocks = palace_blocks(html)
    ok("寅宫大限角标高亮", '<span class="p-dx cur">35–44</span>' in blocks["4/1/5/2"])
    check("全盘仅一处当前大限角标高亮", html.count('<span class="p-dx cur">'), 1)
    ok("大限表当前行高亮", '<td class="dx-cur">35–44 ← 当前</td>' in html)
    ok("大限表表头", "<th>岁数</th><th>宫位</th><th>地支</th><th>宫干支</th>" in html)
    ok("大限天纪标题", "大限 · 天纪排盘口径：大限自命宫本宫起顺行" in html)
    # 小限表当前行：37 岁在辰
    check("当前小限", (r["cur_xiaoxian"]["zhi"], 37 in r["cur_xiaoxian"]["ages"]), ("辰", True))
    row = re.search(r'<tr><td class="dx-cur">辰</td>(.*?)</tr>', html, re.S)
    ok("小限当前行存在于表中", row is not None)
    if row:
        ok("小限当前行标注", "← 当前" in row.group(1) and "1、13、25、37、49" in row.group(1))
    ok("中心当前运限", "<p><b>2026 年（丙午），虚岁 37</b></p>" in html)
    ok("中心大限行", "<p>大限：35–44 岁 行 <b>寅</b>（田宅宫）</p>" in html)
    ok("中心小限行", "<p>小限：行 <b>辰</b>（奴仆宫）</p>" in html)
    ok("中宫流年行", '<div class="row cur"><span>流年</span><span>丙午（虚岁37）</span></div>' in html)
    # 天纪高亮不能落在旧法宫位卯上
    ok("卯宫不带当前角标", '<span class="p-dx cur">35–44</span>' not in blocks["3/1/4/2"])


def test_quanshu_contrast():
    r = zp.build(**dict(BASE, daxian_convention="quanshu"))
    html = zh.render_html(r)
    check("对照口径当前大限", (r["cur_daxian"]["zhi"], r["cur_daxian"]["palace"]), ("卯", "官禄"))
    ok("对照页显示quanshu标签", "对照口径（quanshu）：大限自父母宫起顺行" in html)
    ok("对照页不冒充天纪", "天纪排盘口径" not in html)
    ok("对照页当前高亮在卯", '<span class="p-dx cur">35–44</span>' in palace_blocks(html)["3/1/4/2"])
    ok("对照页中心大限", "<p>大限：35–44 岁 行 <b>卯</b>（官禄宫）</p>" in html)
    for banned in FORBIDDEN:
        ok("对照HTML不含%s" % banned, banned not in html)
    # 阳女逆行动态文字
    rf = fixture(sex="女")
    hf = zh.render_html(rf)
    ok("阳女动态逆行标识", "天纪排盘口径：大限自命宫本宫起逆行" in hf)
    ok("阳女不写顺行标识", "大限自命宫本宫起顺行" not in hf)


def test_html_purity():
    r = fixture()
    html = zh.render_html(r)
    for name in ("parse_" + "interpret", "md_" + "to_html", "SLO" + "TS"):
        ok("模块无%s" % name, not hasattr(zh, name))
    for cls in ('class="q"', 'class="verdict"', 'class="empty"', 'class="hl"',
                'class="tag"', 'class="slot"'):
        ok("输出无旧槽位%s" % cls, cls not in html)
    ok("无占位文案", "此处待" not in html and "待补" not in html)
    ok("无inline旧样式q", ".q{" not in html and ".q::before" not in html)
    check("render_html参数名", list(__import__("inspect").signature(zh.render_html).parameters),
          ["r", "gen_note"])


def test_escape_and_note():
    r = fixture(place="<b>测试&地</b>")
    html = zh.render_html(r, gen_note='<script>alert("x")</script>')
    ok("出生地转义", "&lt;b&gt;测试&amp;地&lt;/b&gt;" in html)
    ok("原始标签不注入", "<b>测试&地</b>" not in html and "<script>alert" not in html)
    ok("gen_note转义显示", "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;" in html)
    ok("默认页脚含排盘说明", "排盘由 <b>ziwei_pan.py</b> 计算，纯盘面数据，可复现" in html)


def test_print_and_media():
    html = zh.render_html(fixture())
    ok("打印媒体查询", "@media print" in html and "@page" in html)
    ok("打印去背景", ".p{min-height:auto;background:#fff;}" in html)
    ok("小屏媒体查询", "@media (max-width:880px)" in html and "@media (max-width:560px)" in html)
    ok("4列4行网格", "repeat(4," in html and "grid-template-rows:repeat(4" in html)
    for color_var in ("--red:#9e2318", "--green:#37693f", "--purple:#63417f", "--blue:#2a608f"):
        ok("颜色变量%s" % color_var, color_var in html)
    ok("打印保留星色", "print-color-adjust" in html)


def test_determinism_and_parity():
    r1 = fixture()
    r2 = fixture()
    h1 = zh.render_html(r1)
    h2 = zh.render_html(r2)
    h3 = zh.render_html(r1)
    check("两次构建同HTML", h1 == h2, True)
    check("重复渲染同HTML", h1 == h3, True)
    check("渲染确定性长度", len(h1), len(h2))
    # md 报告同样是天纪当前大限
    rep = zp.format_report(r1)
    ok("md与html口径一致", "大限自命宫本宫起顺行" in rep and "大限自命宫本宫起顺行" in h1)
    ok("md当前大限与html一致", "大限：35-44 岁 行 寅（田宅宫）" in rep
       and "<p>大限：35–44 岁 行 <b>寅</b>（田宅宫）</p>" in h1)
    # 基础命盘只画生年四化，流年四化与流曜由流年盘渲染
    ok("基础盘图例指向流年盘", "大限 / 流年四化与流曜见流年盘" in h1)


def main():
    tests = [test_structure, test_grid_placement, test_star_rendering,
             test_left_fu_mutagen, test_highlights, test_quanshu_contrast,
             test_html_purity, test_escape_and_note, test_print_and_media,
             test_determinism_and_parity]
    for fn in tests:
        before = CHECKS[0]
        fn()
        print("  %-28s %3d 项断言" % (fn.__name__, CHECKS[0] - before))
    print("\ntest_ziwei_html: %d 通过 / %d 失败（共 %d 断言）"
          % (CHECKS[0] - len(FAILS), len(FAILS), CHECKS[0]))
    for f in FAILS:
        print("  FAIL " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
