"""Hash the active inputs that were read and list every D-layer output.

The manifest does not claim that a hash snapshot proves historical immutability.
It is a reproducible inventory: rerun this file after changing any input or output.
"""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
REL = ROOT / "references"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def row(path):
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": digest(path),
    }


input_paths = [
    ROOT / "SKILL.md",
    ROOT / "build" / "flow_graph_v3_final.json",
    ROOT / "build" / "flow_exec_plan.json",
]
for name in [
    "00-批命流程.md",
    "00B-批命总流程-执行编排版.md",
    "00C-批命流程-证据补全版.md",
    "INDEX.md",
]:
    input_paths.append(REL / name)
for p in sorted(REL.glob("[01][0-9]-*.md")):
    if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 10:
        input_paths.append(p)

inputs = []
for p in input_paths:
    if not p.is_file():
        raise FileNotFoundError(p)
    r = row(p)
    r["mode"] = "read_only"
    inputs.append(r)

atoms = [json.loads(line) for line in (HERE / "xiang_atoms.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
book = json.loads((HERE / "xiang_rules.json").read_text(encoding="utf-8"))
rules = book["rules"]
main = [r for r in rules if r["rule_class"] == "grounded_rule"]
hyp = [r for r in rules if r["rule_class"] == "analogy_hypothesis"]
checks = json.loads((HERE / "xiang_eval_report.json").read_text(encoding="utf-8"))

role = {
    "source_audit.md": "任务一：原始取象资产审计",
    "source_audit.json": "任务一：审计计数结构化摘要",
    "xiang_atoms.jsonl": "任务二：取象原子库（每行一原子）",
    "xiang_rules.json": "任务三：合成规则库（含约束对齐、可执行规则与分离的L3候补）",
    "xiang_rules.jsonl": "任务三：逐行规则镜像，方便检索",
    "xiang_eval_cases.jsonl": "任务五：不含答案的30题题面",
    "xiang_eval_gold.jsonl": "任务五：与题面分离的30份黄金评分键",
    "xiang_eval_report.md": "任务五：工件自检与分项指标口径",
    "xiang_eval_report.json": "任务五：自检机读摘要",
    "xiang_eval_check.py": "可复核自检脚本",
}
outputs = []
for p in sorted(HERE.iterdir(), key=lambda x: x.name):
    if p.is_file() and p.name != "manifest.json":
        r = row(p)
        r["role"] = role.get(p.name, "复现/构建辅助")
        outputs.append(r)
handbook = REL / "00D-取象合成与类推.md"
r = row(handbook)
r["role"] = "任务四：取象合成与类推候选手册"
outputs.append(r)

manifest = {
    "schema": "tianji-ziwei-xiang-manifest/1.0",
    "generated_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
    "workspace": str(ROOT),
    "layer": "D取象合成与类推（候选）",
    "status": "READY",
    "status_meaning": "本轮 D 层工件完成并通过确定性工件自检；不表示独立盲测已完成，不表示已接线到00B。",
    "boundary": "候选；未宣称达到作者七成；待独立盲测。",
    "hash_policy": "inputs 为生成时读到的现役只读文件的 SHA-256；outputs 为新增交付与构建文件的 SHA-256。清单自身不自哈希。",
    "inputs": inputs,
    "outputs": outputs,
    "counts": {
        "atoms_total": len(atoms),
        "atoms_by_level": {k: sum(a["level"] == k for a in atoms) for k in ("L1", "L2", "L3")},
        "rules_registered": len(rules),
        "rules_executable": len(main),
        "rules_executable_by_level": {k: sum(r["level"] == k for r in main) for k in ("L1", "L2")},
        "rules_L3_hypotheses_only": len(hyp),
        "eval_cases": sum(1 for line in (HERE / "xiang_eval_cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()),
        "eval_gold": sum(1 for line in (HERE / "xiang_eval_gold.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()),
        "self_check_passed": checks["checks"]["passed"],
        "self_check_total": checks["checks"]["total"],
    },
    "selftest_metrics": checks["selftest_metrics"],
    "blind_test": checks["blind_test"],
}
(HERE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"manifest": str(HERE / "manifest.json"), "inputs": len(inputs), "outputs": len(outputs), "counts": manifest["counts"]}, ensure_ascii=False))
