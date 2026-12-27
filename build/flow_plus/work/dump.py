import json,io
src=r'D:\QoderWorkspace\ziwei-mingpan\data\third_party\nishi-repo\ziwei-doushu-main\docs\tianji-ziwei\entries.jsonl'
rows=[json.loads(l) for l in io.open(src,encoding='utf-8') if l.strip()]
pick=[40,58,64,65,101,137,355,478,496,506,555,639,689,701,741,843,921,944,977,978,1002,1064,1129,1162,1190,1326,1401,1510,1512,1511,1625,1702,1705,1716,1652,1510,698,1002,1326]
out=r'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_plus\work\selected_full.txt'
seen=set()
with io.open(out,'w',encoding='utf-8') as f:
    for i in pick:
        if i in seen: continue
        seen.add(i)
        r=rows[i]
        f.write(f"=== idx {i} ===\n")
        for k in ['book','h2','h3','section','t_hms','part','bvid','note']:
            if k in r: f.write(f"{k}: {r[k]}\n")
        f.write("quote: "+r['quote'].replace('\n','\\n')+"\n\n")
print(out,len(seen))
