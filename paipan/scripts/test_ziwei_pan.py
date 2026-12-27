#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ziwei_pan.py 回归测试：纯计算锚点 + 天纪口径（大限起宫、壬干化科）+ 排盘-only 静态扫描。

只用标准库。运行：python test_ziwei_pan.py
"""
import datetime as _dt
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ziwei_pan as zp  # noqa: E402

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


def D(y, m, d):
    return _dt.date(y, m, d)


# ---------------------------------------------------------------------------
# 基础常量
# ---------------------------------------------------------------------------
def test_mutagen_table():
    check("壬干四化", zp.MUTAGEN["壬"], ("天梁", "紫微", "左辅", "武曲"))
    check("甲干四化", zp.MUTAGEN["甲"], ("廉贞", "破军", "武曲", "太阳"))
    check("乙干四化", zp.MUTAGEN["乙"], ("天机", "天梁", "紫微", "太阴"))
    check("丙干四化", zp.MUTAGEN["丙"], ("天同", "天机", "文昌", "廉贞"))
    check("丁干四化", zp.MUTAGEN["丁"], ("太阴", "天同", "天机", "巨门"))
    check("戊干四化", zp.MUTAGEN["戊"], ("贪狼", "太阴", "右弼", "天机"))
    check("己干四化", zp.MUTAGEN["己"], ("武曲", "贪狼", "天梁", "文曲"))
    check("庚干四化", zp.MUTAGEN["庚"], ("太阳", "武曲", "太阴", "天同"))
    check("辛干四化", zp.MUTAGEN["辛"], ("巨门", "太阳", "文曲", "文昌"))
    check("癸干四化", zp.MUTAGEN["癸"], ("破军", "巨门", "太阴", "贪狼"))
    check("四化表覆盖十干", len(zp.MUTAGEN), 10)
    check("壬干科星不是天府", "天府" in zp.MUTAGEN["壬"], False)


# ---------------------------------------------------------------------------
# 紫微定位 / 天府镜像
# ---------------------------------------------------------------------------
ZIWEI_TABLE = [
    (2, 1, "丑"), (2, 2, "寅"), (2, 3, "寅"), (2, 28, "卯"),
    (3, 1, "辰"), (3, 2, "丑"), (3, 27, "戌"),
    (4, 1, "亥"), (4, 2, "辰"),
    (5, 1, "午"), (5, 6, "未"), (5, 21, "戌"), (5, 29, "午"),
    (6, 1, "酉"), (6, 2, "午"), (6, 4, "辰"), (6, 13, "亥"),
]


def _ming_zhi_for_ju(ju):
    """取生年干甲下，使命宫纳音五行局为 ju 的一个命宫地支。"""
    yin_gan = zp.GAN[zp.YIN_GAN[zp.GAN.index("甲")]]
    for mz in zp.ZHI:
        mg = zp.GAN[(zp.GAN.index(yin_gan) + zp.zhi_to_pan(mz)) % 10]
        if zp.WUXING_TO_JU[zp.nayin_of(mg, mz)[1]] == ju:
            return mz
    raise AssertionError("找不到局数 %d" % ju)


def _board_for(ju, day):
    mz = _ming_zhi_for_ju(ju)
    board, meta = zp.stars_by_branch(mz, mz, "甲", "子", 1, day, "子", True, True)
    return mz, board, meta


def _where_star(board, star):
    return [z for z, stars in board.items() if any(s[0] == star for s in stars)]


def test_ziwei_by_rule():
    for ju, day, want in ZIWEI_TABLE:
        mz, board, meta = _board_for(ju, day)
        check("%d局%d日紫微" % (ju, day), meta["ziwei_zhi"], want)
        check("%d局%d日命宫局数" % (ju, day), meta["ju"], ju)


def test_ziwei_tianfu_mirror():
    for ju, day, _want in ZIWEI_TABLE:
        _mz, board, meta = _board_for(ju, day)
        zw, tf = meta["ziwei_zhi"], meta["tianfu_zhi"]
        check("%d局%d日天府镜像" % (ju, day),
              zp.zhi_to_pan(tf), (12 - zp.zhi_to_pan(zw)) % 12)


# ---------------------------------------------------------------------------
# 纳音 / 五行局 / 农历 / 命身宫 / 小限
# ---------------------------------------------------------------------------
def test_nayin():
    cases = [("甲", "子", "海中金"), ("丙", "寅", "炉中火"), ("戊", "辰", "大林木"),
             ("庚", "午", "路旁土"), ("壬", "申", "剑锋金"), ("戊", "戌", "平地木"),
             ("丙", "午", "天河水"), ("壬", "戌", "大海水")]
    for g, z, want in cases:
        got = zp.nayin_of(g, z)
        check("纳音%s%s" % (g, z), got[0], want)


def test_wuxing_ju():
    check("五行局映射", zp.WUXING_TO_JU,
          {"水": 2, "木": 3, "金": 4, "土": 5, "火": 6})
    for name, ju in [("水二局", 2), ("木三局", 3), ("金四局", 4),
                     ("土五局", 5), ("火六局", 6)]:
        check("局名%s" % name, zp.JU_NAME[ju], name)


def test_lunar_conversion():
    check("农历1990-05-15", zp.solar_to_lunar(1990, 5, 15), (1990, 4, 21, False))
    check("农历回推1990四月廿一", zp.lunar_to_solar(1990, 4, 21), D(1990, 5, 15))
    check("农历2026-09-28", zp.solar_to_lunar(2026, 9, 28), (2026, 8, 18, False))
    check("农历回推2026八月十八", zp.lunar_to_solar(2026, 8, 18), D(2026, 9, 28))
    for leap in (False, True):
        d = zp.lunar_to_solar(1990, 5, 1, leap=leap)
        ly, lm, ld, lp = zp.solar_to_lunar(d.year, d.month, d.day)
        check("闰五月往返 leap=%s" % leap, (ly, lm, ld, lp), (1990, 5, 1, leap))
        days = zp.lunar_month_days(1990, 5, leap=leap)
        ok("1990五月%s天数29/30" % ("闰" if leap else ""), days in (29, 30), str(days))
        last = zp.lunar_to_solar(1990, 5, days, leap=leap)
        check("五月%s末日往返" % ("闰" if leap else ""),
              zp.solar_to_lunar(last.year, last.month, last.day), (1990, 5, days, leap))


def test_ming_shen():
    d = zp.lunar_to_solar(1990, 2, 10)
    r = zp.resolve(d, 10, 0, "男", "next-month", "next-day")
    check("二月巳时生月", r["lunar"][1:3], (2, 10))
    check("二月巳时时辰", r["hour_zhi"], "巳")
    check("二月巳时命宫", r["ming_zhi"], "戌")
    check("二月巳时身宫", r["shen_zhi"], "申")
    # 十二时辰遍历：同一日命身宫随生时位移
    for h in range(0, 24, 2):
        rr = zp.resolve(D(1990, 5, 15), h, 30, "男", "next-month", "next-day")
        m = (rr["month_num"] - 1) % 12
        t = zp.ZHI.index(rr["hour_zhi"])
        check("命宫公式 %02d:30" % h, rr["ming_zhi"], zp.pan_to_zhi((m - t) % 12))
        check("身宫公式 %02d:30" % h, rr["shen_zhi"], zp.pan_to_zhi((m + t) % 12))


def test_xiaoxian_start():
    check("小限起宫表", zp.XIAOXIAN_START,
          {"寅": "辰", "午": "辰", "戌": "辰", "申": "戌", "子": "戌", "辰": "戌",
           "巳": "未", "酉": "未", "丑": "未", "亥": "丑", "卯": "丑", "未": "丑"})
    r = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2026)
    check("午年男小限首宫", r["yun"]["xiaoxian"][0]["zhi"], "辰")
    check("午年男小限1岁", r["yun"]["xiaoxian"][0]["ages"][0], 1)
    check("小限命宫序列长度", [row["zhi"] for row in r["yun"]["xiaoxian"]],
          list("辰巳午未申酉戌亥子丑寅卯"))
    check("37岁小限", r["cur_xiaoxian"]["zhi"], "辰")
    rf = zp.build(D(1990, 5, 15), hour=12, sex="女", target_year=2026)
    check("性别反转小限逆行", [row["zhi"] for row in rf["yun"]["xiaoxian"]],
          list("辰卯寅丑子亥戌酉申未午巳"))
    check("女命37岁小限仍在起宫", rf["cur_xiaoxian"]["zhi"], "辰")
    rm = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2015)
    rf2 = zp.build(D(1990, 5, 15), hour=12, sex="女", target_year=2015)
    check("26岁男命小限顺行", (rm["age"], rm["cur_xiaoxian"]["zhi"]), (26, "巳"))
    check("26岁女命小限逆行", (rf2["age"], rf2["cur_xiaoxian"]["zhi"]), (26, "卯"))


# ---------------------------------------------------------------------------
# 基线盘：1990-05-15 午时 男
# ---------------------------------------------------------------------------
def _major_positions(r):
    out = {}
    for p in r["palaces"]:
        for s in p["stars"]:
            if s[0] in zp.MAJOR_STARS:
                out[s[0]] = p["zhi"]
    return out


def _star_map(r):
    out = {}
    for p in r["palaces"]:
        for name, bright, mut in p["stars"]:
            out[name] = (p["zhi"], bright, mut)
    return out


def test_baseline_chart():
    r = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2026)
    info, meta = r["info"], r["meta"]
    check("基线农历", info["lunar"], (1990, 4, 21, False))
    check("基线年干支", (info["year_gan"], info["year_zhi"]), ("庚", "午"))
    check("基线命宫", info["ming_zhi"], "亥")
    check("基线身宫", info["shen_zhi"], "亥")
    check("基线五行局", meta["ju"], 5)
    check("基线紫微", meta["ziwei_zhi"], "戌")
    check("基线天府", meta["tianfu_zhi"], "午")
    check("基线命主", zp.SOUL_STAR[info["ming_zhi"]], "巨门")
    check("基线身主", zp.BODY_STAR[info["year_zhi"]], "火星")
    check("基线命宫干", meta["ming_gan"], "丁")
    check("基线十二宫数", len(r["palaces"]), 12)
    check("基线宫名集合", sorted(p["name"] for p in r["palaces"]),
          sorted(zp.PALACE_NAMES))
    check("基线宫支", [p["zhi"] for p in r["palaces"]], list("寅卯辰巳午未申酉戌亥子丑"))
    check("基线十四主星", _major_positions(r), {
        "紫微": "戌", "天机": "酉", "太阳": "未", "武曲": "午",
        "天同": "巳", "廉贞": "寅", "天府": "午", "太阴": "未",
        "贪狼": "申", "巨门": "酉", "天相": "戌", "天梁": "亥",
        "七杀": "子", "破军": "辰"})
    sm = _star_map(r)
    for star, want in (("文昌", "辰"), ("文曲", "戌"), ("地劫", "巳"), ("地空", "巳")):
        check("午时%s定位" % star, sm[star][0], want)
    check("左辅定位", sm["左辅"][0], "未")
    check("生年四化星", meta["mutagen"], ("太阳", "武曲", "太阴", "天同"))
    check("太阳化禄标记", sm["太阳"][2], "禄")
    check("武曲化权标记", sm["武曲"][2], "权")
    check("太阴化科标记", sm["太阴"][2], "科")
    check("天同化忌标记", sm["天同"][2], "忌")
    check("天府无生年四化", sm["天府"][2], None)
    muts = [(n, m) for n, (_z, _b, m) in sm.items() if m]
    check("整盘四化标记数量", len(muts), 4)
    ok("整盘杂曜非空", len(sm) > 60, "共%d颗" % len(sm))
    # 庙旺：每颗有表的星其亮度与表一致
    bad = []
    for name, (z, bright, _m) in sm.items():
        if name in zp.BRIGHTNESS and zp.BRIGHTNESS[name].get(z) != bright:
            bad.append((name, z, bright))
    check("庙旺落陷一致", bad, [])
    # 十二神存在且各十二枚
    cs = [n for n, _v in sm.items() if n in zp.CHANGSHENG_NAMES]
    bs = [n for n, _v in sm.items() if n in zp.BOSHI_NAMES]
    check("长生十二神齐全", len(cs), 12)
    check("博士十二神齐全", len(bs), 12)
    check("流年2026", r["current_gz"], "丙午")
    check("虚岁37", r["age"], 37)
    check("基线无警告", r["warnings"], [])
    check("基线输入记录", (r["place"], r["sex"]), (None, "男"))
    check("board与palaces星数一致", sum(len(v) for v in r["board"].values()),
          sum(len(p["stars"]) for p in r["palaces"]))


# ---------------------------------------------------------------------------
# 真太阳时
# ---------------------------------------------------------------------------
def test_true_solar():
    d0, h0, m0, shift = zp.apply_true_solar(D(1994, 7, 28), 13, 30, 104.066, [])
    check("成都校正后日期不变", d0, D(1994, 7, 28))
    check("成都校正后时辰", (h0, m0 // 15), (12, 1))
    ok("成都总校正量约-70分", -71.0 < shift < -69.0, str(shift))
    check("120E经度差", (120.0 - 120.0) * 4.0, 0.0)
    ok("均时差在-15~17分", all(-15.0 <= zp.equation_of_time_minutes(2026, m, 15) <= 17.0
                                for m in range(1, 13)))
    r0 = zp.build(D(1994, 7, 28), hour=13, minute=30, sex="男")
    check("无经度按钟表时未时", r0["info"]["hour_zhi"], "未")
    r1 = zp.build(D(1994, 7, 28), hour=13, minute=30, sex="男",
                  longitude=104.066, true_solar=True)
    check("成都经度校正为午时", r1["info"]["hour_zhi"], "午")
    check("成都午时命宫", r1["info"]["ming_zhi"], "丑")
    check("成都午时身宫", r1["info"]["shen_zhi"], "丑")
    check("成都午时局数", r1["meta"]["ju"], 2)
    rep = zp.format_report(r1)
    ok("报告含真太阳时校正", "真太阳时校正" in rep)
    ok("报告含跨时辰提示", "校正后跨时辰" in rep, rep[:200])
    ok("报告命主巨门", "命主：巨门" in rep)
    ok("报告化忌太阳", "化忌：太阳" in rep)
    ok("报告含复核提示", "复核" in rep or "请以真太阳时为准" in rep)
    r2 = zp.build(D(1994, 7, 28), hour=13, minute=30, sex="男",
                  longitude=104.066, true_solar=False)
    check("关闭校正按钟表时未时", r2["info"]["hour_zhi"], "未")
    ok("关闭校正无校正警告", not any("真太阳时校正" in w for w in r2["warnings"]))


# ---------------------------------------------------------------------------
# 天纪大限口径
# ---------------------------------------------------------------------------
def _brief(rows):
    return [(r["zhi"], r["palace"], r["range"]) for r in rows]


def _report_section(rep, title):
    start = rep.index(title)
    rest = rep[start:]
    nxt = rest.find("\n## ", 1)
    return rest if nxt < 0 else rest[:nxt]


def test_daxian_defaults():
    check("默认口径常量", zp.DAXIAN_DEFAULT, "tianji")
    check("可选口径", zp.DAXIAN_CHOICES, ("tianji", "quanshu", "common"))
    check("None归一", zp.normalize_daxian_convention(None), "tianji")
    check("common归一", zp.normalize_daxian_convention("common"), "tianji")
    check("大小写与空白", zp.normalize_daxian_convention("  QuanShu "), "quanshu")
    raised = False
    try:
        zp.normalize_daxian_convention("bogus")
    except ValueError:
        raised = True
    ok("未知口径抛ValueError", raised)


def test_daxian_tianji():
    r = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2026)
    check("默认build口径记录", r["daxian_convention"], "tianji")
    check("默认生效序列即天纪序列", r["yun"]["daxian"], r["yun"]["daxian_tianji"])
    check("common兼容别名指向天纪", r["yun"]["daxian_common"], r["yun"]["daxian_tianji"])
    got = _brief(r["yun"]["daxian"])
    want = [("亥", "命宫", (5, 14)), ("子", "父母", (15, 24)), ("丑", "福德", (25, 34)),
            ("寅", "田宅", (35, 44)), ("卯", "官禄", (45, 54)), ("辰", "奴仆", (55, 64)),
            ("巳", "迁移", (65, 74)), ("午", "疾厄", (75, 84)), ("未", "财帛", (85, 94)),
            ("申", "子女", (95, 104)), ("酉", "妻妾", (105, 114)), ("戌", "兄弟", (115, 124))]
    check("阳男天纪大限序列", got, want)
    check("阳男天纪首宫", (got[0][1], r["yun"]["forward"]), ("命宫", True))
    check("天纪模式标签", zp.daxian_mode_label(r),
          "天纪排盘口径：大限自命宫本宫起顺行")

    rf = zp.build(D(1990, 5, 15), hour=12, sex="女")
    gf = _brief(rf["yun"]["daxian"])
    check("阳女天纪首宫", (gf[0][1], rf["yun"]["forward"]), ("命宫", False))
    check("阳女天纪前三宫", [x[1] for x in gf[:3]], ["命宫", "兄弟", "妻妾"])
    check("阳女天纪地支逆行", [x[0] for x in gf[:5]], ["亥", "戌", "酉", "申", "未"])
    check("阳女方向标签", zp.daxian_mode_label(rf),
          "天纪排盘口径：大限自命宫本宫起逆行")


def test_daxian_quanshu():
    r = zp.build(D(1990, 5, 15), hour=12, sex="男",
                 daxian_convention="quanshu", target_year=2026)
    check("quanshu口径记录", r["daxian_convention"], "quanshu")
    check("quanshu生效序列", r["yun"]["daxian"], r["yun"]["daxian_quanshu"])
    got = _brief(r["yun"]["daxian"])
    want = [("子", "父母", (5, 14)), ("丑", "福德", (15, 24)), ("寅", "田宅", (25, 34)),
            ("卯", "官禄", (35, 44)), ("辰", "奴仆", (45, 54)), ("巳", "迁移", (55, 64)),
            ("午", "疾厄", (65, 74)), ("未", "财帛", (75, 84)), ("申", "子女", (85, 94)),
            ("酉", "妻妾", (95, 104)), ("戌", "兄弟", (105, 114)), ("亥", "命宫", (115, 124))]
    check("阳男旧起法大限序列", got, want)
    check("阳男旧起法首宫父母", got[0][1], "父母")
    check("quanshu模式标签", zp.daxian_mode_label(r),
          "对照口径（quanshu）：大限自父母宫起顺行")

    rf = zp.build(D(1990, 5, 15), hour=12, sex="女", daxian_convention="quanshu")
    gf = _brief(rf["yun"]["daxian"])
    check("阳女旧起法首宫兄弟", (gf[0][1], rf["yun"]["forward"]), ("兄弟", False))
    check("阳女旧起法前三宫", [x[1] for x in gf[:3]], ["兄弟", "妻妾", "子女"])
    check("阳女旧起法地支逆行", [x[0] for x in gf[:4]], ["戌", "酉", "申", "未"])
    check("阳女quanshu标签", zp.daxian_mode_label(rf),
          "对照口径（quanshu）：大限自兄弟宫起逆行")

    # 阴男（辛未年）阴女：方向相反，起宫规则仍成立
    ry = zp.build(D(1991, 5, 15), hour=12, sex="男")
    check("1991辛未为阴年", (ry["info"]["year_gan"], zp.GAN.index(ry["info"]["year_gan"]) % 2),
          ("辛", 1))
    check("阴男天纪顺逆", ry["yun"]["forward"], False)
    check("阴男天纪首宫", _brief(ry["yun"]["daxian"])[0][1], "命宫")
    check("阴男天纪首岁等于局数", _brief(ry["yun"]["daxian"])[0][2][0], ry["meta"]["ju"])
    check("阴男天纪第二宫", _brief(ry["yun"]["daxian"])[1][1], "兄弟")
    check("阴男天纪标签", zp.daxian_mode_label(ry),
          "天纪排盘口径：大限自命宫本宫起逆行")
    rq = zp.build(D(1991, 5, 15), hour=12, sex="男", daxian_convention="quanshu")
    check("阴男旧起法首宫兄弟", _brief(rq["yun"]["daxian"])[0][1], "兄弟")
    check("阴男旧起法首岁等于局数", _brief(rq["yun"]["daxian"])[0][2][0], rq["meta"]["ju"])
    check("阴男旧起法方向", rq["yun"]["forward"], False)
    check("阴男旧起法标签", zp.daxian_mode_label(rq),
          "对照口径（quanshu）：大限自兄弟宫起逆行")
    rqy = zp.build(D(1991, 5, 15), hour=12, sex="女", daxian_convention="quanshu")
    check("阴女旧起法方向顺行", rqy["yun"]["forward"], True)
    check("阴女旧起法首宫父母", _brief(rqy["yun"]["daxian"])[0][1], "父母")
    rty = zp.build(D(1991, 5, 15), hour=12, sex="女")
    check("阴女天纪首宫命宫", _brief(rty["yun"]["daxian"])[0][1], "命宫")
    check("阴女天纪方向顺行", rty["yun"]["forward"], True)


def test_daxian_consistency():
    r = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2026)
    rc = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2026,
                  daxian_convention="common")
    rt = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2026,
                  daxian_convention="tianji")
    check("common结果同tianji", (rc["cur_daxian"], rc["daxian_convention"]),
          (r["cur_daxian"], "tianji"))
    check("显式tianji同默认", _brief(rt["yun"]["daxian"]), _brief(r["yun"]["daxian"]))
    check("2026天纪当前大限", (r["cur_daxian"]["zhi"], r["cur_daxian"]["palace"],
                               r["cur_daxian"]["range"]), ("寅", "田宅", (35, 44)))
    rq = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=2026,
                  daxian_convention="quanshu")
    check("2026旧法当前大限", (rq["cur_daxian"]["zhi"], rq["cur_daxian"]["palace"],
                               rq["cur_daxian"]["range"]), ("卯", "官禄", (35, 44)))
    ok("默认与对照当前大限不同", r["cur_daxian"]["zhi"] != rq["cur_daxian"]["zhi"])
    for year in (1994, 2000, 2004, 2009, 2014, 2019, 2026, 2036, 2046, 2066, 2072, 2110):
        for conv in ("tianji", "quanshu"):
            rr = zp.build(D(1990, 5, 15), hour=12, sex="男", target_year=year,
                          daxian_convention=conv)
            want = zp.age_at(rr["yun"]["daxian"], rr["age"])
            check("%d岁%s当前大限" % (rr["age"], conv), rr["cur_daxian"], want)
            ok("%d岁%s当前大限非空" % (rr["age"], conv), rr["cur_daxian"] is not None)
    for year in (1994, 2004, 2016, 2026, 2050, 2072, 2080, 2110):
        rr = zp.build(D(1990, 5, 15), hour=12, sex="女", target_year=year)
        check("%d岁阳女天纪当前大限" % rr["age"], rr["cur_daxian"],
              zp.age_at(rr["yun"]["daxian"], rr["age"]))
        ok("%d岁阳女天纪当前大限在序列内" % rr["age"],
           rr["cur_daxian"] in rr["yun"]["daxian"])


def test_reports():
    r = zp.build(D(1990, 5, 15), hour=11, minute=30, sex="男", target_year=2026)
    rep = zp.format_report(r)
    check("报告默认大限标题", "## 大限 · 天纪排盘口径：大限自命宫本宫起顺行" in rep, True)
    sec = _report_section(rep, "## 大限 ·")
    lines = [l for l in sec.splitlines() if l.startswith("- ")]
    check("报告天纪前三条大限", lines[:3],
          ["- 5-14 岁：亥（命宫）", "- 15-24 岁：子（父母宫）", "- 25-34 岁：丑（福德宫）"])
    ok("报告当前大限标记", "- 35-44 岁：寅（田宅宫） ← 当前" in lines)
    ok("报告当前运限年份", "- 年份：2026 年（丙午），虚岁 37" in rep)
    ok("报告当前运限大限", "- 大限：35-44 岁 行 寅（田宅宫）" in rep)
    ok("报告命身与局", all(x in rep for x in (
        "命宫：丁亥", "身宫：亥", "五行局：土五局", "紫微：戌 ／ 天府：午",
        "命主：巨门 ／ 身主：火星")))
    check("报告十二宫表完整", len([l for l in rep.splitlines() if l.startswith("| ")]), 13)

    rq = zp.build(D(1990, 5, 15), hour=11, minute=30, sex="男",
                  daxian_convention="quanshu", target_year=2026)
    repq = zp.format_report(rq)
    check("报告对照大限标题",
          "## 大限 · 对照口径（quanshu）：大限自父母宫起顺行" in repq, True)
    secq = _report_section(repq, "## 大限 ·")
    linesq = [l for l in secq.splitlines() if l.startswith("- ")]
    check("报告旧法前三条大限", linesq[:3],
          ["- 5-14 岁：子（父母宫）", "- 15-24 岁：丑（福德宫）", "- 25-34 岁：寅（田宅宫）"])
    ok("报告对照当前大限", "- 35-44 岁：卯（官禄宫） ← 当前" in linesq)
    ok("报告对照当前运限", "- 大限：35-44 岁 行 卯（官禄宫）" in repq)

    forbidden = ["南北斗" + "应期", "为" + "福", "十二支" + "所忌", "纳音" + "忌宫",
                 "解灾" + "检查", "断事" + "年份", "判" + "读", "吉" + "凶",
                 "此盘主" + "贵", "此盘主" + "富", "婚姻" + "如何", "事业" + "如何"]
    for text, tag in ((rep, "天纪报告"), (repq, "对照报告")):
        for word in forbidden:
            ok("%s无%s" % (tag, word), word not in text)
    ok("报告只保留盘面与状态标题", all(h not in rep for h in (
        "南北斗", "十二支", "纳音忌", "解灾", "判" + "读")))


# ---------------------------------------------------------------------------
# CLI 与目录静态扫描
# ---------------------------------------------------------------------------
def test_cli_help():
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run([sys.executable, os.path.join(HERE, "ziwei_pan.py"), "--help"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    out = p.stdout.decode("utf-8", "replace")
    check("--help退出码", p.returncode, 0)
    ok("--help列出--daxian", "--daxian" in out)
    ok("--help默认tianji", "tianji" in out and "默认" in out)
    ok("--help列出quanshu与common", "quanshu" in out and "common" in out)
    ok("--help无旧解释参数", ("--" + "interpret") not in out)
    ok("--help无旧解释参数帮助", ("--" + "interpret") not in out
       and "读取" not in out.split("--format")[0][-200:])


def test_static_scan():
    banned_paths = ["chap" + "ters", "pat" + "terns.md", "cheat" + "sheet.md",
                    "glos" + "sary.md", "README.en.md", ".gitignore"]
    for name in banned_paths:
        ok("目标不得存在%s" % name, not os.path.exists(os.path.join(ROOT, name)))
    # 独立部署（ziwei-tianji-pan/）：顶层含 SKILL.md/README.md；
    # 内嵌到天纪紫微 skill（<skill>/paipan/）：入口由宿主 SKILL.md 承担，paipan/ 只保留 MIT LICENSE 与 assets。
    host_entry = os.path.join(os.path.dirname(ROOT), "SKILL.md")
    if os.path.basename(ROOT) == "paipan" and os.path.isfile(host_entry):
        allowed_top = {"LICENSE", "scripts", "references"}
    else:
        allowed_top = {"SKILL.md", "README.md", "LICENSE", "scripts", "references"}
    check("目标顶层条目", sorted(os.listdir(ROOT)), sorted(allowed_top))
    allowed_scripts = {"ziwei_pan.py", "ziwei_html.py", "ziwei_liunian_html.py",
                       "test_ziwei_pan.py", "test_ziwei_html.py",
                       "test_ziwei_liunian_html.py"}
    got_scripts = {n for n in os.listdir(HERE) if not n.startswith("__pycache__")}
    check("scripts资产清单", sorted(got_scripts), sorted(allowed_scripts))
    check("references资产清单", os.listdir(os.path.join(ROOT, "references")),
          ["paipan-rules.md"])
    forbidden = ["--" + "interpret", "parse_" + "interpret", "md_" + "to_html",
                 "SLO" + "TS", "全" + "书", "判" + "读", "天府" + "化科",
                 "南北斗" + "应期", "十二支" + "所忌", "纳音" + "忌宫",
                 "解灾" + "检查", "chap" + "ters/", "pat" + "terns.md",
                 "cheat" + "sheet.md", "glos" + "sary.md"]
    hits = []
    scanned = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in files:
            if not fn.endswith((".py", ".md", ".txt", ".json", ".yaml", ".yml")) \
                    and fn != "LICENSE":
                continue
            path = os.path.join(base, fn)
            scanned += 1
            with open(path, "r", encoding="utf-8") as fh:
                text = fh.read()
            for word in forbidden:
                if word in text:
                    hits.append((os.path.relpath(path, ROOT), word))
    check("静态扫描命中", hits, [])
    ok("静态扫描覆盖全部资产", scanned >= 8, "扫描%d个文件" % scanned)
    # 目标目录不得有章节式子目录或解读资料
    subdirs = set()
    for base, dirs, _files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for d in dirs:
            subdirs.add(os.path.relpath(os.path.join(base, d), ROOT))
    check("目标子目录", sorted(subdirs), ["references", "scripts"])


def main():
    tests = [test_mutagen_table, test_ziwei_by_rule, test_ziwei_tianfu_mirror,
             test_nayin, test_wuxing_ju, test_lunar_conversion, test_ming_shen,
             test_xiaoxian_start, test_baseline_chart, test_true_solar,
             test_daxian_defaults, test_daxian_tianji, test_daxian_quanshu,
             test_daxian_consistency, test_reports, test_cli_help, test_static_scan]
    for fn in tests:
        before = CHECKS[0]
        fn()
        print("  %-28s %3d 项断言" % (fn.__name__, CHECKS[0] - before))
    print("\ntest_ziwei_pan: %d 通过 / %d 失败（共 %d 断言）"
          % (CHECKS[0] - len(FAILS), len(FAILS), CHECKS[0]))
    for f in FAILS:
        print("  FAIL " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
