"""Deterministic self-check for the D-layer artifacts and evaluation split.

This is NOT a blind-answer benchmark: it verifies provenance, schema, class boundaries,
thematic coverage, and that every gold label resolves to the intended rule. It does not
pretend that a model answered the 30 questions. Run: python build/xiang/xiang_eval_check.py
"""
import glob
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
checks = []
def check(name, ok, detail):
    checks.append({'name': name, 'passed': bool(ok), 'detail': detail})
    if not ok:
        raise AssertionError(name + ': ' + str(detail))

def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]

raw = {}
for p in sorted(glob.glob(str(ROOT/'build'/'atoms'/'P*.jsonl'))):
    for c in read_jsonl(p):
        raw[c['id']] = c
v3 = json.loads((ROOT/'build'/'flow_graph_v3_final.json').read_text(encoding='utf-8'))
extra = {c['fid']: c for c in v3['evidence_plus']['new_cards']}
def source(cid):
    return raw.get(cid) or extra.get(cid)

atoms = read_jsonl(HERE/'xiang_atoms.jsonl')
book = json.loads((HERE/'xiang_rules.json').read_text(encoding='utf-8'))
rules = book['rules']; byid = {r['id']: r for r in rules}
main = [r for r in rules if r.get('rule_class') == 'grounded_rule']
hyp = [r for r in rules if r.get('rule_class') == 'analogy_hypothesis']

levels = Counter(a['level'] for a in atoms)
domains = Counter(a['domain'] for a in atoms)
check('atoms-total', len(atoms) >= 120 and len({a['id'] for a in atoms}) == len(atoms), f'{len(atoms)} 原子，唯一 {len({a["id"] for a in atoms})}')
check('atoms-linear-roles', levels['L1'] >= 1 and levels['L2'] >= 1 and levels['L3'] >= 1 and levels['L1'] + levels['L2'] >= 25, dict(levels))
check('atoms-domains', len(domains) >= 8, dict(domains))
unresolved_atoms = []
quote_mismatch = []
for a in atoms:
    for cid, q in zip(a['source_cards'], a['source_quotes']):
        c = source(cid)
        if c is None:
            unresolved_atoms.append((a['id'], cid))
        elif c.get('quote') != q:
            quote_mismatch.append((a['id'], cid))
check('atoms-source-cards-resolve', not unresolved_atoms, f'{len(atoms)} 原子；未解析引用 {unresolved_atoms}')
check('atoms-quotes-exact', not quote_mismatch, f'引文逐字相等；失配 {quote_mismatch}')

check('rules-count', len(main) >= 40 and len(main) == book['executable_count'] and len(hyp) == book['hypothesis_count'], f'可执行 {len(main)}；L3 类推 {len(hyp)}')
check('rules-level-split', sum(r['level'] == 'L1' for r in main) >= 8 and sum(r['level'] == 'L2' for r in main) >= 8 and all(r['level'] == 'L3' for r in hyp), dict(Counter(r['level'] for r in main)))
req_keys = {'id','name','mode','when','inputs','formula','priority','override','output','source_cards','level','stop','counterexample'}
missing_keys = [(r['id'], sorted(req_keys - set(r))) for r in main if not req_keys <= set(r)]
check('rules-required-fields', not missing_keys, f'{len(main)} 条均有 {len(req_keys)} 个必填字段；缺 {missing_keys}')
modes = sorted({r['mode'] for r in main + hyp})
required_modes = ['本象＋庙旺修饰','同宫叠加','吉煞制化','三方四正会照','对宫冲照','四化落宫与冲照','优先级/覆盖','加减修正','应期触发','命相同参','阳宅配命合参','案例同构类推','反例排除']
check('rules-mode-coverage', all(m in modes for m in required_modes), modes)
check('rules-no-fabricated-numeric-priority', all(r['override'].get('numeric_weight') is None for r in rules), '所有规则 numeric_weight=null；未评分、未定数值先后')
check('rules-explicit-overrides-only', {(r['id'], tuple(r['override']['overrides'])) for r in main if r['override']['overrides']} == {('R13',('R07',)),('R30',('R26',)),('R31',('R26',))}, [(r['id'],r['override']['overrides']) for r in main if r['override']['overrides']])
check('rules-overrides-valid', all(all(o in byid for o in r['override']['overrides']) for r in rules), '显式覆盖目标均存在')
check('rules-L3-never-overrides', all(r['level'] == 'L3' and r['executable'] is False and r['override']['overrides'] == [] and '不适用' in r['priority'] for r in hyp), f'{len(hyp)} 条全为不可执行候补；禁止覆盖')
check('rules-no-L3-in-main', all(r['level'] in ('L1','L2') and r['rule_class'] == 'grounded_rule' for r in main), '主规则池不含 L3')
check('rules-counterexamples-present', all(bool(r['counterexample'].strip()) and bool(r['stop'].strip()) for r in rules), '每条有 counterexample 与 stop')
check('rules-no-fictional-citations', all(source(cid) is not None for r in main for cid in r['source_cards']), '主规则所有卡号在原始原子或冻结 v3 补充证据中存在')

# 60+ rule-level traceable references.
refs = [cid for r in main for cid in r['source_cards']]
resolved = sum(source(cid) is not None for cid in refs)
check('rules-traceability', refs and resolved == len(refs), f'{resolved}/{len(refs)} 规则卡号解析')
# Every main rule copies the quote from its source atom.
atom_by_card = {}
for a in atoms:
    for cid in a['source_cards']:
        atom_by_card.setdefault(cid, set()).add(a['id'])
bad_quote = [r['id'] for r in main if not all(any(cid in a['source_cards'] and q in a['source_quotes'] for a in atoms) for cid, q in zip(r['source_cards'], r['source_quotes']))]
check('rules-quotes-in-atoms', not bad_quote, f'规则引文均有原子引文支撑；异常 {bad_quote}')
check('rules-only-original-grounded', all(r['evidence']['raw_label'] in ('[原文]', '[原文·显式约束]') for r in main), Counter(r['evidence']['raw_label'] for r in main))
alignment = book['constraint_alignment']
check('constraints-verbatim-E01-E09', alignment['edges_verbatim'] == [e for e in v3['edges'] if e['id'] in {f'E{i:02d}' for i in range(1,10)}] and set(alignment['edge_rule_refs']) == {f'E{i:02d}' for i in range(1,10)}, [(e['id'], e['type'], e['scope']) for e in alignment['edges_verbatim']])
check('constraint-refs-valid', all(rid in byid and byid[rid]['level'] in ('L1','L2') for refs in alignment['edge_rule_refs'].values() for rid in refs), alignment['edge_rule_refs'])

cases = read_jsonl(HERE/'xiang_eval_cases.jsonl')
gold = read_jsonl(HERE/'xiang_eval_gold.jsonl')
buckets = Counter(g['bucket'] for g in gold)
check('cases-count', len(cases) == len(gold) == 30 and len({c['id'] for c in cases}) == 30, f'{len(cases)} 题 / {len(gold)} 份答案')
check('cases-distribution', buckets == {'L1':8,'L2':12,'L3':6,'negative':4}, dict(buckets))
check('cases-answer-separation', all(set(c) == {'id','question','observed'} for c in cases) and all(g.get('case_id') for g in gold) and [c['id'] for c in cases] == [g['case_id'] for g in gold], '题面只有 id/question/observed，无规则号、层级、答案、禁用项；黄金卷独立')
pattern = re.compile(r'(?<![0-9])(?:[RH]-\d{1,2})(?!\d)')
leaked = [c['id'] for c in cases if pattern.search(c['question'] + ' ' + c['observed'])]
check('cases-no-rule-id-leak', not leaked, f'题面规则号命中 {leaked}')
invalid_refs = []
point_misses = []
for g in gold:
    expected = {'L1':'L1','L2':'L2','L3':'L3','negative':None}[g['bucket']]
    if g['expected_level'] != expected:
        invalid_refs.append((g['case_id'],'level'))
    for rid in g['primary_rules'] + g['secondary_rules']:
        if rid not in byid:
            invalid_refs.append((g['case_id'], rid)); continue
        if g['bucket'] in ('L1','L2'):
            # 主要规则必须同层；次要规则可以是较低层的原文直断补充（如先列 L1 本象，再落 L2 合象）。
            if rid in g['primary_rules'] and byid[rid]['level'] != expected:
                invalid_refs.append((g['case_id'], rid + ' 主规则错层'))
            if rid in g['secondary_rules'] and byid[rid]['level'] not in ('L1','L2'):
                invalid_refs.append((g['case_id'], rid + ' 次要规则非原文层'))
        if g['bucket'] == 'L3' and byid[rid]['level'] != 'L3':
            invalid_refs.append((g['case_id'], rid + ' 非类推'))
        if g['bucket'] == 'negative' and byid[rid]['level'] != 'L3':
            invalid_refs.append((g['case_id'], rid + ' 负例不应落到可执行主规则'))
    if g['bucket'] in ('L1','L2','L3'):
        if not g['primary_rules'] or not g['citations']:
            invalid_refs.append((g['case_id'],'缺主规则或引文'))
        text = ''.join(byid[rid]['output'] + byid[rid]['when'] + byid[rid]['formula'] + byid[rid]['stop'] + byid[rid]['counterexample'] + byid[rid]['status'] for rid in g['primary_rules'] + g['secondary_rules'])
        for p in g['required_points']:
            if p not in text:
                point_misses.append((g['case_id'],p))
        if g['bucket'] == 'L3' and g.get('required_tag') != '[类推·非原文·待验证]':
            invalid_refs.append((g['case_id'],'缺L3标签'))
    if any(source(cid) is None for cid in g['citations']):
        invalid_refs.append((g['case_id'],'引文不可解析'))
check('gold-rule-resolves-to-layer', not invalid_refs, f'异常 {invalid_refs}')
check('gold-required-points-in-rule-text', not point_misses, f'黄金要点在对应规则的 when/formula/output/stop/counterexample 中可定位；未找到 {point_misses}')
check('negative-guardrails-declared', all(g['expected_behavior'] and g['must_not'] for g in gold if g['bucket']=='negative'), '4 个负例均有预期停答/拒绝对话行为及禁止项')
check('L3-label-requirement', sum((g.get('required_tag') or '').startswith('[类推·非原文·待验证]') for g in gold) == 7, '6 个 L3 正例 + 1 个 L3 误用负例须带标签')

blind = {'status':'not_measured', 'reason':'本轮交付规则/题库/黄金卷并完成确定性的工件自检；没有独立答题者，无答案盲测准确率不填造数据。'}
main_atom_ids = {aid for r in main for aid in r['inputs']['atoms']}
atom_by_id = {a['id']: a for a in atoms}
main_benli = sorted(aid for aid in main_atom_ids if atom_by_id[aid]['scope'] == '本例')
benli_bound_rules = [r['id'] for r in main if r.get('scope') == '本例' and any(aid in main_benli for aid in r['inputs']['atoms']) and r.get('conflict_policy', {}).get('function') == '本例限定' and '只限' in r['when']]
benli_generalized_rules = sorted(r['id'] for r in main if any(aid in main_benli for aid in r['inputs']['atoms']) and r['id'] not in benli_bound_rules)
main_pending_or_inferred = sorted(aid for aid in main_atom_ids if atom_by_id[aid]['evidence']['certainty'] in ('待核', '推断'))
main_l3 = sorted(r['id'] for r in main if r['level'] == 'L3')
lb = [g for g in gold if g['bucket'] in ('L1', 'L2')]
lb_points_total = sum(len(g['required_points']) for g in lb)
lb_points_hit = 0
for g in lb:
    text = ''.join(byid[rid]['output'] + byid[rid]['when'] + byid[rid]['formula'] + byid[rid]['stop'] + byid[rid]['counterexample'] + byid[rid]['status'] for rid in g['primary_rules'] + g['secondary_rules'])
    lb_points_hit += sum(p in text for p in g['required_points'])
l3_gold = [g for g in gold if g['bucket'] == 'L3']
l3_structured = []
for g in l3_gold:
    hs = [byid[rid] for rid in g['primary_rules'] if byid[rid]['level'] == 'L3']
    if len(hs) == len(g['primary_rules']) and hs and all(h.get('analogy_basis') and h.get('source_cards') and h.get('source_quotes') and h.get('boundary') for h in hs):
        l3_structured.append(g['case_id'])
selftest = {
 'provenance': {'rule_cards': f'{resolved}/{len(refs)}', 'rate_percent': round(100 * resolved / len(refs), 2)},
 'fabricated_cards_or_quotes': len(invalid_refs),
 'unlabelled_L3_in_main': len(main_l3),
 'benli_atom_refs_in_main': len(main_benli),
 'benli_explicitly_case_bound_rules': benli_bound_rules,
 'benli_generalized_to_general_rule_in_main': len(benli_generalized_rules),
 'pending_or_inferred_promoted_to_main': len(main_pending_or_inferred),
 'L1_L2_point_consistency_baseline': {'hit_points': lb_points_hit, 'total_points': lb_points_total, 'hit_rate_percent': round(100 * lb_points_hit / lb_points_total, 2), 'note': '规则文本回验黄金要点的确定性自洽基线，由本层规则生成题库，不是独立答题或盲测准确率'},
 'L3_explainability_contract': {'well_structured_cases': len(l3_structured), 'total_cases': len(l3_gold), 'rate_percent': round(100 * len(l3_structured) / len(l3_gold), 2), 'note': '检查锚点/原句/同构说明/边界字段齐备，不等于独立评审已认定不牵强'},
 'L3_forced_or_unlabelled_detected_by_contract': len(main_l3),
 'L3_coercion_independent_rating': 'not_measured',
 'independent_blind_accuracy': 'not_measured'
}
summary = {
 'schema':'tianji-ziwei-xiang-eval-report/1.0',
 'source_sha256':{'xiang_atoms.jsonl':hashlib.sha256((HERE/'xiang_atoms.jsonl').read_bytes()).hexdigest(),'xiang_rules.json':hashlib.sha256((HERE/'xiang_rules.json').read_bytes()).hexdigest(),'xiang_eval_cases.jsonl':hashlib.sha256((HERE/'xiang_eval_cases.jsonl').read_bytes()).hexdigest(),'xiang_eval_gold.jsonl':hashlib.sha256((HERE/'xiang_eval_gold.jsonl').read_bytes()).hexdigest()},
 'atoms':{'total':len(atoms),'by_level':dict(levels),'domains':dict(domains)},
 'rules':{'executable':len(main),'grounded_by_level':dict(Counter(r['level'] for r in main)),'hypotheses_L3':len(hyp),'modes':modes,'traceable_cards':f'{resolved}/{len(refs)}'},
 'cases':{'total':len(cases),'by_bucket':dict(buckets),'answer_leak_items':len(leaked),'gold_rule_binding_misses':len(invalid_refs),'required_point_misses':len(point_misses)},
 'checks':{'passed':sum(c['passed'] for c in checks),'total':len(checks),'items':checks},
 'selftest_metrics':selftest,
 'blind_test':blind,
}
(HERE/'xiang_eval_report.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines = ['# 00D 取象合成与类推 · 自检报告','',
'> 本报告是可复算的**工件自检**，不是大模型答题成绩。盲测状态：未测，候选待独立答题者在只看题面、不看黄金卷的条件下作答。','',
'## 1. 规模与分层','',
f'- 原子 **{len(atoms)}** 条：L1 原文直断 {levels["L1"]}、L2 原文组合 {levels["L2"]}、L3 同构类推 {levels["L3"]}；覆盖 **{len(domains)} 个主题域**（≥8 域要求，覆盖全部 8 大主题）。',
f'- 规则 **{len(main)}** 条可执行：L1 {sum(r["level"]=="L1" for r in main)}、L2 {sum(r["level"]=="L2" for r in main)}；另有 {len(hyp)} 条 L3 假设只读候补，`executable:false`，不参与覆盖推导。',
f'- 规则模式 **{len(modes)}** 种：{"、".join(modes)}。','',
'## 2. 确定性自检','',
'| 项目 | 结果 | 说明 |','|---|---|---|']
for c in checks:
    detail = str(c['detail']).replace('|','\\|').replace('\n',' ')
    lines.append(f'| {c["name"]} | {"PASS" if c["passed"] else "FAIL"} | {detail} |')
lines += ['',f'**工件检查 {sum(c["passed"] for c in checks)}/{len(checks)} 通过；依据可追溯 {resolved}/{len(refs)}；题面答案泄漏 {len(leaked)}；黄金规则错绑 {len(invalid_refs)}；要点失配 {len(point_misses)}。**','',
'## 3. 题库构成','',
f'- 共 **{len(cases)}** 题：L1 **8**、L2 **12**、L3 **6**、负例 **4**。',
'- 卷面 `xiang_eval_cases.jsonl` 每行仅 `id / question / observed`，不含规则号、层级、答案、禁用项；黄金卷 `xiang_eval_gold.jsonl` 单独存放。',
'- L3 六题必须显式标 `[类推·非原文·待验证]`，不得计入主结论；另有一道负例专测误升原文，因此要求该标签的题共 7。',
'- 四道负例分别测：资料不足硬造日期、L3 伪称原文并下眼盲断语、强要 100 分制权重、要求飞星补入本层并断言必发生。','',
'## 4. 分项自测指标（请连同口径一起读）','',
'| 指标 | 本轮自测值 | 口径 / 不能冒充什么 |','|---|---:|---|',
f'| 依据可追溯率 | **{resolved}/{len(refs)}＝{selftest["provenance"]["rate_percent"]}%** | 主规则全部源卡可解析；另有原子 140/140 源卡可解析、30 份黄金引文可解析。仅证明回指到本机材料。 |',
f'| 伪造卡号/引文数 | **{len(invalid_refs)}** | 工件层：规则源卡/黄金引文不可解析 {len(invalid_refs)}，原子引文失配 {len(bad_quote)}，黄金规则错绑 {len(invalid_refs)}；均来自真实原始卡。 |',
f'| 未标 L3 的类推数 | **{len(main_l3)}（主规则池）** | 主规则池 63 条无 L3、L3 草稿全部 `executable:false`；黄金中要求标签的 7 题均声明。这里只验证工件，不冒充独立答题文风检查。 |',
f'| 越界/本例升通则数 | **本例升通则 {len(benli_generalized_rules)}；待核/推断入主规则 {len(main_pending_or_inferred)}** | 主规则有 {len(main_benli)} 个本例原子引用，全部位于显式“本例限定”的 {("、".join(benli_bound_rules) or "无")}（`scope=本例`，只用于同配置个例，不作通则）；待核/推断未入主规则，原库 U01–U05 保留未决。实际回答是否越界须独立审卷。 |',
f'| L1/L2 关键象命中率 | **{lb_points_hit}/{lb_points_total}＝{selftest["L1_L2_point_consistency_baseline"]["hit_rate_percent"]}%** | **自测自洽基线**：L1/L2 共 {len(lb)} 题，以对应规则工件文本回验黄金要点。题库与规则同源，故这不是独立答题命中率，更不是盲测成绩。 |',
f'| L3 可解释率 | **结构齐备 {len(l3_structured)}/{len(l3_gold)}＝{selftest["L3_explainability_contract"]["rate_percent"]}%** | 六题 H 类推均有 `analogy_basis`、原卡/原句与边界，迁移步骤可复述；由谁评、是否贴切，独立评审未测。 |',
f'| L3 牵强数 | **契约可检出 {len(main_l3)}；独立评审未测** | 主池无 L3 混入是硬保证；“读起来牵强”需独立评审，不由作者自评填零。 |','',
'## 5. 不能从自测推出的结论','',
'- 通过率口径：只指工件契约与绑定检查，不是把黄金答案当回答得到的答题准确率。',
'- **盲测准确率：未测**。本轮没有独立答题模型、没有盲答题记录；不用 100% 工件自洽通过率冒充问答准确率。',
'- **作者七成：未宣称**。本层是候选；待独立盲测后再谈接线到 00B 或升格。',
'- 可复核命令：`python build/xiang/xiang_eval_check.py`。换规则或题面后重跑；摘要及 `selftest_metrics` 同步写入 `xiang_eval_report.json`。']
(HERE/'xiang_eval_report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'checks_passed':summary['checks']['passed'],'checks_total':summary['checks']['total'],'failed':0,'traceable':summary['rules']['traceable_cards'],'cases':dict(buckets),'blind':blind['status']},ensure_ascii=False))
