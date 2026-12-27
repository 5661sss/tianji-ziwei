import json,io,re
src=r'D:\QoderWorkspace\ziwei-mingpan\data\third_party\nishi-repo\ziwei-doushu-main\docs\tianji-ziwei\entries.jsonl'
rows=[json.loads(l) for l in io.open(src,encoding='utf-8') if l.strip()]
strong=re.compile('先看|先要|先找|先判|先定|先排|先起|先批|先讲|先给|先说|先问|先写|先画|首先|第一个|第一要|第一步|首先看|再看|再去看|然后再|最后|看完|其次|接下来|下一步|一定要|一定先|一定看|必须|务必要|不可以|不能用|不要看|不必看|不用看|只看|不看|为主|为辅|兼看|兼参|要以|为准|最重要|重点|优先|顺序|流程|例外|只有|唯独|千万|绝对不能|一定要')
weak=re.compile('兼|为主|为辅|为重|为要|只看|不看|不要看|不必|不用看|不用管|不管|不论|例外|只有|千万|优先|重点|首先|第一|顺序|流程|先|后|再|然后|接着|最后|不能|不可|不要')
extra=[(i,r) for i,r in enumerate(rows) if weak.search(r['quote']) and not strong.search(r['quote'])]
print('weak-only',len(extra))
# narrower: bare兼 not兼看, 为主/为辅 etc plus methodology h2
sel=[]
for i,r in extra:
    q=r['quote']
    if re.search('兼|为主|为辅|为重|为要|只看|不看|不必|不用|不管|不论|例外|只有|千万|优先|重点|首先|顺序|流程|第一|不能|不可',q) or r['h2'] in ('批命顺序与原则','学习方法','总体观','关键命理观','三方四正与对宫借星','附：宫位看相对应'):
        sel.append((i,r))
print('narrow',len(sel))
out=r'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_plus\work\weak_hits.txt'
with io.open(out,'w',encoding='utf-8') as f:
    for i,r in sel:
        q=r['quote'].replace('\n',' ')
        f.write(f"{i:04d} p{r['part']:02d} {r['t_hms']} s{r['section']} [{r['book']}/{r['h2']}/{r['h3']}] {q}\n")
print(out)
