import json, io, os, shutil, hashlib, datetime, collections
from pathlib import Path

ROOT = Path(r"D:\QoderWorkspace\ziwei-mingpan")
OUT = ROOT / "skill-build" / "tianji-ziwei"
BUILD = OUT / "build"
PLUS = BUILD / "flow_plus"
OLD = BUILD / "flow_graph.json"
V3 = BUILD / "flow_graph_v3.json"
BACKUP = BUILD / "flow_graph_v2.backup.json"
URL = "https://www.bilibili.com/video/BV1KJsLekEfA"

def load(p):
    return json.load(io.open(p, encoding="utf-8"))
def dump(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

old_hash = sha(OLD)
if not BACKUP.exists():
    shutil.copy2(OLD, BACKUP)
assert sha(BACKUP) == old_hash
g = load(OLD)
cards = [json.loads(l) for l in io.open(PLUS / "cards" / "T1848.jsonl", encoding="utf-8") if l.strip()]
qc = load(PLUS / "quote_check.json")
assert len(cards) == 16 and len({c["fid"] for c in cards}) == 16
cmap = {c["fid"]: c for c in cards}
cards_by_node = collections.defaultdict(list)
for c in cards:
    if c["evidence_tier"] == "T2":
        # F010 has no dedicated node in the old graph and is deliberately left unmapped.
        m = {"T1848-F001":"N04","T1848-F002":"N17","T1848-F003":"N08","T1848-F004":"N07",
             "T1848-F005":"N09","T1848-F006":"N09","T1848-F007":"N20","T1848-F008":"N25","T1848-F009":"N20"}
        if c["fid"] in m:
            cards_by_node[m[c["fid"]]].append(c["fid"])

# Locate old cards without changing any of them.
old_cards = {}
for fp in sorted((BUILD / "flow").glob("P*.jsonl")):
    for l in io.open(fp, encoding="utf-8"):
        if l.strip():
            r = json.loads(l); old_cards[r["id"]] = r
p46 = old_cards["P11-F046"]
supp = load(PLUS / "work" / "cards_snapshot.json")  # read-only sanity: cards already persisted
assert [c["fid"] for c in supp] == [c["fid"] for c in cards]
docs698 = None
with io.open(ROOT / "data" / "third_party" / "nishi-repo" / "ziwei-doushu-main" / "docs" / "tianji-ziwei" / "entries.jsonl", encoding="utf-8") as f:
    for i, l in enumerate(f):
        if i == 698:
            docs698 = json.loads(l); break
assert docs698 and "命上八字婚姻没有问题" in docs698["quote"] and "我们才需要去改他有问题的" in docs698["quote"]

# Deep copy of v2, then additive edits only.
g["schema_version"] = "tianji-ziwei-flow-graph/3.0-evidence-plus"
g["generated_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
node_by_id = {n["id"]: n for n in g["nodes"]}
for nid, fids in cards_by_node.items():
    ev = node_by_id[nid].setdefault("evidence", [])
    for fid in fids:
        if fid not in ev:
            ev.append(fid)

def edge_from_card(eid, fid, frm, to, typ, order, scope, relation, note):
    c = cmap[fid]
    return {
        "id": eid, "from": frm, "to": to, "type": typ, "order": order, "scope": scope,
        "evidence": [fid], "evidence_id": fid, "quote": c["quote"], "url": c["url"], "time": c["time"],
        "relation": relation, "note": note, "constraint": "explicit",
        "basis": {"evidence_id": fid, "evidence": [fid], "quote": c["quote"], "url": c["url"], "time": c["time"],
                  "scope": scope, "constraint": "explicit", "evidence_tier": c["evidence_tier"], "status": c["status"]},
        "source_layer": "新增T2卡；逐帧直引旁证，最高T2，未冒充T1。",
    }

new_edges = [
    edge_from_card("E05","T1848-F005","N09","N13","before","明确先行（条件限定）",
        "女命斗数断夫妻死别/生离类婚灾：先把福德宫凶（化忌、廉破等）作为第一检查点",
        "先看福德宫凶，再据此论夫妻死别/生离；本卡不是“任何婚姻吉凶都先只看福德”的无限规则。",
        "由T2新卡生成。原条同语境为女命婚灾；不得外推为所有合婚、所有婚姻事项的唯一总则。"),
    edge_from_card("E06","T1848-F004","N07","N21","not_required","明确不看（条件限定）",
        "本命格与权禄已确定必经商/事业路线时，定路线这一步不看流年另设假设",
        "看格即可定事业路线，不要再看流年另设“若当官会怎样”。",
        "负向作用域约束，非时序边；不否定大限流年用于应期或例外，也不把“格优先”扩成所有流年判断。"),
    edge_from_card("E07","T1848-F006","N09","N13","overrides","明示覆盖/不必再管（条件限定）",
        "女命福德宫见廉贞破军：不必管夫妻宫表面多好；福德廉破的凶象优先",
        "福德廉破是优先的凶象；不必管夫妻宫多好，也不能拿夫妻宫好来抵销。",
        "覆盖边仅限福德廉破这一已述条件；T2引文止于“太阳就不见了”，原条后面续论生离死别只属未升格上下文，不写成T2已核结论。"),
    edge_from_card("E08","T1848-F008","N25","N21","modifies","明确作用域修正（批流年必做加减）",
        "批流年时以实际住向修正吉凶轻重；原文例：一直住西北，好的加重；不住西北，好的减半、坏的加重",
        "阳宅住向修正批流年吉凶权重：住西北与不住西北的加减不同。",
        "权重修正不等于取消大限/流年星象，不生成确定分数；只在原文明示的批流年作用域使用，对大限是否同样加减留待回查。"),
]
e09 = {
    "id":"E09", "from":"N13", "to":"N27", "type":"triggers", "order":"明确触发/退出条件（阳宅配命）",
    "scope":"考虑以阳宅配命改婚姻运时：命上八字婚姻无问题→不改；有问题→才改有问题的部分",
    "evidence":[p46["id"]], "evidence_id":p46["id"], "quote":p46["quote"], "url":URL, "time":p46["tc"],
    "relation":"先由命诊明婚姻有无问题；无问题不改运（退出），有问题才进入阳宅改运。",
    "note":"旧卡复核为显式条件约束，并非新卡；顺序本身不是“阳宅先于命”，而是命诊结果触发或禁止后续改运。",
    "constraint":"explicit",
    "basis":{"evidence_id":p46["id"],"evidence":[p46["id"]],"quote":p46["quote"],"url":URL,"time":p46["tc"],
             "scope":"阳宅配命改婚姻运的触发/禁止条件","constraint":"explicit","evidence_tier":"T2（旧一手逐帧卡复核）"},
    "source_layer":"旧卡原文已有，旧图order=未说明；本轮按“触发/退出条件”口径复核。另有新源T1848摘录全句逐字旁证。",
    "corroboration":{"source_id":"T1848","entry":"entries.jsonl#L699（0-based #698）","episode":"P11","t_hms":docs698["t_hms"],
                     "url":URL,"quote":docs698["quote"],"verification":"逐帧笔记直引连续覆盖，T2文本旁证；未另立重复卡。",
                     "scope_narrowing":"新源把语境明确为“阳宅上天文地理配的时候”，故scope不扩为所有化解。"},
}
new_edges.append(e09)
assert len(g["edges"]) == 4 and len(new_edges) == 5
existing_edge_ids = {e["id"] for e in g["edges"]}
assert not existing_edge_ids.intersection(e["id"] for e in new_edges)
g["edges"].extend(new_edges)
assert len(g["nodes"]) == 31 and len(g["edges"]) == 9
assert all(n["id"] in node_by_id for e in new_edges for n in ({"id":e["from"]},{"id":e["to"]}))

g["stats"]["edges"] = len(g["edges"])
g["stats"]["nodes"] = len(g["nodes"])
g["stats"]["new_valid_cards"] = 16
g["stats"]["new_t2_cards"] = 10
g["stats"]["new_t3_leads"] = 6
g["stats"]["new_explicit_edges"] = 5
g["stats"]["nodes_upgraded"] = 0
g["stats"]["conflicts_added"] = 0
g["evidence_plus"] = {
    "version":"flow_plus_v3", "generated_at":g["generated_at"], "baseline_graph":str(OLD), "baseline_sha256":old_hash,
    "backup":str(BACKUP), "cards_file":"build/flow_plus/cards/T1848.jsonl", "quote_check":"build/flow_plus/quote_check.json",
    "new_cards":cards, "new_card_node_map":{k:v for k,v in sorted(sum(([ (f,n) for f in fs] for n,fs in cards_by_node.items()),[]))},
    "unmapped_valid_cards":["T1848-F010"], "t3_leads_not_added_to_graph":[c["fid"] for c in cards if c["evidence_tier"]=="T3"],
    "new_edge_ids":[e["id"] for e in new_edges], "reinforced_edges":[{"edge_id":"E01","added_cards":["T1848-F003"],"effect":"补强已有“先四化/先科→财”方向；不新增平行边，旧边对象不改。"}],
    "reaudited_existing_cards":[{"id":"P11-F046","effect":"复核为N13→N27 triggers，新边E09；新源#698仅旁证，不另卡。"}],
    "dedupe_crossrefs":[
        {"new_excerpt":"entries.jsonl#L356（#355）","old_refs":["P07-F001"],"reason":"同一“先总格、再例外”原话，旧图已有；不另卡。"},
        {"new_excerpt":"entries.jsonl#L699（#698）","old_refs":["P11-F046"],"reason":"同句阳宅配命改婚姻原则；旧卡为最强既有证据，新源只作E09旁证。"},
        {"new_excerpt":"entries.jsonl#L742（#741）","old_refs":["P11-F063"],"reason":"同段“任一宫须看对面三方”；旧卡已定论，不另卡、不机械泛化出边。"},
        {"new_excerpt":"entries.jsonl#L922（#921）","old_refs":["P15-F017"],"reason":"同句拿到八字先画三方四正；旧卡已明确先行，不重复为新卡/边。"},
        {"new_excerpt":"entries.jsonl#L1191（#1190）","old_refs":["P19-F004","P19-F028"],"reason":"同句大限为主小流年为辅；旧图已有E02相关明确先行证据，不重复建N20→N21；时间标注差异仅记待回放核对，不是教义冲突。"},
    ],
    "new_conflicts":[],
    "verification":{"excerpt_exact":"16/16","t2_hard":"10/10","t3_promoted":0,"t1_obtained":0},
}
g["source_files"] = list(dict.fromkeys(list(g.get("source_files",[])) + ["build/flow_plus/cards/T1848.jsonl","build/flow_plus/quote_check.json"]))
assert g["unresolved"] == load(OLD)["unresolved"]
dump(V3, g)
assert sha(OLD) == old_hash and sha(BACKUP) == old_hash

# ---------- merge report ----------
status_counts = collections.Counter(n["status"] for n in g["nodes"])
partial = [n for n in g["nodes"] if n["status"] != "已确立"]
incident = {e["from"] for e in g["edges"]} | {e["to"] for e in g["edges"]}
no_edge = [n for n in g["nodes"] if n["id"] not in incident]
rev_node = {fid:nid for nid,fids in cards_by_node.items() for fid in fids}
def name(n): return n.get("name") or n.get("title") or n.get("label") or n["id"]

with io.open(PLUS / "merge_report.md", "w", encoding="utf-8") as f:
    f.write("# flow_plus v3 合并报告\n\n")
    f.write("| 指标 | 结果 |\n|---|---|\n")
    f.write("| 新增来源数 | **1**（具名新卡来源T1848；另有10张T2由NFRAME一手逐帧直引交叉覆盖，属既有基线笔记语料，不重复计“新来源”） |\n")
    f.write("| 新增合法卡数 | **16**（T2原文10；T3待核线索6） |\n")
    f.write("| 新增明确边数 | **5**（E05–E09；before 1、triggers 1、负向作用域 not_required 1、overrides 1、modifies 1） |\n")
    f.write("| 新增节点数 | **0** |\n| 升级节点数 | **0** |\n| 仍部分确立节点数 | **24** |\n| 未定项数 | **5**（U01–U05原样保留；新冲突0） |\n")
    f.write("| 图规模 | 节点31→31；边4→9；核心卡497→506（仅追加9张T2；F010留合法卡但不硬挂） |\n")
    f.write("| 旧文件保护 | v2 sha256 `%s`；备份同hash；v3另写，不覆盖旧图 |\n\n" % old_hash)
    f.write("## 证据门槛与通过率\n\n")
    f.write(f"- 机器核验：摘录原样子串 **{qc['excerpt_exact_passed']}/{qc['total_cards']} = 100%**；T2逐字旁证 **{qc['t2_passed']}/{qc['t2_checked']} = 100%**；T3提升 **0/6**；T1取得 **0**。\n")
    f.write("- T2 = quote在entries摘录中逐字存在，且同一有名字段的逐帧笔记「」直引片段按序**连续覆盖规范化后的100%字符**。定位时间是逐帧段范围，不是伪造的声学逐字起止。\n")
    f.write("- T3 = 摘录逐字存在，但逐帧直引覆盖率不足；本版只保存线索，不追加进任何节点、不生成硬边，更未把三家二手笔记/外部紫微书/AI概述当作者原话。\n")
    f.write("- 本机未取得/未回放原始视频、音轨、官方字幕；最高只到T2。\n\n")
    f.write("## 新增T2卡（10张）与落图\n\n| fid | 讲次/定位段 | 关系 | 节点/用途 | 一句人话 |\n|---|---|---|---|---|\n")
    for c in cards[:10]:
        use = rev_node.get(c["fid"], "未硬挂；合法卡")
        if c["fid"]=="T1848-F010": use="未硬挂（旧31节点无独立迷津节点）"
        f.write(f"| {c['fid']} | {c['episode']} {c['time']} | {'/'.join(c['relation'])} | {use} | {c['statement']} |\n")
    f.write("\n> 上表“节点/用途”只表示主挂节点；F005/F006的边对象，以及F004/F008/F009的边/例外用途见下节。\n\n")
    f.write("## 新增T3线索（6张，不入图）\n\n| fid | 讲次定位 | mode/scope | 逐帧直引覆盖 | 线索 |\n|---|---|---|---|---|\n")
    ckmap = {x["fid"]:x for x in qc["checks"]}
    for c in cards[10:]:
        f.write(f"| {c['fid']} | {c['episode']} {c['time']} | {c['mode_hint']}/{c['scope_hint']} | {ckmap[c['fid']]['notes_coverage']:.3f} | {c['statement']} |\n")
    f.write("\n## 新增明确边（E05–E09）\n\n| id | 起点→终点 | type | constraint | 证据 | scope |\n|---|---|---|---|---|---|\n")
    for e in new_edges:
        f.write(f"| {e['id']} | {e['from']}→{e['to']} | {e['type']} | {e['constraint']} | {e['evidence_id']} ({e['time']}) | {e['scope']} |\n")
    f.write("\n### 逐边原文与含义\n\n")
    for e in new_edges:
        f.write(f"- **{e['id']} {e['from']}→{e['to']} · {e['type']}**：{e['relation']}  \n")
        f.write(f"  原话：「{e['quote']}」  \n")
        f.write(f"  定位：{e['url']}；{e['time']}；evidence_id={e['evidence_id']}。  \n")
        f.write(f"  限制：{e['note']}\n")
        if e["id"]=="E09":
            cr=e["corroboration"]
            f.write(f"  新源全句旁证（T1848 {cr['episode']} {cr['t_hms']}）：{cr['quote']}  \n")
            f.write("  该旁证未另立重复卡；E09仍以旧P11-F046为证据主键，旧卡quote的省略号不补写成逐字全文。\n")
    f.write("\n## 去重、旧卡复核与冲突\n\n")
    for x in g["evidence_plus"]["dedupe_crossrefs"]:
        f.write(f"- {x['new_excerpt']} ↔ {', '.join(x['old_refs'])}：{x['reason']}\n")
    f.write("\n- **P11-F046旧卡复核**：旧图把它记order未说明、未连边；其内容是“无问题不改/有问题才改”的触发与退出条件，本轮按任务允许的触发口径复核为E09 triggers；不是凭新卡重复计边，也不是把“命”与“阳宅”误写成先后。\n")
    f.write("- **旧E01补强**：F003“先看科→科落财帛→专业技术”只加强已有N08→N10，不另建平行边。\n")
    f.write("- **旧E02不重计**：同句大限为主/小流年为辅已在旧卡；新摘录仅旁证。P19-F004旧tc与整理摘录t_hms的差异留作回放核对，不作新冲突。\n")
    f.write("- **新冲突0**：未发现与旧结论直接相反的新T2原话；F004/F008/F009均为带条件的负向/修正/例外，不与旧边无条件矛盾。\n\n")
    f.write("## 节点状态：不升级的理由与仍缺项\n\n")
    f.write(f"- 已确立：{status_counts['已确立']}；部分确立：{status_counts['部分确立']}。新增卡只补强/增加约束，未清除任何一个部分节点的具体pending或冲突，故**不把“多一张卡”冒充“状态升级”**。\n")
    f.write("- 仍部分确立：" + "、".join(n["id"] for n in partial) + "。\n")
    f.write(f"- v3仍有{len(no_edge)}个节点没有任何显式跨节点边（旧无、新亦无）：" + "、".join(n["id"] for n in no_edge) + "。已确立性质的节点不等于流程次序已定。\n")
    f.write("- 未定项：" + "；".join(f"{u['id']} {u['title']}" for u in g["unresolved"]) + "。全部原样保留，不裁决。\n\n")
    f.write("## 产物与验收检查\n\n")
    f.write("- `gap_analysis.md`：旧31节点/4边逐节点核心证据卡与缺陷，10个明确检索问题。\n- `sources_inventory.md`：23行来源/目录盘点，含不可得项。\n- `cards/T1848.jsonl`：16行，一卡一行，字段按指定schema。\n- `quote_check.json`：每卡passed/segment/time/coverage。\n- `../flow_graph_v3.json`与`../flow_graph_v2.backup.json`；`../../references/00C-批命流程-证据补全版.md`。\n- 未修改`SKILL.md`、`references/00-批命流程.md`与旧`build/flow_graph.json`。\n")

# ---------- 00C ----------
partial_txt = "、".join(f"{n['id']} {name(n)}" for n in partial)
with io.open(OUT / "references" / "00C-批命流程-证据补全版.md", "w", encoding="utf-8") as f:
    f.write("# 00C《天纪》批命流程（证据补全版）\n\n")
    f.write(f"> 基线：旧图31节点/4边（sha256 `{old_hash[:16]}…`）。本文件只作验收候选，**不替换**`00-批命流程.md`、`SKILL.md`；旧图未动。  \n")
    f.write("> 证据层级：本机没有可回放的原始视频/官方字幕，**T1=0**；强证据只到一手逐帧笔记逐字直引交叉的**T2**。T2不冒称声学逐字，T3只作假说。未引外部紫微知识。\n\n")
    f.write("## 一、相对旧版的增量\n\n")
    f.write("### 1. 新增来源与合法卡\n\n")
    f.write("- 新具名卡来源 **1个**：T1848语料（实际1848条、16讲）；可读并有逐字摘录。17讲三家笔记/旧工作版只盘点为二手线索，不用于升格；原始视频与其他分P未取得。\n")
    f.write("- 新增**16卡**：T2原文10张（F001–F010），均以entries原样子串和逐帧「」直引连续100%覆盖双重核验；T3待核6张（F011–F016），摘录内逐字命中但不入图。\n")
    f.write("- 引文核验：摘录逐字16/16；T1/T2硬证据10/10；T3升级0/6。逐字、段号、覆盖见`build/flow_plus/quote_check.json`，原话见`build/flow_plus/cards/T1848.jsonl`。\n\n")
    f.write("### 2. 新增节点/边\n\n**新增节点0。新增跨节点明确约束边5条（E05–E09）**，旧E01–E04原样保留；每条`constraint=explicit`、附evidence_id/quote/url/time/scope：\n\n")
    f.write("| 新边 | 约束 | evidence_id | 原话（逐字，省略号只出现在旧卡原文） | 位置 | 适用范围与限制 |\n|---|---|---|---|---|---|\n")
    for e in new_edges:
        f.write(f"| {e['id']} {e['from']}→{e['to']} {e['type']} | {'新增明确约束'} | {e['evidence_id']} | {e['quote']} | [{e['time']}，BV1KJsLekEfA]({e['url']}) | {e['scope']}。{e['note']} |\n")
    f.write("\n- **E05（before，时序先行）**：婚灾专项先看福德宫凶；非所有婚姻事项的无条件第一总则。\n")
    f.write("- **E06（not_required，负向作用域）**：格/权禄已定行业路线，不再借流年另设改行假设；不是取消所有流年。\n")
    f.write("- **E07（overrides，覆盖）**：福德廉破时不必管夫妻宫表面多好；T2硬引止于太阳不见了，后文生离死别不冒作T2已核，条件也窄于“任一福德凶”。\n")
    f.write("- **E08（modifies，作用域修正）**：批流年必做住向加减；原文例为一直住西北→好的加重，不住西北→好的减半、坏的加重。无分数、不外推大限。\n")
    f.write("- **E09（triggers，触发/退出）**：旧P11-F046复核“命上婚姻无问题→不改运；有问题→才改”。新T1848 P11全句作T2旁证并明确场景是阳宅天文地理配；未另立重复卡。方向是**命诊触发/禁止改运**，不是阳宅先于命。\n")
    f.write("- **补强而非新边**：F003“科权禄最大、先看科→科落财帛→专业技术”补强旧E01；F007“先把限搞清”补N20；F009单星独守杀星例外补N20；F002疾厄先取最差宫补N17；F001命宫兼看三方补N04。\n\n")
    f.write("### 3. 升级节点\n\n**0个。** 旧7已确立/24部分确立不变；新增T2仅加强/限定已有动作，没有清掉pending或裁决冲突，不能凭卡数升级。v3核心卡497→506（只追加9张已主挂的T2；F010合法卡不硬挂）。\n\n")
    f.write("### 4. 新增T2节点证据（可复核原文）\n\n")
    for c in cards[:10]:
        f.write(f"- **{c['fid']}｜{c['episode']} {c['time']}｜{'/'.join(c['relation'])}｜{c['title']}**  \n")
        f.write(f"  「{c['quote']}」  \n  {c['statement']}  \n  {c['notes']}\n\n")
    f.write("## 二、新旧差异\n\n")
    f.write("| 维度 | 旧v2 | 新v3 | 说明 |\n|---|---|---|---|\n| 节点/状态 | 31；7已/24部分 | 31；7已/24部分 | 原id/含义保留，无降级/升级/新增 |\n| 边 | 4（E01–E04） | 9（+E05–E09） | 新边均有明确原话；仅1条新增时序before，其余是触发/覆盖/负向/修正约束，不伪装先后 |\n| 核心证据卡 | 497 | 506 | +9张T2主挂；F010留根层；6张T3均未入节点/边 |\n| 旧证据 | 749卡原文件 | 不改旧文件、不重写旧卡 | 去重保留旧卡为主；新源仅cross_ref/补强 |\n| 未定项/冲突 | U01–U05；新冲突无 | U01–U05原样；新冲突0 | 不裁决旧冲突；无新T2与原话直接相反 |\n| 原视频可得性 | T1不可得 | 仍不可得 | 本版最高T2，不因加卡而抬高证据层级 |\n\n")
    f.write("### 去重线索（不产生新卡/重复边）\n\n")
    for x in g["evidence_plus"]["dedupe_crossrefs"]:
        f.write(f"- {x['new_excerpt']} ↔ {', '.join(x['old_refs'])}：{x['reason']}\n")
    f.write("\n## 三、仍未定序次清单\n\n")
    f.write("**没有新增先后证据的节点保持原状，本版不拼“总流程”。** 仍有24个部分确立节点：\n\n"+partial_txt+"。\n\n")
    f.write(f"v3有显式边相连的节点仅{len(incident)}个；以下**{len(no_edge)}个节点仍无任何显式跨节点先后/触发/覆盖边**："+"、".join(f"{n['id']} {name(n)}" for n in no_edge)+"。\n\n")
    f.write("逐节点“缺什么可操作条件”和10个待检索问题见`build/flow_plus/gap_analysis.md`。特别仍未定：\n\n")
    f.write("- 迷津/终身→流年：F010只T2证明“先讲终身”，F013全序仅T3；无独立迷津节点、无硬边。\n- 命宫→对宫→本边三方：F011仅T3；F001只证明命宫必兼三宫，不冒充先看哪一宫的先后。\n- 格已定路线“不看流年”（E06）与常态大限/流年如何交接；红鸾、单化忌、单星独守等例外边界。\n- 阳宅加减只落批流年；对大限是否同样修正、如何量化无原文。\n- 疾厄取最差宫后的分支（两宫同差/多宫同差/如何收束）；四化“先科”与“先看科权禄忌四化”层级；单星独守疑字。\n\n")
    f.write("## 四、U01–U05 与新冲突\n\n")
    for u in g["unresolved"]:
        f.write(f"- **{u['id']} {u['title']}** — {u.get('kind','')}；{u.get('status','')}；原refs={','.join(u.get('node_refs',[])) or '未挂'}。原样保留，不裁决。\n")
    f.write("\n**新冲突：0。** F003先看科是对旧四化先行方向的细化；F004的“不看流年”限格已定行业路线，F008是批流年权重修正，F009是单星独守特例，均未与旧边构成无条件相反。T3六卡不参与冲突裁决，更不升级。\n\n")
    f.write("## 五、仍未取得/不作证据的材料\n\n")
    f.write("- 原始视频/音帧/官方字幕、B站其他分P：不可得/未取得，未回放。\n- san-jia 17集三家笔记与旧工作版：实际存在、仅线索/过程资料，不当倪海厦逐字原文。\n- `nishi-notes/final/最终版` P23以后为占位；仓库research副本有效，但本轮T2只用P03–P21有效镜像。\n- 外部紫微PDF、旧build中间稿、AI/博客解读均不入证。\n")
    f.write("\n## 六、产物\n\n- 图：`build/flow_graph_v3.json`；旧图备份`build/flow_graph_v2.backup.json`。\n- 盘点：`build/flow_plus/gap_analysis.md`、`build/flow_plus/sources_inventory.md`。\n- 卡/核验：`build/flow_plus/cards/T1848.jsonl`、`build/flow_plus/quote_check.json`。\n- 合并：`build/flow_plus/merge_report.md`。\n- 未动`SKILL.md`、`00-批命流程.md`与旧图。\n")

print(json.dumps({"schema":g["schema_version"],"nodes":len(g["nodes"]),"edges":len(g["edges"]),"core_cards":sum(len(n.get("evidence",[])) for n in g["nodes"]),"partial":len(partial),"no_edge":len(no_edge),"old_sha":old_hash,"v3_sha":sha(V3)},ensure_ascii=False))
