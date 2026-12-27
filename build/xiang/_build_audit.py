"""Generate the D-layer source audit from the frozen library and selected atoms.
Raw-kind screening is reproducible, not a claim of manual gold classification of every card.
"""
import glob
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
meta = json.loads((ROOT/'build'/'refs_meta.json').read_text(encoding='utf-8'))
mcards = {c['atom']:c for c in meta['cards']}
raw = {}
for p in sorted(glob.glob(str(ROOT/'build'/'atoms'/'P*.jsonl'))):
    for line in Path(p).read_text(encoding='utf-8').splitlines():
        if line.strip():
            c=json.loads(line); raw[c['id']]=c
assert set(raw)==set(mcards) and len(raw)==2220
v3=json.loads((ROOT/'build'/'flow_graph_v3_final.json').read_text(encoding='utf-8'))
atoms=[json.loads(x) for x in (HERE/'xiang_atoms.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
book=json.loads((HERE/'xiang_rules.json').read_text(encoding='utf-8'))
rules=book['rules']; main=[r for r in rules if r.get('rule_class')=='grounded_rule']; hyp=[r for r in rules if r['level']=='L3']
vols=meta['volumes']; vols_order=sorted(vols, key=int)
KINDS=['规则','条件规则','案例','口诀','禁忌','反例','定义','背景','步骤','待核']
CARRIER={'规则','条件规则','案例','口诀','禁忌','反例'}
# Atoms are joined through their actual source_cards; one L3 anchor may cite cards from two volumes.
atom_by_vol=defaultdict(Counter); unique_cards_by_vol=defaultdict(set)
for a in atoms:
    for cid in a['source_cards']:
        if cid in mcards:
            v=mcards[cid]['volume']; atom_by_vol[v][a['level']]+=1; unique_cards_by_vol[v].add(cid)
main_atoms=defaultdict(Counter)
atom_ids={a['id']:a for a in atoms}
# Rules carry source card ids; join them to volume for selected operational coverage.
rules_by_vol=defaultdict(set)
for r in main:
    for cid in r['source_cards']:
        if cid in mcards: rules_by_vol[mcards[cid]['volume']].add(cid)
by_vol=defaultdict(list)
for cid,c in raw.items(): by_vol[mcards[cid]['volume']].append(c)
lines=['# D 取象层 · 现有取象资产审计（source_audit）','',
'> 根：`D:\\QoderWorkspace\\ziwei-mingpan\\skill-build\\tianji-ziwei`。审计对象是冻结的 01–10 册卡库、v3_final 与本次新增候选层；不改原文卡、节点、状态与 scope。',
'',
'## 1. 口径：什么才算“可落到具体象”','',
'- **原始卡总量**：`build/atoms/P01…P48.jsonl` 解出 **2220** 张，卡号与 `build/refs_meta.json.cards` **2220/2220** 一一对应；其中 `[原文]` **2027** 张、`[综合编排]` **193** 张。这是原库口径，不等同 D 层已收编数量。',
'- **候选载体（程式筛查）**：原始 `kind ∈ {规则, 条件规则, 案例, 口诀, 禁忌, 反例}` 的卡，可能有本体或吉凶断语；定义/背景可能解释术语或语境，步骤偏方法，待核不作定论。此列是可复算的**候选筛查**，不是逐卡人工金标，更不是全都已入原子库。',
'- **本层实收**：只把有明确落点、可回指原句的卡摘为原子；主规则只取原文定论（或原文明示约束）的 124 条实据原子。宁少勿滥，不把候选数冒充已收编数。',
'',
'## 2. 分册资产总表','',
'|册|主题|全卡|原文卡|候选载体|定论|待核|推断|本例|条件限定|本轮规则引用卡|L1/L2原子卡次|L3锚点卡次|',
'|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for v in vols_order:
    xs=by_vol[v]; cert=Counter(x['certainty'] for x in xs); scope=Counter(x['scope'] for x in xs); kinds=Counter(x['kind'] for x in xs)
    carrier=sum(kinds[k] for k in CARRIER)
    ac=atom_by_vol[v]
    lines.append(f'|{v}|{vols[v]["name"]}|{len(xs)}|{sum(c["label"]=="[原文]" for c in mcards.values() if c["volume"]==v)}|{carrier}|{cert["定论"]}|{cert["待核"]}|{cert["推断"]}|{scope["本例"]}|{scope["条件限定"]}|{len(rules_by_vol[v])}|{ac["L1"]+ac["L2"]}|{ac["L3"]}|')
lines += ['',
'**读表**：`本轮规则引用卡` 是 63 条可执行规则去重后的原始卡数（跨册卡会各册各计一次）；`L1/L2原子卡次` 与 `L3锚点卡次` 是原子来源卡出现次数，L3 多锚点故卡次可大于原子数。另 `T1848-F008` 是 v3 补充 T2 证据卡，不在 2220 张 P 卡里，供 R61/E08 使用。',
'',
'## 3. 原始卡的类型与边界标记','',
'### 3.1 全库 kind 分布','',
'|kind|'+'|'.join(KINDS)+'|','|---|'+'---|'*len(KINDS)]
allk=Counter(c['kind'] for c in raw.values())
lines.append('|卡数|'+'|'.join(str(allk[k]) for k in KINDS)+'|')
lines += ['', '### 3.2 哪些不是可直接断定的象','',
 f'- **待核**：原始 certainty=待核 **{sum(c["certainty"]=="待核" for c in raw.values())}** 张；`refs_meta.has_pending_note=true` 的卡 **{sum(c["has_pending_note"] for c in mcards.values())}** 张（两者统计口径不同，不能相加）。v3_final 保留 U01–U05 共 **{len(v3["unresolved"])}** 项未决：'+'；'.join(f'{u["id"]} {u["title"]}' for u in v3['unresolved'])+'。',
 f'- **推断**：原始 certainty=推断 **{sum(c["certainty"]=="推断" for c in raw.values())}** 张，保持推断，不升为原文定论。',
 f'- **本例**：原始 scope=本例 **{sum(c["scope"]=="本例" for c in raw.values())}** 张，仅作命例类证；本层原子只保留 scope=本例 **{sum(a["scope"]=="本例" for a in atoms)}** 条，规则禁止将其升为通则。',
 f'- **条件限定**：原始 scope=条件限定 **{sum(c["scope"]=="条件限定" for c in raw.values())}** 张；本层原子中条件限定 **{sum(a["scope"]=="条件限定" for a in atoms)}** 条（含按原文明示作用域改写的忠实 scope；不修改原卡）。',
 f'- **冲突标记**：原始卡 `conflict` 非空 **{sum(bool(str(c.get("conflict","")).strip()) for c in raw.values())}** 张；本轮不裁决，冲突与待核原样留在源头。',
 '- **反例/禁忌**：原始 kind=反例 16、禁忌 31；本层把明确反例收为规则 R04、R20、R53、R54（各有 condition 与 counterexample），误用禁止另见每条规则 `counterexample` 与 `stop`。','',
'## 4. 哪些是单点直象、哪些是原文组合','',
'本层用 **原子层级**记账：L1 是一卡明示的单点/条件象；L2 是一卡或同源卡明示的两因素以上叠加、修饰、覆盖、冲照、加减、触发、应期或命相同参；L3 才是本层的同构推导，绝不混入 L1/L2。','',
'### 4.1 原子层级与域覆盖','',
'|域|L1直断|L2原文组合|L3类推|小计|','|---|---:|---:|---:|---:|']
for dom in sorted({a['domain'] for a in atoms}, key=lambda d:-sum(a['domain']==d for a in atoms)):
    cs=Counter(a['level'] for a in atoms if a['domain']==dom)
    lines.append(f'|{dom}|{cs["L1"]}|{cs["L2"]}|{cs["L3"]}|{sum(cs.values())}|')
lines += [f'|**合计**|**{sum(a["level"]=="L1" for a in atoms)}**|**{sum(a["level"]=="L2" for a in atoms)}**|**{sum(a["level"]=="L3" for a in atoms)}**|**{len(atoms)}**|','',
'### 4.2 已入规则的合成方式（可执行 63 条，L3 候补另计 16 条）','',
'|mode|规则数|','|---|---:|']
for m,n in Counter(r['mode'] for r in main).most_common(): lines.append(f'|{m}|{n}|')
lines += ['|**合计**|**63**|','',
'**合成后的“事件义”例子**：R11 机月同梁格→公家/学校固定薪；R16 兄弟铃星＋对宫化忌冲→是非祸合；R30/R31 大限化忌背景上的红鸾忌→不可只报喜、须过忌；R48 科甲星引动＋实际考试事件→金榜应期，缺考试条件即停；R58/R59 命盘定位化科/禄方＋书桌/商桌朝向→阳宅用事；R61 E08 批流年＋实际住向→方向性加减；R62 E09 命婚无问题退出改运，有问题才配阳宅。**这些都是原文条件句或同源组合；同源归纳处不冒充原话，逐条附源卡与引文。**','',
'## 5. 特殊资产：反例、待核、本例、不可外推','',
'- **反例/误用刹车**：R04 天府温和≠好人；R20「克」是关心过度而非感情不好；R53 未言先笑的原书负面断语只限传统相法语境，禁止对现实真人贴标签；R54 已病靠医学，不用命理/地理替代；另 R48 无考不套金榜、R60 禄忌/科忌取舍只提示须舍一项而不替人选、R63 仅规定观察范围。',
'- **显式覆盖只有三处**：R13 化禄逢化忌限定 R07；R30/R31 红鸾逢忌限定 R26。其余不同轴并报，未给数值权重。此三处均有原文条件语；不是自创优先分。',
'- **待核不进主规则**：U01–U05 并列不裁；任何 raw certainty≠定论 的卡均未提升为可执行规则依据。E08 属原文明示加减，原样标作用域批流年，不外推大限。',
'- **本例只作类证**：本层 16 条 L3 明确列出原文锚点、相同点、不可移条件与 `cannot_extend`；命例不能生成真人命盘或宿命保证。','',
'## 6. 缺口清单（不以常识补齐）','',
'|缺口|本层证据|处置|','|---|---|---|',
'|加减与优先级的量化|原文仅给方向性加减（R61）和三处条件覆盖；没有数值权重表|`numeric_weight=null`，冲突多轴并报；不造分数|',
'|宫职兼看的普适规则稀疏|可执行仅 R24「婚姻兼看福德」、R63「命限看三方四正」属范围原则|只按原文个别触发，不扩成所有宫位自动兼看|',
'|对宫/三方专门规则偏少|mode=对宫冲照 2、三方四正会照 2；多为四化落宫或同宫组合|不借他派补会照星表；要更多须回原卡逐条回查|',
'|手相掌纹与气色|本层规则主要是形神/面相、命相同参与阳宅；未形成掌纹/气色独立规则|原 K 线有相法材料不等于本层已覆盖；后续从原卡回查再立规则|',
'|阴宅祖脉|可执行阳宅配命规则 5 条，未对阴宅祖脉形成独立规则|只保留原书语境，不把阳宅规则平移为阴宅规则|',
'|疾厄病位与事件确定性|疾厄可执行 4 条；明确已病靠医学、眼目床位类推只作保养假设|只给取象/就诊话题，不诊断、不预测失明或生死日期|',
'|独立盲测|题库与黄金卷已分离；本次无独立答题者|盲测准确率=未测；不得宣称“达到作者七成”|','',
'## 7. 审计结论','',
f'- 原始卡 2220 张（原文 2027）；D 层实收 **{len(atoms)}** 原子：L1 **{sum(a["level"]=="L1" for a in atoms)}**、L2 **{sum(a["level"]=="L2" for a in atoms)}**、L3 **{sum(a["level"]=="L3" for a in atoms)}**；覆盖 **{len({a["domain"] for a in atoms})}** 个主题域（≥8）。',
f'- 规则可执行 **{len(main)}** 条（L1 {sum(r["level"]=="L1" for r in main)}、L2 {sum(r["level"]=="L2" for r in main)}）；L3 假设 **{len(hyp)}** 条独立、`executable:false`、禁止覆盖主规则。',
'- 缺口如实列于 §6；没有把原始候选卡数、L3 类推数或题库数量计入“已确定的主结论”。本层仍是候选，待独立盲测。']
(HERE/'source_audit.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(HERE/'source_audit.json').write_text(json.dumps({'schema':'tianji-ziwei-source-audit/1.0','raw_total':len(raw),'raw_original':sum(c['label']=='[原文]' for c in mcards.values()),'raw_kinds':dict(allk),'d_atoms':len(atoms),'d_rules_main':len(main),'d_rules_hyp':len(hyp),'by_volume':{v:{'total':len(by_vol[v]),'carrier_candidates':sum(Counter(x['kind'] for x in by_vol[v])[k] for k in CARRIER)} for v in vols_order}},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'raw':len(raw),'atoms':len(atoms),'main_rules':len(main),'hyp':len(hyp),'by_vol_total':{v:len(by_vol[v]) for v in vols_order},'by_vol_carriers':{v:sum(x['kind'] in CARRIER for x in by_vol[v]) for v in vols_order}},ensure_ascii=False))
