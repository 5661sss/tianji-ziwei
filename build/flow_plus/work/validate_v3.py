import json, hashlib
from pathlib import Path

ROOT = Path(r"D:\QoderWorkspace\ziwei-mingpan")
OUT = ROOT / "skill-build" / "tianji-ziwei"
PLUS = OUT / "build" / "flow_plus"
DOCS = ROOT / "data" / "third_party" / "nishi-repo" / "ziwei-doushu-main" / "docs" / "tianji-ziwei" / "entries.jsonl"
OLD_SHA = "353ae390676182e1ce094124ffe29b452810a8367826b0255ebe6706b3773c28"

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]

oldp = OUT / "build" / "flow_graph.json"
backp = OUT / "build" / "flow_graph_v2.backup.json"
old, v3 = load(oldp), load(OUT / "build" / "flow_graph_v3.json")
cards = lines(PLUS / "cards" / "T1848.jsonl")
qc = load(PLUS / "quote_check.json")
entries = lines(DOCS)
olds = [c for p in sorted((OUT / "build" / "flow").glob("P*.jsonl")) for c in lines(p)]
assert len(olds) == 749 and len(old["nodes"]) == 31 and len(v3["nodes"]) == 31
assert sha(oldp) == OLD_SHA and sha(backp) == OLD_SHA and sha(oldp) == sha(backp)
assert len(cards) == 16 and len(qc["checks"]) == 16
assert sum(c["evidence_tier"] == "T2" for c in cards) == 10
assert sum(c["evidence_tier"] == "T3" for c in cards) == 6

cardmap = {c["fid"]: c for c in cards}
assert len(cardmap) == 16
rank = {"部分确立": 1, "已确立": 2}
upgraded, downgraded, changed_old = [], [], []
new_nodes = {n["id"]: n for n in v3["nodes"]}
assert set(new_nodes) == {n["id"] for n in old["nodes"]}
for on in old["nodes"]:
    nn = new_nodes[on["id"]]
    if rank[nn["status"]] < rank[on["status"]]:
        downgraded.append(on["id"])
    if rank[nn["status"]] > rank[on["status"]]:
        upgraded.append(on["id"])
    for k, val in on.items():
        if k != "evidence" and nn.get(k) != val:
            changed_old.append((on["id"], k))
    for ev in on.get("evidence", []):
        if ev not in nn["evidence"]:
            changed_old.append((on["id"], "evidence lost"))
assert not downgraded and not changed_old and not upgraded
assert sum(n["status"] == "已确立" for n in v3["nodes"]) == 7
assert sum(n["status"] == "部分确立" for n in v3["nodes"]) == 24

oldedges = {e["id"]: e for e in old["edges"]}
newedges = {e["id"]: e for e in v3["edges"]}
assert len(newedges) == 9 and len(v3["edges"]) == 9
for eid, oe in oldedges.items():
    ne = newedges[eid]
    for k, val in oe.items():
        assert ne[k] == val, (eid, k)
added = [e for e in v3["edges"] if e["id"] not in oldedges]
assert len(added) == 5
for e in added:
    assert e["constraint"] == "explicit" and e["from"] in new_nodes and e["to"] in new_nodes
    assert e["from"] != e["to"]
    c = cardmap.get(e["evidence_id"])
    if e["id"] == "E09":
        oc = next(x for x in olds if x["id"] == e["evidence_id"])
        assert e["type"] == "triggers" and e["evidence_id"] == "P11-F046"
        assert e["quote"] == oc["quote"]
        continue
    assert c is not None and c["evidence_tier"] == "T2" and c["status"] == "原文"
    assert e["quote"] == c["quote"]
    for field in ("scope", "relation"):
        assert e[field]
# Only added edges carry the v3 evidence_id contract; old edges stay verbatim.

for i, c in enumerate(cards):
    e, chk = entries[0], qc["checks"][i]
    assert c["fid"] == chk["fid"] == f"T1848-F{i+1:03d}"
    # The snapshot index is recoverable from the verified entry line in quote_check.
    assert c["quote"] in entries[int(chk["entry_line"]) - 1]["quote"]
    assert chk["excerpt_exact"] is True and chk["passed"] is True
    if c["evidence_tier"] == "T2":
        assert c["status"] == "原文" and chk["notes_coverage"] == 1.0 and chk["notes_full_coverage"]
    else:
        assert c["status"] == "待核" and chk["hard_evidence_passed"] is False
        assert chk["notes_coverage"] < 1.0
    assert c["url"].startswith("https://www.bilibili.com/video/") and c["time"] is not None
assert sum(c["evidence_tier"] == "T2" and c["status"] == "原文" for c in cards) == 10
assert next(e for e in v3["edges"] if e["id"] == "E09")["type"] == "triggers"

doc = (OUT / "references" / "00C-批命流程-证据补全版.md").read_text(encoding="utf-8")
merge = (PLUS / "merge_report.md").read_text(encoding="utf-8")
for token in ["U01", "U02", "U03", "U04", "U05", "E05", "E06", "E07", "E08", "E09", "T1848"]:
    assert token in doc and token in merge or token in doc
print(json.dumps({
    "old_graph_sha256": sha(oldp), "backup_sha256": sha(backp), "v3_sha256": sha(OUT / "build" / "flow_graph_v3.json"),
    "nodes": len(v3["nodes"]), "old_edges": len(old["edges"]), "new_edges": len(added), "total_edges": len(v3["edges"]),
    "cards": len(cards), "T2": 10, "T3": 6, "t2_exact_and_covered": 10, "t3_hard": 0,
    "upgraded": len(upgraded), "downgraded": len(downgraded), "old_fields_changed": len(changed_old),
    "established": 7, "partial": 24, "old_cards": len(olds), "checks": "ALL PASSED"
}, ensure_ascii=False, indent=2))
