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
def analyze(i):
    r=rows[i]; part=r['part']; hh,mm,ss=[int(x) for x in r['t_hms'].split(':')]; sec=hh*3600+mm*60+ss
    q0=r['quote']; q=norm(q0); mp=[j for j,ch in enumerate(q0) if re.match(r'[\u4e00-\u9fffA-Za-z0-9]',ch)]
    out=[]
    for (p,b),rs in blocks.items():
        if p!=part: continue
        t0=min(x[1] for x in rs); t1=max(x[2] for x in rs)
        if sec<t0-30 or sec>t1+30: continue
        pos=0; mask=[False]*len(q); used=[]
        for s,a,z,typ,fr,text in rs:
            for f in fr:
                if len(f)<3: continue
                k=q.find(f,pos)
                if k>=0:
                    for x in range(k,k+len(f)): mask[x]=True
                    used.append((s,f)); pos=k+len(f)
        best=(0,0); cur=None
        for idx,v in enumerate(mask+[False]):
            if v and cur is None: cur=idx
            if not v and cur is not None:
                if idx-cur>best[1]-best[0]: best=(cur,idx)
                cur=None
        out.append((sum(mask)/len(mask),b,t0,t1,used,best,mask,mp,q0))
    out.sort(reverse=True)
    return out[0] if out else None
ids=[40,58,64,65,101,137,355,478,496,506,555,639,698,701,741,843,921,944,977,978,1002,1064,1129,1162,1190,1326,1401]
f=io.open(r'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_plus\work\segments.txt','w',encoding='utf-8')
for i in ids:
    r=rows[i]; a=analyze(i)
    if not a: continue
    ratio,b,t0,t1,used,best,mask,mp,q0=a
    st,en=best; orig=q0[mp[st]:mp[en-1]+1]
    f.write(f"=== {i} p{r['part']:02d} {r['t_hms']} b{b} fullcov={ratio:.3f} longest={en-st}/{len(mask)} ===\nORIG: {orig}\n")
    if ratio>=0.6 and ratio<1.0:
        f.write("NOTCOVERED: "+''.join(ch for ch,v in zip(norm(q0),mask) if not v)+"\n")
f.close()
print(io.open(r'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_plus\work\segments.txt',encoding='utf-8').read())
