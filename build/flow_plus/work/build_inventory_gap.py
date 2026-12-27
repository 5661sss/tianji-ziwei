import json, io, os, re, glob, collections, hashlib
from pathlib import Path

ROOT = Path(r"D:\QoderWorkspace\ziwei-mingpan")
OUT = ROOT / "skill-build" / "tianji-ziwei"
PLUS = OUT / "build" / "flow_plus"
DOCS = ROOT / "data" / "third_party" / "nishi-repo" / "ziwei-doushu-main" / "docs" / "tianji-ziwei"
REPO = ROOT / "data" / "third_party" / "nishi-repo" / "ziwei-doushu-main" / "research"
NOTES_MIRROR = ROOT / "data" / "third_party" / "nishi-notes" / "final" / "最终版"
URL = "https://www.bilibili.com/video/BV1KJsLekEfA"
NOW = "2026-12-26"

g = json.load(io.open(OUT / "build" / "flow_graph.json", encoding="utf-8"))
rows = [json.loads(l) for l in io.open(DOCS / "entries.jsonl", encoding="utf-8") if l.strip()]
pc = collections.Counter(r["part"] for r in rows)

episode_rows = []
for part in range(1, 50, 2):
    fp = REPO / "nishi-video-reading-final" / "最终版" / f"P{part:02d}.md"
    if not fp.exists():
        continue
    text = io.open(fp, encoding="utf-8").read().splitlines()
    br = [l for l in text if l.startswith('| <a name="b')]
    bs = sorted({int(re.search(r"b(\d+)-", l).group(1)) for l in br if re.search(r"b(\d+)-", l)})
    mirror = NOTES_MIRROR / f"P{part:02d}.md"
    same = mirror.exists() and hashlib.sha256(mirror.read_bytes()).hexdigest() == hashlib.sha256(fp.read_bytes()).hexdigest()
    episode_rows.append({
        "source_id": f"NFRAME-P{part:02d}", "title": f"《天纪》逐帧笔记 P{part:02d}", "path": str(fp),
        "type": "一手逐帧笔记（直引/叠图/指认均分层）", "coverage": f"P{part:02d}（单讲）",
        "direct_check": "可读。可核对「」逐字直引；仅T2上限，不可替代原始音视频/官方字幕",
        "acquired": NOW, "notes": f"{len(br)}条有名字段行、b{bs[0]:02d}–b{bs[-1]:02d}、{fp.stat().st_size}字节；本地镜像{'逐字节一致' if same else '占位或不同，不用于该讲核验'}。",
    })

inv = []
inv.append(("T1848", "《天纪·紫微斗数》按主题整理的1848条原话摘录（entries.jsonl）", str(DOCS / "entries.jsonl"),
            "整理者原话摘录（二手文本；有集号/片内时间码；非官方字幕/非音视频）",
            "、".join(f"P{p:02d}({n})" for p, n in sorted(pc.items())), f"可读；实际{len(rows)}条。可在摘录文本内逐字核对；因未独立回放原始声音/官方字幕，单凭本件只列T3，不直接升格T1",
            NOW, "bvid均为BV1KJsLekEfA；part分段如上；9个book主题；键为book,h2,h3,quote,section,t_hms,note,bvid,part。原目录无quotes.jsonl，不虚构该文件。"))
inv.append(("T1848-ADR", "同仓库裁决/勘误后的摘录旁证", str(DOCS / "勘误.md"),
            "整理者勘误说明（二手）", "跨讲", f"可读；注明“命官→命宫”等已裁决修正；只用于理解摘录，不另作原话",
            NOW, "与entries同条note互证；不能替代音视频。"))
for er in episode_rows:
    inv.append((er["source_id"], er["title"], er["path"], er["type"], er["coverage"], er["direct_check"], er["acquired"], er["notes"]))
inv.append(("SANJIA", "nishi-video-reading-sanjia：17集三家独立笔记与全集对照", str(REPO / "nishi-video-reading-sanjia"),
            "二手独立笔记（三家模型/读手）+对照；仅线索", "17讲：除P01/P03/P05/P07/P09/P11/P13/P15/P17/P19/P21/P23/P25/P27/P29/P37/P48外无其他分P",
            "可读；本轮只实际盘点目录与数量，未把三家概述当终审证据，也未用其升格任何卡", NOW,
            "实际存在：根README/LICENSE，对照17份、康奈尔笔记52份（含索引/变体，非52个新讲次）；即使三家一致也不等于倪海厦逐字原话。"))
inv.append(("WORK-NFRAME", "nishi-video-reading（旧工作版）摘要、康奈尔笔记、提示词、叠图脚本", str(REPO / "nishi-video-reading"),
            "工作过程笔记/二手派生品", "17个P号有summary/旧笔记；另含脚本与提示词", "可读；仅用于溯源工作流程，未作为终审原话",
            NOW, "与final版可能重复/被修订；本轮不拿旧版概述补硬证据。"))
inv.append(("BILI-VIDEO", "B站合辑 BV1KJsLekEfA（其他分P、原声/字幕/画面）", URL, "视频口述/可能的官方或UP字幕（未取得）",
            f"条目仅记16个part；无P01条目，其他分P未盘点", "不可直接核对：本轮未访问、未下载、未回放；没有本地媒体/字幕可核",
            NOW, "不把entries里的bvid/t_hms改写成已看过的视频事实；url仅规范合辑地址，不造分P专属链接。"))
inv.append(("LOCAL-MEDIA", "本机其他《天纪》音视频、字幕、逐字稿", r"D:\QoderWorkspace\ziwei-mingpan（工作区内盘点）", "本地候选文件",
            "工作区扫描未发现独立《天纪》音视频/字幕/逐字稿", "不可得/未取得；不能把二手PDF或旧build中间稿当一手语料", NOW,
            "扫描命中仅旧build产物与《2027-2029年细推_紫微斗数全书口径.pdf》（外部紫微资料，非《天纪》作者原文，本轮未用、不混入）。未宣称全盘无其他文件。"))
inv.append(("USER-EXTRA", "用户本轮另行提供的《天纪》资料", "当前会话无附件/追加路径", "用户提供候选", "无", "本轮未取得", NOW, "如后续提供，另立source_id再核。"))

with io.open(PLUS / "sources_inventory.md", "w", encoding="utf-8") as f:
    f.write("# 《天纪》流程证据补全 · 语料盘点\n\n")
    f.write("> 盘点时间：2026-12-26。只记录实际看见的目录、文件、行数和字段；未回放的视频不写成已听录。\n\n")
    f.write("| source_id | 标题/集号 | 路径或URL | 类型 | 覆盖讲次 | 是否可直接核对原话 | 获取时间 | 备注 |\n")
    f.write("|---|---|---|---|---|---|---|---|\n")
    for x in inv:
        f.write("| " + " | ".join(str(v).replace("|", "\\|").replace("\n", " ") for v in x) + " |\n")
    f.write("\n## 取证等级口径（本环境可达到的上限）\n\n")
    f.write("- **T1 未取得**：无本机原视频、音轨、官方字幕或可回放定位；不把文字整理件冒充T1。\n")
    f.write("- **T2**：`NFRAME-Pxx` 的逐帧笔记保留原口述直引，且新卡quote经规范化后由同一有名字段里的直引片段按序连续100%覆盖；可用于明确边，但不称声学逐字。\n")
    f.write("- **T3**：`T1848` 摘录在全条中逐字命中，但逐帧直引只覆盖部分；仅作检索线索/待核。三家笔记与旧工作版不参与终审升格。\n")
    f.write("- **时间说明**：卡片的 `time` 是有名逐帧段定位范围（可宽于一句），不是假造的逐字起止。`entries.jsonl.t_hms` 的起点另保留在脚本核对记录；未另估句末时间。\n")
    f.write("\n## 实际覆盖提醒\n\n")
    f.write(f"- T1848 实际 **{len(rows)}条、16个讲次**（非17）：" + "、".join(f"P{p:02d}={n}" for p, n in sorted(pc.items())) + "。\n")
    f.write("- 逐帧final有17个有效讲次：P01、P03—P29奇数、P37、P48；T1848没有P01摘录，故新卡无P01。\n")
    f.write("- `nishi-notes/final/最终版` 镜像的P23/P25/P27/P29/P37/P48是278字节占位；同仓库 `research/nishi-video-reading-final/最终版` 六份为有效正文。本轮T2核验仅用工作副本P03–P21，均有有效正文且与仓库对应文件逐字节一致。\n")
    f.write("- 盘点到的是整理文本层；原始视频/字幕“不可得/未取得”，不是“看过但没用”。\n")

# ---------- gap analysis ----------
GAP = {
"N01":"心法/总体观已足；性质是总纲，不强求先后出口。",
"N02":"排盘与定盘事项仍并列；缺何时校验时辰、闰月/子时如何触发及定盘完成标志。",
"N03":"斗君、流月等是延展工具并列；缺何时启动、与主盘/流年何者先行的明示。",
"N04":"有“先画三方四正”的节点内动作，但缺跨节点出口；先看对宫还是先列三方仅线索，未定操作次序。",
"N05":"已确立的是星性/形性识别，不等于批命次序；无明示进入/退出边。",
"N06":"星曜主辅、庙旺、吉星会照并列；何者先认、四化如何改优先级及U03未决。",
"N07":"有“先定格/只取总格与特殊例外”的节点内动作；与原局、大限、流年怎样交接未定。",
"N08":"仅“先看四化→因科看财”一条出边；科权禄忌之间全看还是先科、各宫化忌何时触发皆未定。",
"N09":"已确立性质，但尚未形成完整操作出口；与夫妻宫的优先、覆盖、例外条件仍散见，不能从主题排序外推。",
"N10":"已有入边“因科看财”；财帛吉凶怎样触发下一步、与其他宫并列时谁优先未明。",
"N11":"官禄事业判断大量并列；与命宫兼看、格局/财帛断事业时谁先，缺稳定边。",
"N12":"迁移作为命宫三方之一有兼看依据；迁移自身何时成为主断对象、与对宫哪些条件先决未明。",
"N13":"证据多但多为断语；婚姻与福德优先级未入旧边，何时转N27改运的条件未明。",
"N14":"子女宫断法并列；缺何时单断、何时借对宫/三方、与夫妻/福德先后依据。",
"N15":"与父母缘分、相貌等并列；何时先相后命、哪些仅条件特例未定。",
"N16":"兄弟宫吉凶/助力并列；与命/财/官兼看及触发顺序未明。",
"N17":"仅“先相→命上/运上有灾再断疾厄”的入边；进入后如何取最差宫、两宫同差分支、何时停止未定。",
"N18":"仆役/交友吉凶并列；缺何时借三方、与命宫/财官配合的优先依据。",
"N19":"仅1张核心卡，另有推断/待核；田宅主题最薄，缺稳定触发与收束条件。",
"N20":"已有大限→小流年主辅边；但异常大限、单星独守、前十年无大运与U02/U04未清，何者覆盖常态未定。",
"N21":"仅一条入边“大限为主”；流年吉凶何时可直接断、何时须回看大限、红鸾/化忌等例外如何覆盖未定。",
"N22":"寿限/应期与灾厄有多主题并列，缺独立触发、终止条件及与N20/21交接；冲突待核。",
"N23":"已有相→疾厄条件出边；相法形神先后、哪些相征才进入疾厄未形成完整条件链。",
"N24":"行运/调动等触发点并列；从哪些信号进入、与流年/大限谁先未明。",
"N25":"阳宅作用域大，但缺触发/不改条件、住向加减怎样改变流年/大限权重及退出门槛。",
"N26":"已确立阴宅原则/作用域；没有可操作的先后或何时需转处理，属边界性原则节点。",
"N27":"有择对象前先改心性的条件出边；命上有问题才改运的触发未入旧边，U01舍科取舍仍并列。",
"N28":"已确立措辞戒律/禁止否定；本来不是步骤节点，无需强连，但禁语覆盖边界未穷尽。",
"N29":"安床/择日/分金等操作要点并列；缺何时必须做、哪些条件根本不用看、完成条件。",
"N30":"识人/用人规则并列；缺与批命主流程的进入条件和输出怎样回写命盘。",
"N31":"已确立六亲通法；多为并列通则，缺各宫不一致时何者优先及终止条件。",
}
assert set(GAP)=={n["id"] for n in g["nodes"]}
with io.open(PLUS / "gap_analysis.md", "w", encoding="utf-8") as f:
    f.write("# 基线盘点与缺口清单（flow_graph v2，31节点/4边）\n\n")
    f.write(f"- 基线文件：`{OUT / 'build' / 'flow_graph.json'}`，schema `{g['schema_version']}`。\n")
    f.write(f"- 节点 **31**：已确立 **7**、部分确立 **24**；边 **4**（E01–E04）。\n")
    f.write("- 原流程卡/资格统计只作现状记录：749卡；545核心/待核等资格卡中，图内节点列核心证据497条、待核旁证40条，另有推断引用5、冲突待核1、仅案例172、仅假设30、仅学格教学4未混入核心证据。\n")
    f.write("- 本表只列旧图；新增卡和v3边另见merge_report。未按31个标题反推顺序。\n\n")
    f.write("## 已有4条边\n\n| 边 | 起点→终点 | 类型/order | scope | 证据 | quote要点 |\n|---|---|---|---|---|---|\n")
    for e in g["edges"]:
        f.write(f"| {e['id']} | {e['from']}→{e['to']} | {e['type']} / {e['order']} | {e['scope']} | {', '.join(e.get('evidence',[]))} | {e['quote']} |\n")
    f.write("\n## N01–N31 状态、旧证据卡与可操作缺口\n\n")
    f.write("| 节点 | 名称/范围 | 状态 | 旧图核心证据卡（全部） | 旧边进出 | 待核/推断等旁证 | 缺什么可操作条件 |\n|---|---|---|---|---|---|---|\n")
    for n in g["nodes"]:
        inc = [e["id"]+"入" for e in g["edges"] if e["to"]==n["id"]] + [e["id"]+"出" for e in g["edges"] if e["from"]==n["id"]]
        misc=[]
        for k in ("pending_evidence","inference_reference","conflict_pending","hypothesis_only","teaching_only"):
            v=n.get(k)
            if isinstance(v,list) and v: misc.append(f"{k}={','.join(v)}")
            elif isinstance(v,str) and v: misc.append(f"{k}={v}")
        card_s = "、".join(n.get("evidence",[])) or "—"
        name = n.get("name") or n.get("title") or n.get("label") or n.get("id")
        f.write(f"| {n['id']} | {name} | {n['status']} | {card_s} | {'、'.join(inc) or '—'} | {'；'.join(misc) or '—'} | {GAP[n['id']]} |\n")
    f.write("\n## 主题层面：部分确立、并列或未定\n\n")
    f.write("- **24个部分确立**：除N01/N05/N09/N26/N28/N31之外全部。已确立也不等于顺序已定；例如N05/N26/N31无跨节点边。\n")
    f.write("- **未定项 U01–U05**：\n\n")
    for u in g["unresolved"]:
        f.write(f"  - **{u['id']} {u['title']}**（{u.get('kind','')}；{u.get('status','')}；refs={','.join(u.get('node_refs',[])) or '未挂节点'}）。\n")
    f.write("\n  > 旧图unresolved记录本身只有标题、类别、状态、节点引用，没有更细的双说原文；本报告不补造其内容，完整双说仍应回查原卡。\n")
    f.write("\n## 下一步最值得补证据的10个检索问题\n\n")
    qs=[
      "1. **批命两阶段**：原文是否明确“先讲迷津/终身注意事项，再批流年”？逐字稿能否核出“第一部分/第二部分”的连接及适用范围，还是仅学格排程？",
      "2. **命宫→对宫→本边三方**：是否确有一句要求先看命宫对宫、再看本边财帛官禄迁移？是否只是画三方四正的几何顺序，还是批断优先级？",
      "3. **婚姻夫妻与福德**：“光看夫妻宫大错、一定要看福德”是否适用于所有论婚姻还是限女命/光论宫？福德廉破覆盖夫妻吉象时，是改断生离死别、只加风险，还是仍需太阳等条件？",
      "4. **格与流年/大限**：已由格和权禄确定事业路线时“不要看他流年”，与“大限为主、小流年为辅”边界何在？是仅不问改行假设，还是可跳过年限断应期？",
      "5. **大限主、小流年辅的例外**：有无原话列出何时反过来以流年事件为主（如红鸾入福德、单化忌、单星独守）？各例外是覆盖常态还是仅专项断法？",
      "6. **婚姻何时改运**：“命上婚姻有问题才需要改”是仅阳宅改婚姻还是所有化解？先诊命/限、再改运、再回验的先后及“没问题不改”的退出条件有无原文？",
      "7. **阳宅住向如何加减流年**：住西北/不住西北对吉凶“加重/减半/加重”的原文是否只限批流年、是否同样适用于大限？是否还有其他住向可操作规则而非外部风水推断？",
      "8. **疾厄先找最差宫**：原文对“最差”的比较标准、两宫都差时一起病、取到最差后宫职/星曜后怎样收束，是否有后续步骤原话？",
      "9. **四化优先级**：“先看科权禄忌四化”与“科权禄最大、先看科”是同一动作里先看科再权禄忌、还是两个层级？化忌何时插入、四化落宫与宫职何者先？",
      "10. **杀星单守大限的例外与命限边界**：羊陀火铃空劫单星独守且无吉，何时“不必管未来十年/不看对宫”，为何要先把限搞清又有“大限前十年”说法？能否原声回查疑字并与U02/U04并列而不裁决？",
    ]
    f.write("\n".join(qs)+"\n")
    f.write("\n## 本轮检索所得线索（尚非终审结论）\n\n")
    f.write("- 第一手逐帧笔记直引与T1848摘录交叉，能对10段形成T2；另6段只到T3线索。哪些升级为边、哪些仍不进图，见`merge_report.md`与`quote_check.json`。\n")
print("inventory rows",len(inv),"nodes",len(g["nodes"]),"edges",len(g["edges"]),"unresolved",len(g["unresolved"]))
