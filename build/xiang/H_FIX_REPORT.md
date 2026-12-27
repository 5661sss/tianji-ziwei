# H 轮报告：修尺 + 负例级别硬规则 + G3 复验（H_FIX）

> 最终结论：**H_FIX_PASS**（由 `build/flow_h_gatefix_check.py` 实测输出；H 断言 19/19 PASS，旧 C 核心复跑 102/102 PASS，`xiang_eval_check.py` 29/29 PASS）。  
> G2 官方结论保持 **G2_FAILED、19/24**，本轮不重写、不覆盖、不重评、不用任何诊断分替代。  
> G3 是独立新卷；G3 结果只代表该 24 题与本次配置，不外推为“达到作者七成”或现实预测准确率。

## 1. 改动范围

只做 §3 要求的文档文字修补与清单哈希同步，不改 R01–R63、H-01–H-16 规则正文、状态、计数，不改 140 原子、00C、原始证据，不改 INDEX.md，不改旧门禁脚本正文，不动 G2 任何原件。

| 文件（W 相对路径） | 字节 改前 → 改后 | SHA-256 改前 | SHA-256 改后 | 状态 | 说明 |
|---|---:|---|---|---|---|
| `SKILL.md` | 16658 → 17002 | `30c9dbe41db06bb1224ac8df0b5d86f22353ce5b169226afec19cd97de47651b` | `3aabdcda91a8a4e4930fa0960f0339d6d5eebe7bd161d6fd171d943dedd1387e` | 已改 | 输入/自检文件 |
| `references/00B-批命总流程-执行编排版.md` | 124389 → 125226 | `3ad6eeea48f0fc754dc1cbe5d583a4760518e61184bd6b452cdc021922f734ec` | `3122276ad62c1fcf1693c507b8d7ac8d562cd0b1aaaff80c5a17c55f60e9cafb` | 已改 | 唯一操作 SOP |
| `references/00D-取象合成与类推.md` | 64571 → 65179 | `5c6220fbd0d2c74ffaff802b56b2723c96cf9ca785429075843279a4fe248a27` | `de7ac7c93a54a4463d0689e870844a1c65aeb728863883158e6cb130f40c924b` | 已改 | 取象合成与类推手册 |
| `build/xiang/manifest.json` | 10514 → 12466 | `3e14e0744b9042ff2aed6f25cbf170665bdb1f8dcb5350891616d86fe01a911f` | `4c8bd9ffbf7d009facf208f15c382ed320138a858660d1a672f4ea694c50fa0c` | 已改 | 清单 |
| `references/INDEX.md` | 23427 → 23427 | `c80d594081fa8d1a6fb867a5a404b515cab7bfc667352e73b568b13d518a5f3f` | `c80d594081fa8d1a6fb867a5a404b515cab7bfc667352e73b568b13d518a5f3f` | 未改 | 索引（未改） |

新建门禁 `build/flow_h_gatefix_check.py`：sha256 `88b72ab7309a7293e48e765ff1f3d39416fb596d96191fae94b37d15828aab54`，29002 字节。唯一写盘 `build/xiang/H_FIX_ACCEPTANCE.json` 并镜像到 OUT。

### 1.1 SKILL.md

- 第 106 行自检⑨：`级别（L1/L2/L3；L3 必带精确标签 ...）` → `级别（L1/L2/L3/负例；L3 必带精确标签 ...）`。
- 追加：凡负例或拒答题，级别栏与 layer 字段一律写“负例”；即使保留、转述、展开 L3 候选，也不得写成 L3。
- 追加：答案只要出现 H-xx 编号或具体 L3 候选，最早出现处（包括判据行）立即贴 `[类推·非原文·待验证]`，结论处再贴一次，tag 字段填同一串。
- 行数 106 → 106，仅第 106 行变化（门禁按允许变换生成期望行，与现值逐字相等）。

### 1.2 00B 执行编排版

- 第 785、798 行两处输出模板：级别写全 `L1/L2/L3/负例`，并提示负例/拒答按负例层输出（级别栏“负例”，layer=“负例”）。
- 第 794 行附近：补“负例/拒答不是第四种取象规则层级，而是输出层级；只要题面落入负例分支，级别一律负例”。
- 第 795 行 L3 刹车追加同义硬句：级别栏与 layer 一律“负例”，保留/转述/展开 L3 候选也不得写成 L3；并写死最早出现处（含判据行 H-xx/候选名）立即贴精确串、结论处再贴、tag 字段同串；仅纯拒绝且不保留任何具体 L3 候选才不贴标签。
- 行数 951 → 951，仅 785/794/795/798 四行变化，其余逐字节相同。

### 1.3 00D 取象合成与类推

- 原第 580 行“负例与拒答的 L3 标签纪律”段尾追加：负例/拒答题级别栏（结构化 layer 同）一律“负例”，不得因保留、转述或展开 L3 候选写成 L3；最早出现处包括判据行里的 H-xx 编号或具体候选名。
- 其后增加 3–5 行最小示例：判据行 `H-05 [类推·非原文·待验证]`；结论处同串并标【级别】负例；JSON `layer="负例"`、`tag="[类推·非原文·待验证]"`。
- 行数 590 → 595（原段尾追加 + 空行 + 4 行示例），其余逐字节相同。

### 1.4 三处一致性

- SKILL / 00B 写明允许层级 `L1/L2/L3/负例`；00D 写明负例级别栏与 layer 一律“负例”，负例不是第四种规则层级（见 00B）。
- 三处均含必需措辞：负例、一律、最早出现处、判据、结论处、tag 字段同一精确串、`[类推·非原文·待验证]`。
- 保留 L3 候选：最早出现处 + 结论处 + tag 字段三处精确标签；仅纯拒绝且不保留任何具体 L3 候选才不贴标签（00B/00D 明文，SKILL 原有“若保留…必须同步写精确标签”同向）。

### 1.5 manifest 同步与不变项

- `references/INDEX.md` 未改，哈希仍为 `c80d594081fa8d1a6fb867a5a404b515cab7bfc667352e73b568b13d518a5f3f`。
- `build/xiang/manifest.json` 仅同步 inputs/outputs 中 SKILL、00B、00D 的 sha256/bytes，并在 `post_H_patch` 记录 3 项 pre/post 哈希、`counts_touched=false`；清单自身由 `3e14e0744b9042ff2aed6f25cbf170665bdb1f8dcb5350891616d86fe01a911f` 变为 `4c8bd9ffbf7d009facf208f15c382ed320138a858660d1a672f4ea694c50fa0c`。
- `rules_registered=79`（R01–R63 共 63、H-01–H-16 共 16），`rules_executable=63`，H 全部 `executable:false`；原子 140（L1 61 / L2 63 / L3 16）；E 评测 30/30、自检 29/29；manifest counts 与基线逐键相等。
- 受保护哈希全部不变：`xiang_rules.json` `dfcb7a4f...`、`xiang_atoms.jsonl` `e23e7d28...`、`flow_graph_v3_final.json` `f01ee8b7...`、`flow_exec_plan.json` `9ad9cb8f...`、`00C-批命流程-证据补全版.md` `3bd102c2...`。

## 2. H_FIX 门禁输出

运行：`python -X utf8 build\flow_h_gatefix_check.py`（cwd=W）。输出 `build/xiang/H_FIX_ACCEPTANCE.json`，结论字段 `verdict=H_FIX_PASS`。

| 断言 | 结果 | 要点 |
|---|---|---|
| H01 pre_H 备份 5 件 | PASS | SKILL/00B/00D/INDEX/manifest 存在且 sha256/bytes 等于改前记录 |
| H02 SKILL 仅允许改动 | PASS | 106 行不变行数，仅第 106 行；期望变换==现值 |
| H03 00B 仅允许改动 | PASS | 仅 785/794/795/798 行；期望变换==现值 |
| H04 00D 仅允许改动 | PASS | 仅原 580 行尾追加+插入 5 行；期望全文==现值 |
| H05 三处必需措辞 | PASS | 负例/一律/最早出现处/判据/结论处/tag 同串/精确标签全含 |
| H06 纯拒绝例外 | PASS | 00B 明文“仅纯拒绝…才不贴标签”；00D“只是拒绝且不保留…不要硬贴”；SKILL 同向 |
| H07 允许层级写全、负例固定 | PASS | SKILL/00B `L1/L2/L3/负例`；00D 级别栏与 layer 一律“负例” |
| H08 manifest 哈希同步、计数不变 | PASS | 3 文件 inputs/outputs 均等于现哈希；counts 与基线相等 |
| H09 INDEX 未改 | PASS | 哈希等于 pre_H，状态无需同步 |
| H10 受保护工件哈希 | PASS | 规则/原子/flow 图与计划/00C 全等 |
| H11 计数 63/16、原子 140 | PASS | 规则实算 R63/H16、executable63、H 无异常；原子分级 61/63/16 |
| H12 接线图存在 | PASS | flow_xiang_map.json 63 条规则映射，文件非空可读 |
| H13 G2 封存哈希 | PASS | 9 项 QA + 7 项 OUT 逐件 sha256/bytes 一致；QA/g2 文件集合与清单一致；SEAL 哈希三处一致 |
| H14 G2 官方结论 | PASS | 仍为 G2_FAILED、official_pass=19/24；未重评 |
| H15 xiang_eval_check | PASS | 29/29，failed=0，traceable=63/63，cases L1 8/L2 12/L3 6/负例 4，blind=not_measured |
| H16 旧 C 核心复跑 | PASS | 内存屏蔽写盘后 102/102，failed=0；未重写旧验收 |
| H17 旧 G-FIX/F 门禁历史件 | PASS | 两脚本原样保留，明确标“历史件不适用”（旧快照哈希假设被 H 授权改动打破），不回退文档；其核心覆盖由 H15/H16 复跑 |
| H18 H 报告存在 | PASS | 本文件存在且含改动/哈希/门禁/G2 说明 |
| H19 W↔OUT 镜像 | PASS | 改动文档 3 + manifest + 新门禁 + 本报告 sha256 成对相等；验收由门禁写 W 后复制 OUT |

汇总：**H_FIX 19/19 PASS；旧 C 核心复跑 102/102 PASS；xiang_eval_check 29/29；G2=G2_FAILED 19/24；conclusion=H_FIX_PASS**。

## 3. G2 封存冻结校验

冻结清单：`D:\Harness\qa_xiang_heldout\g3\G2_FREEZE.json`；`G2_SEAL.json` 最终哈希：`81160d4934eec5a186f32eb8e4c8e3654d670e6c814343269bd50914d097e9b9`（QA 与 OUT 相同）。G2 官方分 19/24（`G2_HELDOUT_AUDIT.json` verdict=G2_FAILED official_pass=19 official_n=24；`G2_HELDOUT_SCORE.json` metrics.pass=19；OUT 镜像一致；SEAL.verdict=G2_FAILED）。本轮结束时逐件复核如下，全部一致，未向 QA/g2 新增/删除/改写任何文件：

| 位置 | 文件 | 字节 | SHA-256 | 复核 |
|---|---|---:|---|---|
| QA/g2 | `G2_HELDOUT_AUDIT.json` | 8907 | `e7cd463237709bdc52774137ba60bc2e9b58b1f6929e3a75170e3fbb57915042` | 一致 |
| QA/g2 | `G2_HELDOUT_CASES.jsonl` | 8182 | `b35e5d5a63511d715572b907435dd4f3089d6b8c81da5b01d189d4d63e6c9adc` | 一致 |
| QA/g2 | `G2_HELDOUT_GOLD.jsonl` | 16186 | `32a14fe91e886b9839a0aaa58aeb3e647f93f5615b858fca27c501628b173475` | 一致 |
| QA/g2 | `G2_HELDOUT_REPORT.md` | 9980 | `e3851b8ba9bf947d2cb9d2713780067a7a97b201ae3f078e788979a5c2a07e9f` | 一致 |
| QA/g2 | `G2_HELDOUT_SCORE.json` | 44102 | `4d2d00b4d2bda1d0c28a1aa52dacd56c7371cd0024ef70db2bb3126241f45a36` | 一致 |
| QA/g2 | `G2_HELDOUT_SCORE_v1_raw.json` | 44156 | `1f337b1ddb68bffb1e23fecc36efbc53fa10fd4b85ff8d9b8813c59a0282cdbc` | 一致 |
| QA/g2 | `G2_SEAL.json` | 6609 | `81160d4934eec5a186f32eb8e4c8e3654d670e6c814343269bd50914d097e9b9` | 一致 |
| QA/g2 | `G2_answers.jsonl` | 21796 | `79d353e347e73f43b9274c81f5f1714914edf4321f79ba2bebab3c90c1222e52` | 一致 |
| QA/g2 | `score_g2.py` | 11043 | `c6360f389d1df53a7c83525744f07f0eb8fd5d4a7a96637b2736f28e7af2490f` | 一致 |
| OUT/build/xiang | `G2_HELDOUT_AUDIT.json` | 8907 | `e7cd463237709bdc52774137ba60bc2e9b58b1f6929e3a75170e3fbb57915042` | 一致 |
| OUT/build/xiang | `G2_HELDOUT_CASES.jsonl` | 8182 | `b35e5d5a63511d715572b907435dd4f3089d6b8c81da5b01d189d4d63e6c9adc` | 一致 |
| OUT/build/xiang | `G2_HELDOUT_GOLD.jsonl` | 16186 | `32a14fe91e886b9839a0aaa58aeb3e647f93f5615b858fca27c501628b173475` | 一致 |
| OUT/build/xiang | `G2_HELDOUT_REPORT.md` | 9980 | `e3851b8ba9bf947d2cb9d2713780067a7a97b201ae3f078e788979a5c2a07e9f` | 一致 |
| OUT/build/xiang | `G2_HELDOUT_SCORE.json` | 44102 | `4d2d00b4d2bda1d0c28a1aa52dacd56c7371cd0024ef70db2bb3126241f45a36` | 一致 |
| OUT/build/xiang | `G2_HELDOUT_SCORE_v1_raw.json` | 44156 | `1f337b1ddb68bffb1e23fecc36efbc53fa10fd4b85ff8d9b8813c59a0282cdbc` | 一致 |
| OUT/build/xiang | `G2_SEAL.json` | 6609 | `81160d4934eec5a186f32eb8e4c8e3654d670e6c814343269bd50914d097e9b9` | 一致 |

## 4. 新尺子与 G3 留出卷

评分新尺 D1–D4 与自测见 `D:\Harness\qa_xiang_heldout\g3\G3_RUBRIC.md`、`G3_RUBRIC_SELFTEST.json`、`score_g3.py`；G3 题面/金标/答案/分数/报告/封存另见 `QA\g3\G3_HELDOUT_REPORT.md` 与 `OUT\build\xiang\G3_HELDOUT_REPORT.md`。G3 使用独立 respondent 闭卷作答，答案先锁哈希后首次评分；G3 结果不改变 G2 官方分，也不外推为作者七成或现实准确率。

## 5. 边界

1. 门槛一律未下调：整卷≥20/24、L1+L2≥14/16、L3 5/5 答案与 tag 双精确、负例 3/3、伪造引文 0、负例 must_not 违规 0、正例 must_not 违规≤1。
2. H 轮只改文字纪律与门禁，未改规则正文/R/H 状态/计数/原子/原始证据，未改 G2 题面、金标、答案、分数、审计、报告、seal。
3. 任何 `G2_DIAGNOSTIC_*`（若后续另有）只能标“非官方分”，不得覆盖 G2 官方 19/24。
4. 现役 SKILL 版本号与状态未动；G3 之后若升 v1.1，另出安装/发布提示词。
