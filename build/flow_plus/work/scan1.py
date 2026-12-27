import json,io,re,collections,os
src=r'D:\QoderWorkspace\ziwei-mingpan\data\third_party\nishi-repo\ziwei-doushu-main\docs\tianji-ziwei\entries.jsonl'
rows=[json.loads(l) for l in io.open(src,encoding='utf-8') if l.strip()]
print('total',len(rows))
print('parts',sorted(collections.Counter(r['part'] for r in rows).items()))
print('books',collections.Counter(r['book'] for r in rows).most_common())
print('h2',collections.Counter((r['book'],r['h2']) for r in rows).most_common(40))
cue='先|后|再|第一个|首先|最后|看完|再看|一定|必须|必看|兼|为主|为辅|只看|不看|不要|不必|不管|不论|例外|只有|千万|顺序|流程|优先|重点|为主|主星|副星|辅星|作用|模式|不能|不可以|千万'
pat=re.compile(cue)
hits=[(i,r) for i,r in enumerate(rows) if pat.search(r['quote'])]
print('cue hits',len(hits))
# stronger method cue
strong=re.compile('先看|先要|先找|先判|先定|先排|先起|先批|先讲|先给|先说|先问|先写|先画|首先|第一个|第一要|第一步|首先看|再看|再去看|然后再|最后|看完|其次|接下来|下一步|一定要|一定先|一定看|必须|务必要|不可以|不能用|不要看|不必看|不用看|只看|不看|为主|为辅|兼看|兼参|要以|为准|最重要|重点|优先|顺序|流程|例外|只有|唯独|千万|绝对不能|一定要')
sh=[(i,r) for i,r in enumerate(rows) if strong.search(r['quote'])]
print('strong hits',len(sh))
out=r'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_plus\work\strong_hits.txt'
with io.open(out,'w',encoding='utf-8') as f:
    for i,r in sh:
        q=r['quote'].replace('\n',' ')
        f.write(f"{i:04d} p{r['part']:02d} {r['t_hms']} s{r['section']} [{r['book']}/{r['h2']}/{r['h3']}] {q}\n")
print('written',out)
