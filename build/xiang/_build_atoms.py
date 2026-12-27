"""Build xiang_atoms.jsonl from curated TSV; raw claim/quote are read verbatim, never retyped."""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
raw = {}
for p in sorted((ROOT / 'build' / 'atoms').glob('P*.jsonl')):
    for line in p.read_text(encoding='utf-8').splitlines():
        if line.strip():
            r = json.loads(line); raw[r['id']] = r
meta = json.loads((ROOT / 'build' / 'refs_meta.json').read_text(encoding='utf-8'))
by_atom = {c['atom']: c for c in meta['cards']}
assert len(raw) == len(by_atom) == 2220

def split(s):
    return [] if s.strip() in ('', '-', '—') else [x.strip() for x in s.split(',') if x.strip()]

def raw_lookup(entry):
    hits = [r for r in raw.values() if by_atom[r['id']]['entry'] == entry]
    assert len(hits) == 1, (entry, len(hits))
    r = hits[0]; c = by_atom[r['id']]
    return r, c

atoms = []
for lineno, line in enumerate((HERE / '_atoms_defs.tsv').read_text(encoding='utf-8').splitlines(), 1):
    if not line.strip() or line.startswith('#'):
        continue
    p = line.split('|')
    if len(p) == 16:       # no time-layer slot; idx 12 is the empty time cell
        p = p[:12] + [p[12], '-', p[13], p[14], p[15]]
    elif len(p) == 18:     # idx 11–12 are two modifier tags; idx 14 is the spare cell
        mods = [x for x in p[11:13] if x != '-']
        p = p[:11] + [','.join(mods) or '-', p[13], '-', p[15], p[16], p[17]]
    assert len(p) == 17, (lineno, len(p), p[:4])
    aid, level, domain, obj, palace, main, bright, trans, support, oppose, shaji, modifiers, time, _placeholder, image, condition, cannot = p
    assert _placeholder == '-', (lineno, _placeholder)
    entry = re.sub(r'[a-z]+$', '', aid[2:])
    r, c = raw_lookup(entry)
    assert c['label'] == '[原文]' and c['certainty'] == '定论', (aid, c['label'], c['certainty'])
    assert r['quote'].strip() and r['claim'].strip()
    atoms.append({
        'id': aid, 'level': level, 'domain': domain, 'object': obj,
        'factors': {'palace': palace, 'main_stars': split(main), 'brightness': split(bright), 'transforms': split(trans), 'support': split(support), 'oppose': split(oppose), 'sha_ji': split(shaji), 'modifiers': split(modifiers), 'time_layer': time},
        'image': image, 'condition': condition, 'scope': r['scope'],
        'source_cards': [r['id']], 'source_quotes': [r['quote']],
        'source_entries': [entry], 'status': '原文·定论', 'cannot_extend': [cannot.strip(' []')],
        'evidence': {'raw_label': c['label'], 'certainty': c['certainty'], 'kind': c['kind'], 'ev': r['ev'], 'max_evidence_tier': 'T2' if '口述' in r['ev'] else '原典/整理见源卡', 'source_title': c['title']}
    })

# L3: analogical candidates are data, never executable rules.
by_entry = {by_atom[r['id']]['entry']: r for r in raw.values()}
for lineno, line in enumerate((HERE / '_l3_defs.tsv').read_text(encoding='utf-8').splitlines(), 1):
    if not line.strip() or line.startswith('#'):
        continue
    p = line.split('|')
    assert len(p) == 17, (lineno, len(p), p[:3])
    aid, domain, obj, palace, main, bright, trans, support, oppose, shaji, modifiers, time, image, condition, cannot, anchors, basis = p
    entries = [x.strip() for x in anchors.split(',')]
    rs = [by_entry[e] for e in entries]
    assert all(r['quote'].strip() for r in rs)
    atoms.append({
        'id': aid, 'level': 'L3', 'domain': domain, 'object': obj,
        'factors': {'palace': palace, 'main_stars': split(main), 'brightness': split(bright), 'transforms': split(trans), 'support': split(support), 'oppose': split(oppose), 'sha_ji': split(shaji), 'modifiers': split(modifiers), 'time_layer': time},
        'image': image, 'condition': condition, 'scope': '类推假设（非原盘定论）',
        'source_cards': [r['id'] for r in rs], 'source_quotes': [r['quote'] for r in rs],
        'source_entries': entries, 'status': '[类推·非原文·待验证]', 'cannot_extend': [cannot.strip(' []')],
        'analogy_basis': basis, 'candidate_only': True, 'may_enter_main_conclusion': False,
        'evidence': {'raw_label': '非原文直出：以锚点卡类推', 'certainty': '待验证', 'max_evidence_tier': 'T2锚点', 'anchor_titles': [by_atom[r['id']]['title'] for r in rs]}
    })

# E08 is an explicit frozen flow constraint (T1848-F008), not among the 2,220 P-raw atoms.
# Add it verbatim from the frozen graph so the year-flow weight rule can be executed without inventing scores.
v3 = json.loads((ROOT / 'build' / 'flow_graph_v3_final.json').read_text(encoding='utf-8'))
e08 = next(e for e in v3['edges'] if e['id'] == 'E08')
atoms.append({
    'id': 'X-E08', 'level': 'L2', 'domain': '运限与应期', 'object': '住向加减批流年',
    'factors': {'palace': '流年', 'main_stars': [], 'brightness': [], 'transforms': [],
                'support': [], 'oppose': [], 'sha_ji': [],
                'modifiers': ['一直住西北', '不住西北'], 'time_layer': '流年'},
    'image': '原文例示：一直住西北，好的加重；不住西北，好的减半、坏的加重',
    'condition': '批流年且已知实际住向；原文例为一直住西北或不住西北', 'scope': e08['scope'],
    'source_cards': [e08['evidence_id']], 'source_quotes': [e08['quote']],
    'source_entries': ['E08'], 'status': '原文·显式约束（E08）',
    'cannot_extend': ['只在原文明示的批流年作用域使用；不生成确定分数，权重修正不等于取消大限／流年星象；不外推大限是否同样加减'],
    'evidence': {'raw_label': '[原文·显式约束]', 'certainty': '原文明示', 'kind': '约束边', 'ev': ['口述逐帧旁证T2'], 'max_evidence_tier': 'T2', 'source_title': 'E08 批流年住向加减'}
})
assert len({a['id'] for a in atoms}) == len(atoms)
assert all(a['source_cards'] and a['source_quotes'] for a in atoms)
(HERE / 'xiang_atoms.jsonl').write_text('\n'.join(json.dumps(a, ensure_ascii=False) for a in atoms) + '\n', encoding='utf-8')
counts = {}
for a in atoms:
    counts[(a['level'], a['domain'])] = counts.get((a['level'], a['domain']), 0) + 1
print('wrote', len(atoms), 'atoms')
print('by level', {l: sum(1 for a in atoms if a['level'] == l) for l in ['L1','L2','L3']})
print('by domain', {d: sum(1 for a in atoms if a['domain'] == d) for d in sorted({a['domain'] for a in atoms})})
print('scope', {s: sum(1 for a in atoms if a['scope'] == s) for s in sorted({a['scope'] for a in atoms})})
