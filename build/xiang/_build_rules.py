"""Compose the D-layer rule file from curated decisions and grounded atoms.

No numeric priority is fabricated: explicit original qualifiers keep their scope;
all other cross-rule order is recorded as 未定 and surfaced as parallel images.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
atoms = [json.loads(x) for x in (HERE / 'xiang_atoms.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
by_id = {a['id']: a for a in atoms}
MODE = {
'R01':'本象＋庙旺修饰','R02':'同宫叠加','R03':'本象＋庙旺修饰','R04':'反例排除','R05':'四化落宫与冲照',
'R06':'本象＋庙旺修饰','R07':'四化落宫与冲照','R08':'吉煞制化','R09':'四化落宫与冲照','R10':'本象＋庙旺修饰',
'R11':'三方四正会照','R12':'吉煞制化','R13':'四化落宫与冲照','R14':'四化落宫与冲照','R15':'同宫叠加','R16':'对宫冲照','R17':'同宫叠加','R18':'四化落宫与冲照','R19':'同宫叠加',
'R20':'反例排除','R21':'本象＋庙旺修饰','R22':'同宫叠加','R23':'吉煞制化','R24':'宫职兼看','R25':'四化落宫与冲照','R26':'本象＋庙旺修饰','R27':'本象＋庙旺修饰','R28':'本象＋庙旺修饰','R29':'本象＋庙旺修饰',
'R30':'优先级/覆盖','R31':'应期触发','R32':'本象＋庙旺修饰','R33':'同宫叠加','R34':'同宫叠加','R35':'本象＋庙旺修饰',
'R36':'本象＋庙旺修饰','R37':'本象＋庙旺修饰','R38':'吉煞制化','R39':'四化落宫与冲照','R40':'本象＋庙旺修饰','R41':'本象＋庙旺修饰','R42':'四化落宫与冲照','R43':'对宫冲照',
'R44':'应期触发','R45':'应期触发','R46':'四化落宫与冲照','R47':'应期触发','R48':'应期触发','R49':'应期触发',
'R50':'命相同参','R51':'命相同参','R52':'命相同参','R53':'反例排除',
'R54':'反例排除','R55':'阳宅配命合参','R56':'应期触发','R57':'阳宅配命合参','R58':'阳宅配命合参','R59':'阳宅配命合参','R60':'优先级/覆盖',
'R61':'加减修正','R62':'阳宅配命合参','R63':'三方四正会照',
}
FORMULAS = {
'本象＋庙旺修饰':'①核验条件「{when}」；②在本象上读取原文明示的庙旺／落陷或同条修饰，未明示则只论本象，不补吉凶；③按原文落象「{then}」；④条件不成立即停。',
'同宫叠加':'①确认原文同宫或同源组合的 factors 同时成立；②按原文并列叠加或修饰为「{then}」，不得拆成单星各自独立断言；③列出合象与不可外推边界。',
'吉煞制化':'①核验吉煞、化曜、格局入宫条件；②依原文读其加强、限制或改向，得「{then}」；③不自行发明加减分数；缺名称或条件不符即停。',
'三方四正会照':'①确认原文所指会照范围、宫职或格局；②依原文取「{then}」；③原文未列会照星名或条件未全时不补星、不扩格。',
'对宫冲照':'①确认本宫与对宫两证同时成立；②依原文冲照取「{then}」；③缺对宫证据或仅单星时只作候选／停答。',
'四化落宫与冲照':'①先按固定生年四化确认落宫（禁飞星飞宫）；②核原文同会、冲照、叠忌条件；③按原文取「{then}」；④单化义不得升为事件保证。',
'优先级/覆盖':'①先检本条原文明示限定或改写条件；②命中时对同槽结论输出「{then}」；③被限定通义降为背景，不作相反并报；④无数值权重、无分数。',
'加减修正':'①先取批流年原象；②核验实际住向；③依E08原文方向修正轻重为「{then}」；④只作方向性修正，不算分、不取消原象、不外推大限。',
'应期触发':'①核验时间层（原局／大限／流年／事件）与触发条件「{when}」；②条件已到时取「{then}」；③未到或资料缺失只列待触发，不得写成已发生。',
'命相同参':'①命盘因素与相／形神两证分别成立；②按原文合看取「{then}」；③缺一证只列候选；相不单独盖过命盘，命盘也不替代实际观察。',
'阳宅配命合参':'①先由命盘诊明该事项有无问题；②无问题不改，有问题才把阳宅当辅助条件；③有据才取「{then}」；④不保证效果，不取代医学或专业意见。',
'反例排除':'①先识别反例、重定义或禁止外推条件；②停止字面误读，改按原文边界「{then}」；③不得用通义覆盖边界，不得对真人贴标签或预言灾病。',
'宫职兼看':'①先依原文确认本题必须兼看的两个宫职；②分别取有据宫象，再按原文取「{then}」；③未给两宫权重，不擅自定何者压过何者。',
'案例同构类推':'①列同型原文锚点卡与相同／不同条件；②只移可同构部分；③仅得L3候选「{then}」；④不称原文、不进主结论、不升规则、不保证事实。',
}

rules = []
for lineno, line in enumerate((HERE / '_rules_defs.tsv').read_text(encoding='utf-8').splitlines(), 1):
    if not line.strip() or line.startswith('#'):
        continue
    rid, aid, _discarded_numeric, _function, overrides, note = line.split('\t')
    a = by_id[aid]
    assert a['level'] in ('L1', 'L2'), (rid, aid)
    assert rid in MODE, rid
    ov = [] if overrides == '-' else overrides.split(',')
    mode = MODE[rid]
    priority = '未定（原文未给本条与其他规则之间的数值权重）'
    if ov:
        priority = '原文明示条件限定；同槽命中时先适用本条，再被限定的通义降为背景；非数值权重'
    if rid == 'R42':
        priority = '原文明示同题加重，不推翻R40；非数值权重'
    if rid in ('R04','R20','R53','R54'):
        priority = '原文字义／边界优先，不参与数值权重比较'
    record = {
        'id': rid, 'name': a['object'], 'mode': mode, 'when': a['condition'],
        'inputs': {'atoms': [aid], 'factors': a['factors']},
        'formula': FORMULAS[mode].format(when=a['condition'], then=a['image']),
        'priority': priority,
        'override': {'overrides': ov, 'basis': '原文明示条件限定' if ov else '无原文明示覆盖对象；原文未定先后处并列并标未定', 'numeric_weight': None},
        'output': a['image'], 'source_cards': a['source_cards'], 'level': a['level'],
        'stop': '条件不成立、资料不足、仅本例被外推、或仅单星无原文组合时停；只到原文作用域边界为止。',
        'counterexample': '；'.join(a['cannot_extend']),
        'conflict_policy': {'function': _function, 'overrides': ov, 'note': note},
        'domain': a['domain'], 'status': a['status'], 'scope': a['scope'], 'boundary': a['cannot_extend'],
        'source_quotes': a['source_quotes'], 'source_entries': a['source_entries'], 'evidence': a['evidence'],
        'executable': True, 'rule_class': 'grounded_rule',
    }
    if rid == 'R57':
        # Clear the dangling cross-reference in the working boundary; original card/quote stay untouched.
        record['boundary'] = ['一律为口述强调；不等于保证结婚；未婚女命仍须另按原盘条件核查']
        record['counterexample'] = '一律为口述强调，不等于保证结婚或自动成事；未婚女命仍须另按原盘条件核查'
    rules.append(record)

ids = {r['id'] for r in rules}
assert len(rules) == len(ids) == 63
required_modes = ['本象＋庙旺修饰','同宫叠加','吉煞制化','三方四正会照','对宫冲照','四化落宫与冲照','优先级/覆盖','加减修正','应期触发','命相同参','阳宅配命合参','反例排除']
assert all(m in {r['mode'] for r in rules} for m in required_modes)
for r in rules:
    assert all(k in r for k in ['id','name','mode','when','inputs','formula','priority','override','output','source_cards','level','stop','counterexample'])
    assert all(o in ids for o in r['override']['overrides']), r['id']
    assert isinstance(r['source_cards'], list) and r['source_cards'] and r['source_quotes'] and r['counterexample']

hyp = []
for i, a in enumerate((a for a in atoms if a['level'] == 'L3'), 1):
    rid = f'H-{i:02d}'
    hyp.append({
        'id': rid, 'name': a['object'], 'mode': '案例同构类推', 'when': a['condition'],
        'inputs': {'atoms': [a['id']], 'anchors': a['source_entries'], 'factors': a['factors']},
        'formula': FORMULAS['案例同构类推'].format(when=a['condition'], then=a['image']),
        'priority': '不适用：L3永不覆盖L1/L2，不进入主结论',
        'override': {'overrides': [], 'basis': '禁止覆盖核心规则；纯类推候补', 'numeric_weight': None},
        'output': a['image'], 'source_cards': a['source_cards'], 'level': 'L3',
        'stop': '仅无核心规则精确命中且用户需要延伸解读时列为待验证；一旦要作事实断语、进入主结论或核心规则已命中即停。',
        'counterexample': '；'.join(a['cannot_extend']) + '；不得称倪师必这样断。',
        'conflict_policy': {'function': '类推候选', 'overrides': [], 'note': 'L3只作假设，不与核心规则争优先级；原文无直接组合。'},
        'domain': a['domain'], 'status': a['status'], 'scope': a['scope'], 'boundary': a['cannot_extend'],
        'analogy_basis': a['analogy_basis'], 'atom_ref': a['id'], 'source_quotes': a['source_quotes'],
        'source_entries': a['source_entries'], 'evidence': a['evidence'], 'executable': False, 'rule_class': 'analogy_hypothesis',
    })
assert len(hyp) == 16
all_rules = rules + hyp
# The nine frozen hard constraints stay verbatim. This layer cites them; it never rewrites,
# converts, reorders or upgrades them. Empty ref lists mean "handled by 00B/v3, no separate
# D-layer rule is asserted here", not that the constraint is absent.
edges = json.loads((HERE.parent / 'flow_graph_v3_final.json').read_text(encoding='utf-8'))['edges']
frozen_edges = [e for e in edges if e['id'] in {f'E{i:02d}' for i in range(1, 10)}]
assert [e['id'] for e in frozen_edges] == [f'E{i:02d}' for i in range(1, 10)]
edge_rule_refs = {'E01': [], 'E02': ['R45'], 'E03': [], 'E04': [], 'E05': [], 'E06': [], 'E07': [], 'E08': ['R61'], 'E09': ['R62']}
assert all(rid in ids for refs in edge_rule_refs.values() for rid in refs)
book = {
    'schema': 'tianji-ziwei-xiang-rules/1.0', 'rule_count': len(all_rules),
    'executable_count': len(rules), 'hypothesis_count': len(hyp),
    'constraint_alignment': {
        'source': 'build/flow_graph_v3_final.json:edges', 'read_only': True,
        'edges_verbatim': frozen_edges,
        'edge_rule_refs': edge_rule_refs,
        'note': 'E01–E09 的 type/scope/quote 原样保存；空引用表示归 00B/v3 路由，不在 D 层另造规则；不得由本文件改边或时序。'
    },
    'rules': all_rules,
}
(HERE / 'xiang_rules.json').write_text(json.dumps(book, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
# Convenience line format identical to the array above; canonical deliverable is xiang_rules.json.
(HERE / 'xiang_rules.jsonl').write_text('\n'.join(json.dumps(x, ensure_ascii=False) for x in all_rules) + '\n', encoding='utf-8')
print(json.dumps({'executable_rules': len(rules), 'grounded_layer_counts': {k: sum(r['level'] == k for r in rules) for k in ('L1', 'L2')}, 'analogy_hypotheses': len(hyp), 'mode_coverage': sorted({r['mode'] for r in rules + hyp}), 'explicit_overrides': [(r['id'], r['override']['overrides']) for r in rules if r['override']['overrides']]}, ensure_ascii=False))
