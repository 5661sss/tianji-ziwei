import json,io,re,os,collections
base=r'D:\QoderWorkspace\ziwei-mingpan\data\third_party\nishi-notes\final\最终版'
src=r'D:\QoderWorkspace\ziwei-mingpan\data\third_party\nishi-repo\ziwei-doushu-main\docs\tianji-ziwei\entries.jsonl'
rows=[json.loads(l) for l in io.open(src,encoding='utf-8') if l.strip()]
def norm(s): return re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]','',s)
blocks=collections.defaultdict(list)
for part in range(1,50,2):
    fp=os.path.join(base,f'P{part:02d}.md')
    if not os.path.exists(fp) or os.path.getsize(fp)<100000: continue
    for line in io.open(fp,encoding='utf-8'):
        if not line.startswith('| <a name='): continue
        m=re.search(r'name="b(\d+)-s(\d+)".*?<br>(\d\d):(\d\d)[–-](\d\d):(\d\d)',line)
        if not m: continue
        cols=[c.strip() for c in line.strip().strip('|').split('|')]
        if len(cols)<6: continue
        b=int(m.group(1)); s=int(m.group(2)); t0=int(m.group(3))*60+int(m.group(4)); t1=int(m.group(5))*60+int(m.group(6))
        quotes=[norm(x) for x in re.findall(r'「([^」]+)」',cols[2])]
        blocks[(part,b)].append((s,t0,t1,cols[1],quotes,cols[2]))
def cov(i):
    r=rows[i]; part=r['part']; hh,mm,ss=[int(x) for x in r['t_hms'].split(':')]; sec=hh*3600+mm*60+ss
    q=norm(r['quote']); out=[]
    for (p,b),rs in blocks.items():
        if p!=part: continue
        t0=min(x[1] for x in rs); t1=max(x[2] for x in rs)
        if sec<t0-30 or sec>t1+30: continue
        pos=0; covered=0; used=[]; allfr=[]
        for s,a,z,typ,fr,text in rs:
            for f in fr:
                if len(f)<3: continue
                allfr.append(f)
                k=q.find(f,pos)
                if k>=0:
                    covered+=len(f); pos=k+len(f); used.append((f's{s}',f,a,z))
        ratio=covered/len(q) if q else 0
        out.append((ratio,b,t0,t1,used,allfr))
    out.sort(reverse=True)
    return out[:2],len(q)
pick=[40,58,64,65,101,137,355,478,496,506,555,639,689,698,701,741,843,921,944,977,978,1002,1064,1129,1162,1190,1326,1401,1510,1511,1512,1625,1652,1702,1705,1716]
outp=r'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_plus\work\match_quotes.txt'
with io.open(outp,'w',encoding='utf-8') as f:
    for i in pick:
        res,ln=cov(i); r=rows[i]
        f.write(f"=== {i:04d} p{r['part']:02d} {r['t_hms']} len={ln} ===\n")
        if not res: f.write("  no block\n"); continue
        for ratio,b,t0,t1,used,allfr in res[:1]:
            f.write(f"  b{b} {t0//60:02d}:{t0%60:02d}-{t1//60:02d}:{t1%60:02d} {ratio:.3f} covered={sum(len(x[1]) for x in used)}\n")
            f.write("  used: "+" / ".join(f"{x[0]}:{x[1]}" for x in used)+"\n")
print(Path(outp).read_text(encoding='utf-8') if False else io.open(outp,encoding='utf-8').read())
