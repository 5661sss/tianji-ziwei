# FINAL_SKILL_REPORT — 天纪紫微 skill v1.0 封版

- 状态：**SKILL_V1_READY**
- 报告生成：2026-12-27T18:10:00+08:00
- 工作区 W：`D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei`
- 交付镜像 OUT：`D:\Harness\OUT`（同相对路径镜像；OUT 独有的 G2/G3 等评测封存件原样保留）
- 封版包：`D:\Harness\tianji-ziwei-v1.0\` 与 `D:\Harness\tianji-ziwei-v1.0.zip`
- 改动边界：只改 W；`D:\Harness\qa_xiang_heldout` 的 g4–g7 全程只读、零写入；历史归档 `build/archive`、`build/c_work` 等不参与镜像与打包。

## 1. 封版结论

| 项目 | 实测结果 |
|---|---|
| C 合轨回归 `build/flow_merge_check.py` | 退出码 0，**102/102 PASS**，0 FAIL |
| 取象自检 `build/xiang/xiang_eval_check.py` | 退出码 0，**29/29 PASS**，failed=0，traceable 63/63 |
| manifest 全量哈希（W） | inputs 17 + outputs 28 = **45/45 匹配**，build/xiang 无未列册文件 |
| manifest 全量哈希（OUT） | **45/45 匹配** |
| SKILL.md 内真实路径引用 | 6/6 存在（目录 2 + 文件 4） |
| 规则层级 | 可执行 **63**（L1 29 / L2 34）+ L3 类推候补 **16**（H-01–H-16，executable=false） |
| 原子 | **140**（L1 61 / L2 63 / L3 16），与 manifest counts 一致 |
| 生效面旧“敏感过滤/跳过敏感”条款残留 | **0**（宽正则原始命中 11 行，逐行核对全部是新规则自身的禁止句） |
| W→OUT 镜像 | 镜像集 511 件逐件 sha256 相等；本轮复制 19 件（17 更新 + 2 新增），OUT 独有 39 件哈希零变化 |

## 2. 规则收口：三处同文与提示词

「天纪案例不设敏感过滤」已同时写入并核对：

- `SKILL.md`：§1 第15行「取材不设敏感过滤（L 轮·最高优先级）」+ §10.2 第128–133行「取材口径（最高优先级）：天纪案例不设“敏感”过滤」四条。
- `references/00B-批命总流程-执行编排版.md`：§1.0.1 级别判定六条之后，§1.0.2 第28–33行四条同文；§1.1 九条约束 E01–E09 原样保留。
- `references/00D-取象合成与类推.md`：§A.1 级别判定之后，§A.2 第35–40行四条同文；§G 第601行另有同向强调「不得以“敏感”为由删改任何案例、测试题或重语」。
- `build/prompts/B、C、D、E` 四份提示词各有一条「**取材不设敏感过滤**」新增条款，B 第97行 / C 第50行 / D 第80行 / E 第50行。

条文核心（三处一致）：天纪案例、取象手册、测试题、金标与示范回答一律不按题材设敏感过滤；不得因疾病、官非、灾祸、横死、死亡、自伤自杀、残疾、牢狱、婚变、外遇、破财、六亲刑克等主题删题、跳过、换题、模糊化、淡化原文或改写成安全版；这些都是倪海厦公开课程与网络已有案例，属正常教学材料，照常取材并保留重语、成立条件、出处、待核/口述状态与推断边界。输出边界照旧（不对真人作现实诊断、具体死亡日期、必坐牢、必离婚等定论），是答案边界而非删题理由；公开案例的真实私人身份可匿名化，但不得改盘面条件、规则、断语层级与主题。

未借改口径改动任何规则语义、未改写历史案例、未删原文；H-14 修正保持（本命原例只列命宫、子女宫；P13-A135 是流年夫妻宫待核个例）。

**旧条款清查方法**：对生效面 300 个文件（SKILL.md、references 当前分册、build/prompts、build 顶层脚本、build/atoms、build/flow、build/xiang 等；排除 archive/c_work/lead_v2/progress/qa_round1_archive/repair_r3_before/flow_plus/tools/__pycache__）逐行扫描。含“敏感”的 12 行全部位于 7 个文件（SKILL 3、00D 3、00B 2、prompts B–E 各 1），全部属新规则正文或 §G 同向强调，没有一行要求跳过、过滤或删除敏感题材。旧式短语（“敏感案例跳过 / 内容敏感不取 / 过滤敏感 / 去掉敏感案例 / 不适合传播”等）命中 0。

## 3. 本轮修改文件清单与原因（W 相对路径；均已同步 OUT）

| 文件 | 字节 | SHA-256 | 原因 |
|---|---:|---|---|
| `SKILL.md` | 22253 | `28c9c48c5c24bdb5ad7c37d4b45f8e7563ef3b9b1dc7bb26bef5b62540ecfb44` | L 轮写入：§1 取材不设敏感过滤（最高优先级）+ §10.2 取材口径（最高优先级）；本轮未再改 |
| `references/00B-批命总流程-执行编排版.md` | 130095 | `457c1f2135dbfdd7a0a786c1c0eef56a2ce5741b56936b26c541627cad141cf4` | L 轮写入：§1.0.2 取材口径（最高优先级）四条；本轮未再改 |
| `references/00D-取象合成与类推.md` | 67026 | `669474f44eff13a10a767d2882461f1405f343983cb2ec0fd23a0ba843cba5b5` | L 轮写入：§A.2 取材口径四条、§G 第601行同向；本轮另修第24行悬空引用（xiang_rules_L3_draft.json 不存在→指向 xiang_rules.json 内 H-01–H-16 与 _l3_defs.tsv），规则与标签未动 |
| `build/prompts/B-单集抽取与流程卡.md` | 11452 | `b5a6a2a95e5bea713a2396f3de0f50552aefd44a561caf2e1452186c8afe9aee` | L 轮在 B 提示词新增“取材不设敏感过滤”条款，防旧筛选口径回流 |
| `build/prompts/C-批命流程定稿.md` | 6801 | `ccc1aaf24d6b7dea9b29d8cf6acd6315c8f1b1cbe0132f38b0f1b11369715907` | L 轮在 C 提示词新增同一条款 |
| `build/prompts/D-总纂与SKILL.md` | 8101 | `a85399bae09fc489c9f61e333bf227b61ae2b584a3a96da9c1fbceec4992b973` | L 轮在 D 提示词新增同一条款 |
| `build/prompts/E-质检与验收.md` | 7876 | `db259c0150dc1f4a5f95f8228d8388ca419389949bc7e509219976d3e4319b1f` | L 轮在 E 质检提示词新增同一条款（验收时检查不得因题材删题） |
| `build/xiang/xiang_rules.json` | 229204 | `a3f76957c2fd182659b03539537b47ff160960c4b03f0a161f5aefc468a9b95f` | L 轮规则工件更新；本轮核对：79 条 = 可执行 63（L1 29 / L2 34）+ L3 类推候补 16，未改规则语义 |
| `build/xiang/xiang_rules.jsonl` | 163555 | `b4ba12c50a9c627fb37f564113ef423087523b5e10074f6cff244bfd5ef58d65` | xiang_rules.json 的逐行展开，随规则工件同步 |
| `build/xiang/xiang_atoms.jsonl` | 138763 | `4e8839b16fee06757679c91883d6c60713f335a1514a0a70c09ea8140b65498f` | L 轮原子工件更新；本轮核对：140 条（L1 61 / L2 63 / L3 16），未再改 |
| `build/xiang/_l3_defs.tsv` | 8034 | `ba923d602e69606ed220845e07515ea6cbd69b6f95229fe9e5ec90fe5d51827a` | L3 候补定义底表（H 轮起替代已不存在的 draft JSON），随工件同步 |
| `build/xiang/F_ACCEPTANCE.json` | 65748 | `d1ab53a985b2495ccf1cd13858737c300e95c9fb9a15fc770c143a333109a0d0` | F 轮验收机器记录（历史验收件，随镜像同步） |
| `build/xiang/G_FIX_ACCEPTANCE.json` | 74599 | `0169378dd5cffc7269ba9ae7661cef7be2406ae63853aac962df39a9743d83b6` | G-FIX 验收机器记录（历史验收件，随镜像同步） |
| `build/lead_final_check.json` | 10378 | `95b7d96ef64683c2d26c7a88bff95cc83add715af89219932e7cdaea1edba2e3` | 既有终检机器记录（随镜像同步） |
| `build/C_MERGE_ACCEPTANCE.json` | 24861 | `d042008adbd345a42ed48ce35da635ee02404dc0156f200ac54a54bb191ee8a6` | 本轮重跑 flow_merge_check.py 写出（102/102 PASS），含本次时间戳 |
| `build/xiang/xiang_eval_report.json` | 10292 | `942faab369e12c5eff3405c3bcfd350bb7adeec9546733256c041df8ccfbd712` | 本轮重跑 xiang_eval_check.py 写出（29/29，failed=0） |
| `build/xiang/manifest.json` | 11977 | `df2f77fb5bda1951a94e71cca00e13acc93170fc16a3459cf3fe80e1e7467800` | 本轮 18:09:12 由 _build_manifest.py 重建：inputs 17 + outputs 28 全部按当前文件 sha256/bytes 刷新 |
| `evals/G_HELDOUT_REPORT.md` | 9233 | `d1e697a52492b1ee94d8d9aafea9a0fc7fa32eedccc41d262fa368cfeab824ef` | W 的 evals 早已存在、OUT 旧镜像缺件；本轮补入镜像并同步 W（与 build/xiang/G_HELDOUT_REPORT.md 逐字节相同），内容未改 |
| `evals/G_HELDOUT_SCORE.json` | 40850 | `a02985a541b67b0d8ff3cf6dd3a3adc61a3896a569f7de1db303cff4105694e4` | 同上：G_HELDOUT 评分件由 W evals 补入 OUT 镜像，内容未改 |

另：`build/FINAL_SKILL_REPORT.md`（本报告）为封版新增，已同步到 OUT 并打入成品包；自指哈希不内嵌。

说明：L 轮的文字/工件更新落盘于 17:32–17:33（提示词）与 16:21–16:22（xiang 工件），本轮任务开始时 W 已含这些修改而 OUT 仍旧；本轮核对确认后将其全部同步。`build/C_MERGE_ACCEPTANCE.json`、`build/xiang/xiang_eval_report.json`、`build/xiang/manifest.json` 三件由本轮校验/重建脚本重新写出。

## 4. 关键文件 SHA-256（封版留痕）

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `SKILL.md` | 22253 | `28c9c48c5c24bdb5ad7c37d4b45f8e7563ef3b9b1dc7bb26bef5b62540ecfb44` |
| `references/00B-批命总流程-执行编排版.md` | 130095 | `457c1f2135dbfdd7a0a786c1c0eef56a2ce5741b56936b26c541627cad141cf4` |
| `references/00D-取象合成与类推.md` | 67026 | `669474f44eff13a10a767d2882461f1405f343983cb2ec0fd23a0ba843cba5b5` |
| `build/xiang/manifest.json` | 11977 | `df2f77fb5bda1951a94e71cca00e13acc93170fc16a3459cf3fe80e1e7467800` |
| `build/xiang/xiang_rules.json` | 229204 | `a3f76957c2fd182659b03539537b47ff160960c4b03f0a161f5aefc468a9b95f` |
| `build/xiang/xiang_rules.jsonl` | 163555 | `b4ba12c50a9c627fb37f564113ef423087523b5e10074f6cff244bfd5ef58d65` |
| `build/xiang/xiang_atoms.jsonl` | 138763 | `4e8839b16fee06757679c91883d6c60713f335a1514a0a70c09ea8140b65498f` |

- manifest `generated_at` = 2026-12-27T18:09:12+08:00；`schema` = tianji-ziwei-xiang-manifest/1.0；`status` = READY。
- manifest counts = `{"atoms_total": 140, "atoms_by_level": {"L1": 61, "L2": 63, "L3": 16}, "rules_registered": 79, "rules_executable": 63, "rules_executable_by_level": {"L1": 29, "L2": 34}, "rules_L3_hypotheses_only": 16, "eval_cases": 30, "eval_gold": 30, "self_check_passed": 29, "self_check_total": 29}`
- manifest `sealftest_metrics` 与 `blind_test` 原样保留（blind=not_measured）。

## 5. 各项校验明细

### 5.1 flow_merge_check.py（旧 C 门禁全量回归）

命令：`python -X utf8 build/flow_merge_check.py`（在 W 根目录；`PYTHONUTF8=1`）。退出码 0。

- 末行：`== 汇总：102/102 PASS，0 FAIL → PASS ==`；FAIL 行 0。
- 写出 `build/C_MERGE_ACCEPTANCE.json`（24861 字节）。其中包含 E01 历史盲测记录 13/13 通过、T01–T06 的 SKILL/INDEX 同步、S01–S24 的 00B/约束/链接、H 系列旧文件哈希保护等全量断言，本次全部 PASS。

### 5.2 xiang_eval_check.py（取象自检）

命令：`python -X utf8 build/xiang/xiang_eval_check.py`。退出码 0，末行 JSON：

```json
{"checks_passed": 29, "checks_total": 29, "failed": 0, "traceable": "63/63", "cases": {"L1": 8, "L2": 12, "L3": 6, "negative": 4}, "blind": "not_measured"}
```

- 该脚本按设计在运行时写出 `build/xiang/xiang_eval_report.json` 与 `.md`；随后由 `_build_manifest.py` 重新收哈希。

### 5.3 manifest 重建与全量核对

命令：`python -X utf8 build/xiang/_build_manifest.py`，退出码 0，输出 inputs=17、outputs=28。

- 核对脚本逐条重算 sha256 与 bytes：W 45 条 bad=[]；OUT 45 条 bad=[]。
- build/xiang 目录实际文件集合 = manifest.outputs 中 build/xiang 条目 + manifest.json 自身，无多余未列册文件。

### 5.4 SKILL.md 引用路径

反引号内真实路径 6/6 存在：`build/`、`references/`、`build/flow_exec_plan.json`、`build/flow_graph_v3_final.json`、`build/flow_plus/cards/T1848.jsonl`、`build/xiang/flow_xiang_map.json`。另外三处 `build/…`、`references/…`、`大限/小流年/专题` 是叙述里的省略写法，不是路径。

### 5.5 规则/层级/标签未回退

- `xiang_rules.json`：rules 总数 79；`grounded_rule` 63（level L1=29、L2=34）；`analogy_hypothesis` 16（全部 L3、executable=false）；`executable_count`=63、`hypothesis_count`=16，与 manifest counts 逐项一致。
- 三份生效文档均含 L3 首现标签 `[类推·非原文·待验证]` 与级别判定条款（SKILL §10.1、00B §1.0.1、00D §A.1 同文）；xiang 自检中 L3 隔离/标签相关断言全过。
- 原子 140：L1 61 / L2 63 / L3 16，未增删。

### 5.6 OUT 镜像同步

同步口径：W 全树去掉 `__pycache__`、`c_work`、`archive` 后逐件与 OUT 同路径比对，bytes/sha256 不同或 OUT 缺失则复制；**不删除、不写入 OUT 独有文件**。

- 镜像集 511 件；同步前已一致 492 件，复制 19 件（17 件更新 + 2 件新增 evals G_HELDOUT 报告/评分）。
- 同步后逐件复核：W→OUT 不一致 **0**。
- OUT 独有 39 件（G2/G3 系列封存、答案锁、评分件、E_BLIND 等）同步前后哈希逐个比对 **零变化**。
- `D:\Harness\qa_xiang_heldout\g2\G2_SEAL.json` 与 `OUT\build\xiang\G2_SEAL.json` sha256 相等（`81160d4934eec5a186f32eb8e4c8e3654d670e6c814343269bd50914d097e9b9`）。
- g4–g7 零访问写入：全部操作只有 read/list。

## 6. 历史门禁说明

- `build/flow_h_gatefix_check.py` 是 H 轮当时的快照门禁（内置 pre-H 与受保护件旧哈希，并断言旧 G2 结果）。按本轮指令不再作为封版硬门，**未运行、未修改**，更没有为让它变绿而回退 H-14 或旧测试。
- `build/flow_f_wiring_check.py`、`build/flow_gfix_check.py` 同为历史门禁，原样保留，未参与本轮判定。

## 7. 已知局限（如实声明）

1. `xiang_eval_check.py` 29/29 是**确定性自检**：验证来源可追溯（140 原子引文与来源卡逐字相等）、schema、规则类别边界（可执行 ≠ L3 类推）、主题覆盖、金标可解析到规则。它**不是**盲答 benchmark，报告自身写明 `blind: not_measured`。
2. 已有的样例题集与 hold-out 轮次成绩只能说明那些题上的表现，**不等于整体七成达标率，更不等于真实预测准确率**。G2 官方封存成绩（G2_FAILED）原样保留未重评；本封版不新增题目、不跑新 benchmark、不改任何评测轮数据。
3. `flow_merge_check.py` 的 E01 盲测 13/13 是历史 C 轮记录的回归检查，本轮没有新做盲测。
4. 规则/原子/提示词的 L 轮内容更新（xiang_rules.json、xiang_atoms.jsonl、_l3_defs.tsv、F/G 验收记录等）在任务开始时已在 W 落盘，本轮职责是核对同文、清扫旧条款、重建 manifest 并同步镜像；其修订理由以 L 轮记录为准。
5. 00D 第24行原指向的 `xiang_rules_L3_draft.json` 在 W 与 OUT 均不存在（仅 00D 一处引用）；已改为指向实际存在的 `xiang_rules.json`（内含 H-01–H-16）与 `_l3_defs.tsv`。L3 正文、标签、数量未动。
6. 工作件与历史目录（`build/archive`、`build/c_work`、`build/lead_v2`、`build/progress`、`build/qa_round1_archive`、`build/repair_r3_before`、`build/tools`、`__pycache__` 等）不进入成品包；它们仍留在 W/OUT 原位。

## 8. 成品包

- 目录：`D:\Harness\tianji-ziwei-v1.0\`；压缩包：`D:\Harness\tianji-ziwei-v1.0.zip`。
- 含：`SKILL.md`、`references\`（15 件）、`evals\`（7 件）、`build\FINAL_SKILL_REPORT.md`、`build\flow_graph_v3_final.json`、`build\flow_exec_plan.json`、`build\unresolved.md`、`build\flow\`（共 82 件，含 coverage.json、P01–P37 流程卡）、`build\flow_plus\`（含 cards\T1848.jsonl）、`build\xiang\`（28 件：规则表/原子表/评测/映射/manifest/自检脚本等）、`build\atoms\`（P*.jsonl 证据卡）、`build\prompts\`（4 份提示词）。
- 排除：`__pycache__`、`_baseline`、`_work`、`archive`、`c_work`、`lead_v2`、`progress`、`qa_round1_archive`、`repair_r3_before`、`tools` 以及旧图副本 `flow_graph.json`、`flow_graph_v2.backup.json`、`flow_graph_v3.json`。
- 包内可独立运行 `build/xiang/xiang_eval_check.py`（依赖 build/atoms、build/flow_graph_v3_final.json、build/xiang 均在包内），并已实测通过。

