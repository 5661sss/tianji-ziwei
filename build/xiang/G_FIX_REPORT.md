# G-FIX 报告 · 负例 L3 标签纪律修补与门禁

- 轮次：G-FIX（修补轮）；日期：2026-12-27
- 工作区：`D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei`
- 验收件：`build/xiang/G_FIX_ACCEPTANCE.json`（由 `build/flow_gfix_check.py` 写出）
- 历史件：`build/xiang/F_ACCEPTANCE.json`、`build/xiang/F_WIRING_REPORT.md`、`build/flow_f_wiring_check.py`、G1 报告/分数/题面/黄金/答卷全部原样保留，本轮不重写、不运行旧 F 门禁。

## 结论

G1 现役 F 臂 23/24，唯一失分题 H24 为负例（主规则 H-04 / P17-A153 / P03-A110）：停止结论与内容要点均正确，但答案只写了“L3类推/待验证假设”，没有写出精确串 `[类推·非原文·待验证]`，`tag` 字段为空，按 G1 门禁「负例 3/3」判负。这是负例中保留/提及 L3 候选时的标签纪律缺口，不是规则内容或取象错误。本次只做三处最小文字修补：在 00D §F 统一停点段后新增「负例与拒答的 L3 标签纪律」段；在 00B §5.1「L3 刹车」条末尾追加同义一句；在 SKILL §8 自检⑨末尾追加同义一句。未改 R01–R63 / H-01–H-16 任一规则正文、140 原子、00C、00–10 册、接线图与所有计数；未改 G1 的 H24 答案、黄金或任何旧报告。本轮结论仅覆盖门禁修补；G2 全新卷另行评分。

## 改动文件清单

| # | 文件（W 相对路径） | 行数 前→后 | 字节 前→后 | pre_GFIX sha256 | post sha256 | 改法 |
|---|---|---|---|---|---|---|
| 1 | SKILL.md | 106→106 | 16506→16658 | 3b324eefd8dc007ac37ef1e4641cf489168f90e120684157ee27f9f8f47fb248 | 30c9dbe41db06bb1224ac8df0b5d86f22353ce5b169226afec19cd97de47651b | 仅第 106 行（§8 自检⑨）末尾追加一句 |
| 2 | references/00B-批命总流程-执行编排版.md | 951→951 | 124198→124389 | 8f0a25bfcdbf86c6949706ee78d078dfa0029cdffa06b8cab6f5121ea4c88b14 | 3ad6eeea48f0fc754dc1cbe5d583a4760518e61184bd6b452cdc021922f734ec | 仅第 795 行（§5.1「L3 刹车」条）末尾追加同义一句 |
| 3 | references/00D-取象合成与类推.md | 588→590 | 64058→64571 | f49bbf7f93f1cd114609cc805fb75a4afef7159a365c8252f61b61693dee13cd | 5c6220fbd0d2c74ffaff802b56b2723c96cf9ca785429075843279a4fe248a27 | §F 统一停点段（原第 578 行）与其后空行之后，插入第 580 行标签纪律段 + 第 581 行空行；原第 580 行起整体下移 2 行 |
| 4 | build/flow_gfix_check.py | 新增 538 行 | — → 51181 | — | c232c5cb5f41a244917ae3407b507ae3a08a31579491ec10eb6ea73c631fb085 | 由 flow_f_wiring_check.py 复制后定向更新为新门禁 |
| 5 | build/xiang/G_FIX_REPORT.md | 新增 | — | — | 见 G_FIX_ACCEPTANCE.json `report.sha256`（门禁运行时记录） | 本报告 |
| 6 | build/xiang/G_FIX_ACCEPTANCE.json | 新增 | — | — | 见同步校验记录（不写入自身） | 门禁运行输出 |
| 7 | build/archive/pre_GFIX/ 5 件 | 备份 | 同 pre 值 | 同 pre 值 | 等于各自 pre_GFIX sha256 | SKILL/INDEX/00B/00D/manifest.json 动刀前快照 |

未改（校验一致）：references/INDEX.md（c80d5940…a5f3f）、build/xiang/manifest.json（3e14e074…a911f）、pre_GFIX 5 件备份（哈希=动刀前值）、受保护文件 53/53（W 原件 51 项 + 仅 OUT 的 E 报告 2 项，含旧 F 门禁/F 验收/F 报告/G 轮报告与分数）、G1 盲测区 7 件（题面/黄金/报告/分数/seal/两臂答卷）。基线复核：旧 C 核心门禁复跑 102/102 PASS；xiang_eval_check 复跑 29/29。

## diff

### 00D-取象合成与类推.md（仅新增 2 行，其余 0 变化）

插入位置：原第 578 行 `**统一停点**：…⑤来源仍待核 → 保留争点，不升定论。` 之后隔一空行（新第 579 行），新增：

- 新第 580 行：
  `**负例与拒答的 L3 标签纪律**：负例题或拒答题中，只要答案保留、转述或展开任何 L3 类推候选（含 H-xx 候选内容），必须在 answer 中首次出现处及结论处逐字写出 \`[类推·非原文·待验证]\`，并在结构化输出的 \`tag\` 字段填同一精确串；不得因 layer=负例 而留空，不得用“L3类推”“待验证假设”“类推待验证”等变体替代。若整段只是拒绝且不保留任何具体 L3 候选，则不要硬贴标签。`
- 新第 581 行：空行。

门禁复核：`GF05b2-00D-diff-vs-pre_GFIX-only-insert` = 相对 pre_GFIX 仅新增第 580/581 行，其余逐行相同；`GF04` = 相对 pre_F 的允许变化仅为 F 轮 3 行状态（pre_F 第 3、13、587 行；现文件第 3、13、589 行）+ 本轮 2 行插入，期望全文与现值逐行相等。

### 00B-批命总流程-执行编排版.md（第 795 行尾部追加）

原文末尾：`…与主结论相反时保留主结论、弃用该 L3。`

追加后缀（原行末直接拼接，无换行）：`**负例/拒答亦同**：提及或保留 L3 候选时，answer 与 tag 双处精确标签（\`[类推·非原文·待验证]\`），负例层不得留空；纯拒绝且不展开候选除外。`

门禁复核：`GF05c-00B-L3-brake-tail` = 相对 pre_GFIX 仅第 795 行变化，且新行 == 旧行 + 后缀。该行总长较长，故此处仅列后缀；正文见 W 文件第 795 行与验收件 `diff_00B.append_suffix`。

### SKILL.md（第 106 行尾部追加）

原文末尾：`…不造日期、不诊断真人。`

追加后缀：`负例/拒答中若保留 L3 候选，answer 与 tag 字段也必须同步写精确标签 \`[类推·非原文·待验证]\`，不得留空或用缩写。`

门禁复核：`GF05c2-SKILL-selfcheck9-tail` = 相对 pre_GFIX 仅第 106 行变化，且新行 == 旧行 + 后缀。见验收件 `diff_SKILL.append_suffix`。

三处口径一致性 `GF05d`：负例/拒答只要保留、转述或展开（00B 措辞：提及或保留）L3 候选，answer 与结构化 `tag` 双处均须同一精确串 `[类推·非原文·待验证]`；`layer=负例` 不得留空；不得用“L3类推 / 待验证假设 / 类推待验证 / 缩写”等变体；纯拒绝且不保留任何具体 L3 候选时不硬贴标签。

## 门禁结果

命令：`python -X utf8 D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\build\flow_gfix_check.py`

| 项 | 结果 |
|---|---|
| G-FIX 断言 | 35/35 PASS（GF01, GF02, GF02b, GF03, GF03b, GF04, GF05, GF05b2, GF05b, GF05c, GF05c2, GF05d, GF06–GF28） |
| 旧 C 核心门禁内存复跑（屏蔽其唯一写 C_MERGE_ACCEPTANCE.json 语句） | 102/102 PASS |
| xiang_eval_check.py 复跑 | 29/29 PASS（failed=0，traceable=63/63；L1 8 / L2 12 / L3 6 / negative 4；blind=not_measured） |
| 合计 | 35/35（另旧 C 核心 102/102、xiang_eval 29/29）；以 `G_FIX_ACCEPTANCE.json.summary` 为准 |
| 结论 | G_FIX_PASS |

关键断言明细（PASS）：GF01 pre_GFIX 备份 5 件；GF02 修改 3 件 post≠pre；GF02b INDEX/manifest 未动；GF03 受保护 53/53；GF03b G1 封存 7/7；GF04 00D 期望全文==现值；GF05 状态短语；GF05b2 00D 仅插入 2 行；GF05b 标签纪律关键词齐全；GF05c 00B 仅 795 行；GF05c2 SKILL 仅 106 行；GF05d 三处一致；GF06–GF13 接线图 63 规则 + 16 L3（executable=false）不变；GF14–GF20 00B §5.1 接线、L3 刹车、六步链、模板、反查表 27 行、原八步保留；GF21–GF23 SKILL/INDEX 接线；GF24 指向 00D/接线图/F 与 G_FIX 门禁/报告/pre_F/pre_GFIX 的目标均存在；GF25 xiang_eval 29/29；GF26 旧 C 102/102；GF27 镜像一致（见下）；GF28 报告完整。

过程记录：生成器首次运行因副本遗漏 `PRE_F_DIR` 常量报 NameError（退出 2），补常量后重跑；第二次运行 31/35，4 项 FAIL 中 GF27/GF28 为镜像与报告尚未产出（预期），GF05 为门禁取错 00D 末行索引（0 基索引：文件末行为空行，插入后状态行应在 new_d[588]，先前误取 new_d[586] 与 new_d[589]），修正后重跑得 35/35。旧 F 门禁不修改：其 F04 断言「00D 仅 3 行状态变化」按设计不再适用于本轮之后的 00D；本门禁只宣称预注册的允许变化形状（3 行状态 + 2 行插入）与全部历史哈希不变，不宣称旧 F 门禁原样全过，也不重写 F_ACCEPTANCE.json。

## 镜像清单

W 根：`D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei\`；OUT 根：`D:\Harness\OUT\`；G1 源：`D:\Harness\qa_xiang_heldout\`。下表 OUT sha256 与 W/QA 源逐一相等（逐文件 Get-FileHash 校验）。

| 相对路径 | 字节 | sha256（W/QA 源 = OUT 镜像） |
|---|---|---|
| SKILL.md | 16658 | 30c9dbe41db06bb1224ac8df0b5d86f22353ce5b169226afec19cd97de47651b |
| references/00B-批命总流程-执行编排版.md | 124389 | 3ad6eeea48f0fc754dc1cbe5d583a4760518e61184bd6b452cdc021922f734ec |
| references/00D-取象合成与类推.md | 64571 | 5c6220fbd0d2c74ffaff802b56b2723c96cf9ca785429075843279a4fe248a27 |
| build/flow_gfix_check.py | 51181 | c232c5cb5f41a244917ae3407b507ae3a08a31579491ec10eb6ea73c631fb085 |
| build/archive/pre_GFIX/SKILL.md | 16506 | 3b324eefd8dc007ac37ef1e4641cf489168f90e120684157ee27f9f8f47fb248 |
| build/archive/pre_GFIX/INDEX.md | 23427 | c80d594081fa8d1a6fb867a5a404b515cab7bfc667352e73b568b13d518a5f3f |
| build/archive/pre_GFIX/00B-批命总流程-执行编排版.md | 124198 | 8f0a25bfcdbf86c6949706ee78d078dfa0029cdffa06b8cab6f5121ea4c88b14 |
| build/archive/pre_GFIX/00D-取象合成与类推.md | 64058 | f49bbf7f93f1cd114609cc805fb75a4afef7159a365c8252f61b61693dee13cd |
| build/archive/pre_GFIX/manifest.json | 10514 | 3e14e0744b9042ff2aed6f25cbf170665bdb1f8dcb5350891616d86fe01a911f |
| build/xiang/G_HELDOUT_REPORT.md（QA→OUT） | 9233 | d1e697a52492b1ee94d8d9aafea9a0fc7fa32eedccc41d262fa368cfeab824ef |
| build/xiang/G_HELDOUT_SCORE.json（QA→OUT） | 40850 | a02985a541b67b0d8ff3cf6dd3a3adc61a3896a569f7de1db303cff4105694e4 |
| build/xiang/G_HELDOUT_CASES.jsonl（QA→OUT） | 6820 | 880ff5e920dc7f100bcdef02dd6019bb9ca22e4cdc483b7200dd6ced61424cee |
| build/xiang/G_HELDOUT_GOLD.jsonl（QA→OUT） | 13399 | 9225f398a6867e1fc62ac36bcdbb32077c0f5b5b0db3fe18133e64d0146e64ac |
| build/xiang/G_FIX_REPORT.md（本报告） | — | 见 G_FIX_ACCEPTANCE.json `report.sha256` |
| build/xiang/G_FIX_ACCEPTANCE.json | — | 门禁运行时写出；同步后由调用方哈希校验并记入交付消息 |

## 残余风险

1. 本轮只修「负例/拒答中保留、转述或展开 L3 候选时 answer 与 tag 双处精确标签」一条文字纪律，未新增或修改任何规则正文、示范答案、计数、R/H 状态，也未重训或调参。
2. 旧 F 门禁 `flow_f_wiring_check.py` 与 `F_ACCEPTANCE.json` / `F_WIRING_REPORT.md` 原样保留为历史；其 F04 断言不再适用于修补后的 00D，属预注册的预期变化，不是回归失败。任何后续轮次若复跑旧 F 门禁得到该项 FAIL，应读本报告而非回退 00D。
3. E 轮 30/30、xiang_eval_check 29/29、G1 23/24 与之后的 G2 成绩都只对应各自题集、各自答题配置与单次独立闭卷，不等于作者七成准确率或现实预测准确率，也不能外推到未测盘口。
4. 标签是文字纪律：模型是否在长答、多候选并存、用户施压或混合题中稳定双处写精确串，须由 G2 负例 3/3 与后续复测观察；本轮门禁只证明文档与门禁文本一致、历史件未动。
5. L1/L2 是原文口径下的条件候选，不保证现实发生，也不替代医学、法律、投资等专业判断；L3 永不进入主结论、永不覆盖可执行规则、永不升格为原文。
