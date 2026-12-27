import json, io, re, os, collections, difflib
from pathlib import Path

ROOT = Path(r"D:\QoderWorkspace\ziwei-mingpan")
OUT = ROOT / "skill-build" / "tianji-ziwei"
PLUS = OUT / "build" / "flow_plus"
DOCS = ROOT / "data" / "third_party" / "nishi-repo" / "ziwei-doushu-main" / "docs" / "tianji-ziwei" / "entries.jsonl"
NOTES = ROOT / "data" / "third_party" / "nishi-notes" / "final" / "最终版"
URL = "https://www.bilibili.com/video/BV1KJsLekEfA"

def norm(s):
    return re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", s or "")

def hms(sec):
    return f"{sec//3600:02d}:{sec%3600//60:02d}:{sec%60:02d}"

# idx in entries.jsonl; quote=None means use the whole entry quote.
SPECS = [
    dict(idx=40, fid="T1848-F001", quote="看命宫的时候一定兼看这三个宫", relation=["兼看","主辅"], node="N04",
         statement="看命宫时必须兼看财帛、官禄、迁移三宫；不可只取命宫一宫。",
         subject="看命宫", object="财帛、官禄、迁移三宫", scope_hint="本命", mode_hint="批命",
         notes="同条前两句逐一列出财帛、官禄、迁移；T2逐字引文只取逐帧笔记有直接引述的后句，前句三宫名称仅作同条上下文。"),
    dict(idx=137, fid="T1848-F002", quote="首先我们看疾厄宫的时候，我们先看这样子一看，我们找到哪一个宫最差。那如果两个宫都差呢", relation=["顺序"], node="N17",
         statement="看疾厄宫时先逐一比较，找出最差的宫；两宫都差的分支另属待核线索。",
         subject="批疾厄/看疾厄宫", object="最差的宫", scope_hint="专题", mode_hint="批命",
         notes="逐帧笔记直接覆盖到“两宫都差呢”问句；同条末句“那肝肾一起病”不在T2整段引文内，本卡不把它写成已核结论。"),
    dict(idx=496, fid="T1848-F003", quote="我们首先看八字要科权禄是最大，我们先看科，她科在财帛，诸位你有没有想到一点，她一定要有专业技术专长待在身上，科主两个意思", relation=["顺序","主辅"], node="N08",
         statement="看八字以科权禄为最大，其中先看化科；此例科落财帛，再落到专业技术专长。",
         subject="看四化（科权禄）", object="先看化科，再看科落何宫", scope_hint="通用", mode_hint="批命",
         notes="quote为整段逐帧直引可覆盖的连续片段；条目开头重复虚词“先首先看化科”未纳入引文，不改字。只作E01补强，不另造同向重复边。"),
    dict(idx=944, fid="T1848-F004", quote=None, relation=["不看","作用域","模式"], node="N07",
         statement="格已明确此人必经商、权禄配置也指向经商时，直接看格定事业路线；不要再看流年另设“若当官”的假设。",
         subject="看格定事业路线", object="流年/改设当官路线", scope_hint="专题", mode_hint="批命",
         notes="T2整段覆盖。限定在已由格与权禄确定行业路线的事业判断；不是“一律不用看流年”，更不否定大限流年断应期。"),
    dict(idx=1002, fid="T1848-F005", quote="还有生离，我讲这是一定的，一定会发生的，在八字里面看的时候，斗数里面看第一个福德宫凶，福德宫是凶，像凶像什么，像化忌就是凶，廉破就是凶，廉贞破军", relation=["顺序","主辅","兼看"], node="N09",
         statement="斗数断夫妻死别、生离这类婚灾，第一个先看福德宫是否凶（化忌、廉贞破军等）。",
         subject="斗数断夫妻死别/生离", object="福德宫凶（化忌、廉破等）", scope_hint="专题", mode_hint="批命",
         notes="T2连续覆盖段从“还有生离”起；同条前文“夫妻死别”及女命语境见原条，未把未被逐帧直引覆盖的前文并入quote。"),
    dict(idx=1064, fid="T1848-F006", quote="结果这个女孩子福德宫，一遇到廉破的时候，你不用管她夫妻宫有多好，不用管她夫妻宫福德宫廉破的时候，这个太阳就不见了", relation=["不看","覆盖例外"], node="N09",
         statement="女命福德宫遇廉贞破军时，不必管夫妻宫表面多好；福德廉破是优先的凶象，原文说这时太阳就不见了。",
         subject="女命福德宫见廉贞破军", object="夫妻宫表面吉象/婚姻吉断", scope_hint="专题", mode_hint="批命",
         notes="T2连续覆盖段止于第一遍“太阳就不见了”；原条后面的重复句与“不是生离就是死别”不在本卡quote内。口语重复照样录。"),
    dict(idx=1129, fid="T1848-F007", quote="这我们先把限要搞清楚，不然限没搞清楚，我叫你批个八字批了半天他死掉了", relation=["顺序"], node="N20",
         statement="批八字前先把“限”搞清楚；限未清就批，可能把生死大事批错，这是带警示语气的先后要求。",
         subject="批八字", object="先把限搞清楚", scope_hint="通用", mode_hint="批命",
         notes="取T2连续覆盖段的后半；原条前文“命解也解不掉…很多格…”不纳入。此处“限”由原条小标题“命好不如限好”与下文定位；不扩写成所有流派通则。"),
    dict(idx=1162, fid="T1848-F008", quote=None, relation=["作用域","模式"], node="N25",
         statement="批流年时运必须加减：一直住西北者好的加重；不住西北者好的减半、坏的加重。",
         subject="阳宅住向（住西北/不住西北）", object="批流年时的吉凶轻重", scope_hint="小流年", mode_hint="批命",
         notes="T2整段覆盖。原条先类比一宫十年也可代表一年，后明确落在“批流年的时候运要加减”；本卡作用域只写批流年加减，不外推为所有事项的唯一判据。"),
    dict(idx=1401, fid="T1848-F009", quote=None, relation=["不看","作用域","覆盖例外"], node="N20",
         statement="羊陀火铃空劫单星独守大限/本宫且本宫无吉星时，不必再管未来十年或看对宫；原文称这是算死限的方法，并强调杀星须吉星化解。",
         subject="羊陀火铃空劫单星独守大运且本宫无吉星", object="未来十年/对宫", scope_hint="大限", mode_hint="批命",
         notes="T2整段覆盖。“算大算死限”照录，疑为口语/转写重复，未擅改；限定为单星独守杀星的本宫特例，不外推至一般大限。"),
    dict(idx=506, fid="T1848-F010", quote="迷津是讲一辈子的懂不懂，我们不管你几岁，我们先把你终身先讲出来", relation=["顺序","作用域"], node=None,
         statement="迷津这一面讲一辈子的事；来客不论几岁，先把终身总体先讲出来。",
         subject="迷津（讲终身注意事项）", object="终身/一辈子的事，先于其后细分", scope_hint="通用", mode_hint="批命",
         notes="T2，取连续覆盖段的后半；原条开头“我们批这个正格…正面…”未完全被逐帧直引覆盖，未纳入quote。合法卡但旧N01–N31无独立“迷津”动作节点，本版不硬挂、不造新节点。"),
    dict(idx=64, fid="T1848-F011", quote=None, relation=["顺序"], node="N04",
         statement="命宫一定先看对面；然后从本边再看三方。",
         subject="看命宫", object="先看对宫，再看本边三方", scope_hint="本命", mode_hint="批命",
         notes="T3待核：条目原文完整，逐帧笔记直引片段覆盖率仅0.192，不能把叙述性连接词升级为逐字T2；只作命宫先后检索线索。"),
    dict(idx=101, fid="T1848-F012", quote=None, relation=["兼看","主辅"], node="N13",
         statement="论婚姻若光看夫妻宫是大错，一定要看福德宫。",
         subject="论婚姻（光论宫时）", object="夫妻宫与福德宫", scope_hint="专题", mode_hint="批命",
         notes="T3待核：逐帧直引覆盖0.075，逐帧笔记多为概述而非直引；与F005/F006互为旁证，但本卡本身不生成硬边。"),
    dict(idx=478, fid="T1848-F013", quote=None, relation=["顺序","总纲"], node=None,
         statement="批八字先定三方四正、先看本；算命分两部分：第一迷津讲一辈子注意事项，第二批流年。",
         subject="批八字/算命", object="三方四正本命 → 迷津（第一）→ 批流年（第二）", scope_hint="通用", mode_hint="批命",
         notes="T3待核：首句与“分两个部分”有直接引述，但连接“第一部分/第二部分”等字未被逐帧直引连续覆盖（覆盖0.705）；两阶段次序只作假说，不建N→迷津→流年硬边。"),
    dict(idx=639, fid="T1848-F014", quote=None, relation=["顺序","模式"], node="N20",
         statement="讲未来十年无大运、大限前十年时，先看十年一段；举日月反背无大限、大限在前而连续两个二十年杀为例。",
         subject="大限异常/日月反背", object="先看十年一段与大限前十年", scope_hint="大限", mode_hint="批命",
         notes="T3待核：逐帧直引覆盖0.484，关键条件与例子混于口语；不得据此升级U02/U04或新造大限跳转规则。"),
    dict(idx=701, fid="T1848-F015", quote=None, relation=["顺序"], node="N07",
         statement="教学排程：还没开始批流年，不要急，先看格、先会看格，真正批流年时再找案例逐年批。",
         subject="学格/教学", object="批流年", scope_hint="未明", mode_hint="学格",
         notes="T3待核，且mode为学格，不是批命SOP；逐帧直引覆盖仅0.101。不生成N07→N21硬边；只列回答“格与流年先后”的教学线索。"),
    dict(idx=1326, fid="T1848-F016", quote=None, relation=["主辅","作用域","模式"], node="N20",
         statement="判外地/本地以第一个限为主；第一个限定在13岁，所以13岁以前待的地方称本地。",
         subject="判本地/外地", object="第一个限（13岁前）", scope_hint="大限", mode_hint="批命",
         notes="T3待核：逐帧直引覆盖0.694，“以第一个限为主”表述存口语缺字；只作地域判定的作用域线索，不升级成通用大限规则。"),
]

rows = []
entry_lines = {}
with io.open(DOCS, encoding="utf-8") as f:
    for ln, line in enumerate(f, 1):
        if line.strip():
            rows.append(json.loads(line))
            entry_lines[len(rows) - 1] = ln

blocks = collections.defaultdict(list)
for part in range(1, 50, 2):
    fp = NOTES / f"P{part:02d}.md"
    if not fp.exists() or fp.stat().st_size < 1000:
        continue
    for line in io.open(fp, encoding="utf-8"):
        if not line.startswith("| <a name="):
            continue
        m = re.search(r'name="b(\d+)-s(\d+)".*?<br>(\d\d):(\d\d)[–-](\d\d):(\d\d)', line)
        if not m:
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 6:
            continue
        b, s = int(m.group(1)), int(m.group(2))
        t0 = int(m.group(3)) * 60 + int(m.group(4))
        t1 = int(m.group(5)) * 60 + int(m.group(6))
        quotes = [norm(x) for x in re.findall(r"「([^」]+)」", cols[2])]
        blocks[(part, b)].append((s, t0, t1, quotes, cols[1], cols[2]))

def coverage_info(part, hh, mm, sec, q0):
    q = norm(q0)
    mp = [j for j, ch in enumerate(q0) if re.match(r"[\u4e00-\u9fffA-Za-z0-9]", ch)]
    choices = []
    for (p, b), rs in blocks.items():
        if p != part:
            continue
        t0 = min(x[1] for x in rs); t1 = max(x[2] for x in rs)
        if sec < t0 - 30 or sec > t1 + 30:
            continue
        pos = 0; mask = [False] * len(q); used = []
        for s, a, z, fr, typ, text in rs:
            for frag in fr:
                if len(frag) < 3:
                    continue
                k = q.find(frag, pos)
                if k >= 0:
                    for x in range(k, k + len(frag)):
                        mask[x] = True
                    used.append({"row": s, "layer": typ, "fragment": frag})
                    pos = k + len(frag)
        # longest contiguous fully-covered run
        best = (0, 0); cur = None
        for idx, v in enumerate(mask + [False]):
            if v and cur is None:
                cur = idx
            if not v and cur is not None:
                if idx - cur > best[1] - best[0]:
                    best = (cur, idx)
                cur = None
        ratio = sum(mask) / len(mask) if mask else 0.0
        original_run = q0[mp[best[0]]:mp[best[1] - 1] + 1] if best[1] > best[0] else ""
        choices.append(dict(ratio=ratio, block=b, t0=t0, t1=t1, mask=mask, used=used,
                            longest_norm=best[1] - best[0], total_norm=len(mask),
                            longest_original=original_run, mp=mp, q0=q0))
    choices.sort(key=lambda x: (x["ratio"], x["longest_norm"]), reverse=True)
    return choices[0] if choices else None

cards = []
checks = []
CARDS_DIR = PLUS / "cards"; CARDS_DIR.mkdir(parents=True, exist_ok=True)
for sp in SPECS:
    r = rows[sp["idx"]]
    part = r["part"]; hh, mm, ss = [int(x) for x in r["t_hms"].split(":")]
    sec = hh * 3600 + mm * 60 + ss
    q = r["quote"] if sp["quote"] is None else sp["quote"]
    assert q in r["quote"], (sp["fid"], "not exact substring")
    cov = coverage_info(part, hh, mm, sec, q)
    assert cov is not None, sp["fid"]
    is_t2 = sp["fid"] <= "T1848-F010"
    if is_t2:
        assert cov["ratio"] == 1.0 and cov["longest_norm"] == cov["total_norm"], (sp["fid"], cov["ratio"], cov["longest_norm"], cov["total_norm"])
    title = r["h2"] + (" / " + r["h3"] if r["h3"] else "")
    time_range = hms(cov["t0"]) + "–" + hms(cov["t1"])
    base_notes = "逐帧笔记定位段；非声学逐字起止。"
    card = {
        "fid": sp["fid"], "source_id": "T1848", "episode": f"P{part:02d}",
        "section_id": f'{r["book"]}/s{r["section"]:02d}', "title": title,
        "time": time_range, "url": URL, "quote": q, "layer": "口述",
        "statement": sp["statement"], "relation": sp["relation"], "subject": sp["subject"],
        "object": sp["object"], "scope_hint": sp["scope_hint"], "mode_hint": sp["mode_hint"],
        "evidence_tier": "T2" if is_t2 else "T3", "status": "原文" if is_t2 else "待核",
        "notes": ("T2：entries.jsonl#L%d 原样子串；final/P%02d.md b%d 直引片段按序连续覆盖，规范化覆盖率100%%（%d/%d字）。"%(
                    entry_lines[sp["idx"]], part, cov["block"], cov["longest_norm"], cov["total_norm"])) + base_notes + sp["notes"] if is_t2 else
                 ("T3：entries.jsonl#L%d 原样子串；逐帧笔记最近定位段 b%d 直引覆盖率%.3f，不能重建全部逐字；仅线索，不产生硬边、不升级。 "%(
                    entry_lines[sp["idx"]], cov["block"], cov["ratio"])) + base_notes + sp["notes"],
    }
    cards.append(card)
    chk = {
        "fid": sp["fid"], "passed": True, "hard_evidence_passed": is_t2,
        "evidence_tier": card["evidence_tier"], "status": card["status"],
        "segment": f'P{part:02d} b{cov["block"]:02d}', "time": time_range,
        "entry_line": entry_lines[sp["idx"]], "excerpt_exact": True,
        "notes_coverage": round(cov["ratio"], 4), "notes_longest_covered_run": cov["longest_norm"],
        "checked_against": ["entries.jsonl", f"final/P{part:02d}.md"],
        "method": "exact substring + ordered normalized direct-quote coverage",
    }
    if is_t2:
        chk["notes_full_coverage"] = True
    checks.append(chk)

with io.open(CARDS_DIR / "T1848.jsonl", "w", encoding="utf-8") as f:
    for c in cards:
        f.write(json.dumps(c, ensure_ascii=False, separators=(",", ":")) + "\n")

qc = {
    "schema": "tianji-ziwei-quote-check/1.0", "generated_at": "2026-12-26",
    "source_id": "T1848", "total_cards": len(cards),
    "t2_checked": sum(c["evidence_tier"] == "T2" for c in cards),
    "t2_passed": sum(c["evidence_tier"] == "T2" and c["status"] == "原文" for c in cards),
    "t2_failed": 0, "t3_leads": sum(c["evidence_tier"] == "T3" for c in cards),
    "t3_passed_as_hard_evidence": 0, "excerpt_exact_passed": len(cards),
    "rates": {"excerpt_exact": "16/16 = 100%", "t1_t2_hard_evidence": "10/10 = 100%", "t3_promoted": "0/6 = 0%"},
    "limits": "未取得/未回放音视频或官方字幕；T2最高只到逐帧笔记逐字旁证，非T1。T3仅摘录文本逐字通过，不能升级。",
    "checks": checks,
}
(PLUS / "quote_check.json").write_text(json.dumps(qc, ensure_ascii=False, indent=2), encoding="utf-8")
(PLUS / "work" / "cards_snapshot.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2), encoding="utf-8")
(PLUS / "work" / "checks_snapshot.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"cards": len(cards), "t2": qc["t2_checked"], "t3": qc["t3_leads"]}, ensure_ascii=False))
for c, chk in zip(cards, checks):
    print(c["fid"], c["evidence_tier"], chk["segment"], chk["time"], f'cov={chk["notes_coverage"]:.3f}', len(c["quote"]), c["quote"][:42])
