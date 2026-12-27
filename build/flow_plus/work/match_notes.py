import json,io,re,os,collections
base=r'D:\QoderWorkspace\ziwei-mingpan\data\third_party\nishi-notes\final\最终版'
src=r'D:\QoderWorkspace\ziwei-mingpan\data\third_party\nishi-repo\ziwei-doushu-main\docs\tianji-ziwei\entries.jsonl'
rows=[json.loads(l) for l in io.open(src,encoding='utf-8') if l.strip()]
def norm(s):
    return re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]','',s)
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
        typ=cols[1]; text=cols[2]; status=cols[4] if len(cols)>4 else ''
        b=int(m.group(1)); s=int(m.group(2)); t=(int(m.group(3))*60+int(m.group(4)),int(m.group(5))*60+int(m.group(6)))
        blocks[(part,b)].append((s,t,typ,text,status,line))
for k in blocks: blocks[k].sort()
def lcs(a,b):
    # return length,start in a
    la,lb=len(a),len(b)
    if la==0 or lb==0: return 0,0
    prev=[0]*(lb+1); best=0; end=0
    for i,x in enumerate(a,1):
        cur=[0]*(lb+1)
        for j,y in enumerate(b,1):
            if x==y:
                v=prev[j-1]+1; cur[j]=v
                if v>best: best=v; end=i
        prev=cur
    return best,end-best
def match(i):
    r=rows[i]; part=r['part']; t=r['t_hms']; hh,mm,ss=[int(x) for x in t.split(':')]; sec=hh*3600+mm*60+ss
    q=norm(r['quote'])
    res=[]
    for (p,b),rs in blocks.items():
        if p!=part: continue
        t0=min(x[1][0] for x in rs); t1=max(x[1][1] for x in rs)
        # loose overlap within 15s
        if sec+15<t0 or sec-15>t1: continue
        for sep in ['', '|']:
            text=norm(sep.join(x[3] for x in rs if x[2] in ('口述','指代','叠图','板书')))
            if q and q in text:
                return dict(full=True,b=b,ratio=1.0,lcs=len(q),t=(t0,t1))
        # single row concat each text weighted; use concatenated by time order
        text=norm(''.join(x[3] for x in rs))
        ln,st=lcs(q,text)
        res.append((ln/len(q) if q else 0,ln,b,(t0,t1),text[st:st+ln]))
    if not res: return dict(full=False,b=None,ratio=0.0,lcs=0,t=None)
    best=max(res,key=lambda x:x[0])
    return dict(full=False,b=best[2],ratio=round(best[0],3),lcs=best[1],t=best[3],anchor=best[4])
pick=[40,58,64,65,101,137,355,478,496,506,555,639,689,698,701,741,843,921,944,977,978,1002,1064,1129,1162,1190,1326,1401,1510,1511,1512,1625,1652,1702,1705,1716]
out=r'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_plus\work\match_report.txt'
with io.open(out,'w',encoding='utf-8') as f:
    for i in pick:
        m=match(i); r=rows[i]
        f.write(f"{i:04d} p{r['part']:02d} {r['t_hms']} qlen={len(norm(r['quote']))} -> {m}\n")
print(io.open(out,encoding='utf-8').read())
