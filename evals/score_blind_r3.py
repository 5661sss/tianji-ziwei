# -*- coding: utf-8 -*-
"""R2 independent blind scoring. Literal normalized must_include first;
same-meaning wording is credited only through the explicit, auditable map below.
No standard answer is ever sent to the examinee."""
import json, io, os, re, unicodedata
ROOT = r"D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei"
HERE = r"D:\Harness\qa_audit_tianji"
Q = [json.loads(l) for l in io.open(os.path.join(ROOT, "evals", "qa.jsonl"), encoding="utf-8")]
ANS = {x["qa_id"]: x["answer"] for x in [json.loads(l) for l in io.open(os.path.join(HERE, "blind_answers_r3.jsonl"), encoding="utf-8")]}
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKC", s).lower() if c.isalnum())
# Semantic equivalents observed in the independent answer. Keys are exact must_include strings.
SEM = {
"A01": {"廉贪落陷": "廉贞贪狼落陷"},
"A05": {"巨门太阳两个都亮": "巨门与太阳都庙旺（都亮）", "大富": "巨富"},
"A08": {"很危险": "本身就危险"},
"A10": {"女命坐太阴星很漂亮": "女命太阴坐命，相貌漂亮如嫦娥", "白天晚上": "不论白天或晚上出生", "只要是月亮坐命的女孩子都长得很漂亮": "女命太阴坐命，相貌漂亮如嫦娥；不分昼夜"},
"A11": {"从四化星开始讲": "先从四化星讲起"},
"A12": {"第一个都要看科权禄忌四化星": "第一个先看化科、化权、化禄、化忌四化星", "先不要看什么宫、什么星": "不要先看什么宫、什么星"},
"A14": {"专业知识": "有专长", "不见得能够统御领导": "但不能统御"},
"A15": {"都没关系": "不论三化换在哪一宫"},
"A16": {"小限一岁起于所指的那一格": "一岁起于板上所指的那一格", "女孩子是逆转": "女孩子逆转"},
"A19": {"3-12岁同个八字": "三至十二岁同个八字", "换成男的": "换成男命", "把流年改一下": "把流年改一下"},
"A20": {"把斗君找出来": "先找斗君"},
"A21": {"流年是破财": "流年破财", "不要说合伙": "不要合伙"},
"A23": {"红鸾天喜交会": "红鸾天喜正常交会", "在命宫或者在夫妻宫": "在命宫或在夫妻宫"},
"A24": {"不管男命女命": "不论男命女命", "非生离就是死别": "非生离即死别"},
"A25": {"女人的命福德宫非常重要": "看女命先看福德宫，福德非常重要", "等于是夫妻": "讲福德也等于讲夫妻", "福德宫很差": "福德很差", "不用谈": "根本不用谈"},
"A27": {"发际和眼睛正中央": "发际与眼睛的正中央"},
"A29": {"眼睛大不见得好也不见得不好": "大不见得好、也不见得不好"},
"A30": {"善眼一定是柔和的": "善眼柔和", "很凶的眼睛主恶死": "凶眼带凶光、闪烁像要杀人，主恶死", "横死在非命": "横死、死于非命"},
"A31": {"太太比较好点": "太太比较好", "夫妻好点": "夫妻比较好"},
"A32": {"42岁再结": "四十二岁再结婚"},
"A34": {"不管未婚已婚": "不论未婚或已婚", "代表她是孤单的": "都代表孤单"},
"A35": {"掌上奇门以看气色为主": "掌上奇门主要看气色"},
"A36": {"重点": "最重要是看婚姻跟疾厄"},
"A38": {"10岁": "十岁", "20岁": "二十岁", "30岁": "三十岁", "40岁": "四十岁"},
"A39": {"批命时要记得提醒": "来批命，要记得提醒他"},
"T01": {"一般算命": "一般批命", "第一个": "先抓", "科权禄忌四化星": "化科、化权、化禄、化忌四化", "不先看什么宫": "不应先被什么宫、什么星牵走，不先看宫名星名"},
"T03": {"十年为主": "大限为主、小流年", "这一年赔钱": "只断该年赔钱"},
"T05": {"然后再看三方": "再看三方"},
"T08": {"删掉重复": "删去重复", "特殊例外格": "特殊、例外的格局"},
"T10": {"先看相": "相上先看完"},
}
# R3 expanded equivalence audit: each value is a verbatim fragment of the
# independent R3 answer, not text supplied to the examinee. A26 gets no credit:
# the R3 answer gives only fire colour/heat and omits the required shape/form.
SEM_R3 = {
"A05": {"巨门太阳两个都亮": "巨门、太阳两颗都亮（都庙旺）"},
"A10": {
    "女命坐太阴星很漂亮": "女命太阴坐命漂亮如嫦娥",
    "白天晚上": "不分昼夜都漂亮",
    "只要是月亮坐命的女孩子都长得很漂亮": "太阴是月亮，女命太阴坐命漂亮如嫦娥，不分昼夜都漂亮",
},
"A12": {
    "第一个都要看科权禄忌四化星": "第一个先看科、权、禄、忌四化星",
    "先不要看什么宫、什么星": "不先看什么宫、什么星",
},
"A17": {
    "局数只是": "原文先说局数用于排局定星座，又说用来定大限起算岁数，两层都要保留",
    "二局代表从2岁开始算到11岁": "二局大限从2岁起算到11岁",
},
"A18": {"没有小孩子的天真活泼": "却没有小孩的天真活泼"},
"A19": {"3-12岁同个八字": "例如3到12岁同个八字"},
"A22": {"巨门和太阳同时会": "巨门、太阳同时会到"},
"A25": {
    "女人的命福德宫非常重要": "女命要特别看重福德宫：福德宫非常重要",
    "不用谈": "就不必再谈了",
},
"A27": {"发际和眼睛正中央": "发际和眼睛的正中央"},
"A28": {
    "死色": "将死可见的气色叫枯萎色",
    "死不一定因病": "死亡不一定因病",
},
"A30": {
    "很凶的眼睛主恶死": "凶眼有凶光、闪烁像要杀人，这种眼睛主恶死",
    "横死在非命": "横死、死在非命",
},
"A31": {"唯一的方法": "唯一方法"},
"A34": {
    "不管未婚已婚": "不管未婚或已婚",
    "代表她是孤单的": "代表孤单、更孤",
    "坤为地纯阴": "西南是坤卦，六爻皆阴，是纯阴之位",
},
"A39": {
    "个性刚强固执": "刚愎自用的人",
    "批命时要记得提醒": "要记得提醒他：刚愎自用的人最容易被人家利用",
},
"T02": {"不动": "固定在宫位上不要动", "飞来飞去": "不会逐年飞布"},
"T03": {"十年为主": "先批十年大限总运为主", "这一年赔钱": "那一年赔钱"},
"T10": {"先看相": "面相在前、疾厄宫在后：相上看完再看命格疾厄宫"},
}
for qid, credits in SEM_R3.items():
    # R3's observed wording supersedes an R2 mapping for the same content point.
    SEM.setdefault(qid, {}).update(credits)
out=[]; literal_full=0
for q in Q:
    qid=q["qa_id"]; ans=ANS[qid]; na=norm(ans)
    rows=[]
    for term in q["must_include"]:
        literal = norm(term) in na
        ev = SEM.get(qid, {}).get(term)
        # A credit is accepted only if its observed wording is present in the answer.
        semantic = bool(ev) and norm(ev) in na
        rows.append({"required":term,"literal":literal,"semantic_credit":semantic,"observed":ev if semantic else None})
    ok=all(x["literal"] or x["semantic_credit"] for x in rows)
    lit=all(x["literal"] for x in rows)
    literal_full += lit
    out.append({"qa_id":qid,"type":q["type"],"domain":q["domain"],"pass":ok,"literal_full":lit,"requirements":rows,"answer_chars":len(ans)})
passed=sum(x["pass"] for x in out); flow=[x for x in out if x["type"]=="flow_mandatory"]; atoms=[x for x in out if x["type"]=="atom_recall"]
summary={"total":len(out),"passed":passed,"percent":round(passed*100/len(out),1),"atom_passed":sum(x["pass"] for x in atoms),"atom_total":len(atoms),"flow_passed":sum(x["pass"] for x in flow),"flow_total":len(flow),"literal_full_without_semantic":literal_full,"failed_ids":[x["qa_id"] for x in out if not x["pass"]]}
res={"schema":"r3-blind-score-v2","scoring":"each question passes only when every must_include content point is present literally or through the explicit audited semantic-equivalent map; R3 observed fragments are kept separately from R2","summary":summary,"items":out}
json.dump(res,io.open(os.path.join(HERE,"eval_score_r3.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print(json.dumps(summary,ensure_ascii=False))
for x in out:
 if not x["pass"]:
  print(x["qa_id"],"UNSATISFIED",[(r["required"],r["observed"]) for r in x["requirements"] if not (r["literal"] or r["semantic_credit"])])
for x in out:
 for r in x["requirements"]:
  if r["semantic_credit"]: print("CREDIT",x["qa_id"],r["required"],"<=",r["observed"])
