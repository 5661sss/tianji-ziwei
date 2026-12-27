# -*- coding: utf-8 -*-
"""Read-only helper: print raw atoms by entry id, with metadata."""
import builtins, glob, json, sys
sys.stdout.reconfigure(encoding="utf-8")
meta = {c["atom"]: c for c in json.load(open("build/refs_meta.json", encoding="utf-8"))["cards"]}
rows = {}
for p in sorted(glob.glob("build/atoms/P*.jsonl")):
    for line in open(p, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            rows[meta[r["id"]]["entry"]] = r
for arg in sys.argv[1:]:
    if "-" in arg and "." in arg:
        vol, span = arg.split(".")
        a, b = map(int, span.split("-"))
        entries = [f"{vol}.{i:03d}" for i in range(a, b + 1)]
    else:
        entries = [arg]
    for e in entries:
        r = rows[e]; m = meta[r["id"]]
        print(f"### {e} [{m['label']}] {m['certainty']} {m['kind']}")
        print("CLAIM:", r["claim"])
        print("QUOTE:", r["quote"])
        print()
