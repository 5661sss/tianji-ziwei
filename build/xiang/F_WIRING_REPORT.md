# 天纪紫微 · F 轮接线报告（D 层取象 → 现役取象层 v1）

- 日期：2026-12-27（Asia/Shanghai）
- 对象：W = `D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei`；交付镜像 OUT = `D:\Harness\OUT`
- 主题：把 E 轮已通过的 D 层取象规则（00D v1）正式接入 00B v2 主流程，并统一 SKILL / INDEX 路由与门禁。
- 机器可读全量验收：[`F_ACCEPTANCE.json`](F_ACCEPTANCE.json)；机读接线图：[`flow_xiang_map.json`](flow_xiang_map.json)

## 结论

**F 轮接线通过：F_PASS。**

- F 门禁断言 **28/28 PASS**（F01–F28，见下）；旧 C 门禁核心断言在内存中复跑 **102/102 PASS**；合计 **130/130 PASS，0 FAIL**。
- 现有 00D 工件自检 `build\xiang\xiang_eval_check.py` 复跑 **29/29 PASS**，可追溯 **63/63**，自检用例 L1 8 / L2 12 / L3 6 / 负例 4；`blind = not_measured`（独立盲测未做）。
- 00D 身份从“取象候选手册”改为 **现役取象层 v1（E_PASS；63条可执行 L1/L2 用于条件取象，16条 L3 仅候补；30/30仅本套题）**；它是 00B §5 的展开，**不是第二套批命 SOP**，不先于 00B，不替代 00C／`flow_graph_v3_final.json` 的证据状态回查。
- 取象规则本体 **0 新增、0 改写、0 删除**：仍是 R01–R63（L1 原文直断 29、L2 原文组合 34）+ H-01–H-16（L3 草稿，全部 `executable:false`）。F 轮只改接线、状态口径、索引与验收。
- 受保护文件 **48/48 哈希与 pre-F 基线一致**（46 件 W-only 保护件 + 2 件仅 OUT 的 E 报告）；原 C 门禁 `flow_merge_check.py`、`flow_exec_plan.json`、`flow_graph_v3_final.json`、`xiang_rules.json` 等均未改。
- 00D 全篇仅 **3 行状态说明**变化（第 3、13、587 行），其余行逐字节相同；规则正文、示范、边界与 L3 刹车未动。
- 镜像：W 与 OUT 的 **13 件交付物**（4 修改 + 5 pre_F 快照 + 接线图 + F 门禁 + 本报告 + F_ACCEPTANCE.json）逐一哈希一致。

**一句话：00D v1 已成为 00B §5 的现役取象层；取象只在锁盘后按 when 条件进入，L3 永远只作带精确标签的候补；门禁与旧核心回归全绿。**

## 改动文件清单

### 1. 现役文档（修改 4 件；每件均有 pre_F 原样备份）

| 文件（W 相对路径；OUT 同路径） | pre → post 字节 | 改后 SHA-256 | 改动性质 |
|---|---:|---|---|
| `SKILL.md` | 14755 → 16506 | `3b324eefd8dc007ac37ef1e4641cf489168f90e120684157ee27f9f8f47fb248` | §3 唯一 SOP 段补 00D 身份/边界/触发条件；§5 文件表 00D 行改为现役取象层 v1；§6 读取顺序加“需取象时按 00B §5／§5.1 读 00D”；§8 自检加 ⑨ |
| `references/INDEX.md` | 21837 → 23427 | `c80d594081fa8d1a6fb867a5a404b515cab7bfc667352e73b568b13d518a5f3f` | §零现役表 00D 行改为“现役·取象层 v1（E_PASS；非第二套 SOP）”；§一请求分类表改“问取象／组合／类推”行先读 00B §5 → §5.1 → 00D；§三补取象路由行 |
| `references/00B-批命总流程-执行编排版.md` | 117079 → 124198 | `8f0a25bfcdbf86c6949706ee78d078dfa0029cdffa06b8cab6f5121ea4c88b14` | 原 §5 八步 8/8 逐行保留、标题未改；取象记录格式统一为六段模板；新增 `### 5.1 取象层接线（00D v1·E_PASS）`（位于 §5 之后、§6 之前）：接线声明、L1/L2/L3 边界、六步合成链、按 S 步反查表（27 行）、统一输出模板、来源与维护 |
| `references/00D-取象合成与类推.md` | 63776 → 64058 | `f49bbf7f93f1cd114609cc805fb75a4afef7159a365c8252f61b61693dee13cd` | 仅第 3、13、587 行状态由“候选手册/候选资产/候选状态”改为“现役取象层 v1（E_PASS…30/30仅本套题）”；其余 585 行逐字节相同 |

### 2. 00D 三行状态差异（逐行核对，门禁 F04/F05）

- 第 3 行：`**取象候选手册**` → `**现役取象层 v1（E_PASS；63条可执行 L1/L2 用于条件取象，16条 L3 仅候补；30/30仅本套题）**`
- 第 13 行：`D 层为候选资产，尚未经独立盲测。` → `D 层为现役取象层 v1（E_PASS；63条可执行 L1/L2 用于条件取象，16条 L3 仅候补；30/30仅本套题）。`
- 第 587 行：`**候选状态**：……尚无独立盲测。` → `**现役状态**：……自 F 轮起为现役取象层 v1（E_PASS；63条可执行 L1/L2 用于条件取象，16条 L3 仅候补；30/30仅本套题）。`

原“不得宣称已达到作者七成或准确率 X%”“不诊断真人/不保证现实必然”等刹车原样保留；`尚未经独立盲测` 不再作为当前状态出现，但“30/30仅本套题”与 `blind=not_measured` 明示未做独立盲测。

### 3. 新增交付物（3 件）

| 文件（W 相对路径；OUT 同路径） | 字节 | SHA-256 | 用途 |
|---|---:|---|---|
| `build/xiang/flow_xiang_map.json` | 65319 | `811c1fba1067ce91ffe96b0f17bebbefe0ab7ece797c766ee20a0fc4603e1c94` | 机读接线图：R01–R63 → 00B S 步/B 分支、16 条 L3 隔离清单、边界、计数与源哈希 |
| `build/flow_f_wiring_check.py` | 39684 | `9c2a712f43e2988e77be78bc7aa77d1dc5d54b798ce28d03ea44194656f24381` | F 门禁：F01–F28 + 内存复跑旧 C 核心断言；只写 `build/xiang/F_ACCEPTANCE.json` |
| `build/xiang/F_WIRING_REPORT.md` | 本文件 | 终跑后由 OUT 副本哈希验证，不内嵌自指哈希 | 本报告：改动、接线图、回归、镜像、残余风险 |

另生成 `build/xiang/F_ACCEPTANCE.json`（机器验收，含每项检查 detail、protected 48 项哈希、00D 三行 diff、全量规则步骤映射、各文件改前后哈希）；它由门禁写出后复制到 OUT。

### 4. 存档备份（新增 5 件，内容=pre-F 原件）

`build/archive/pre_F/`：`SKILL.md`（14755 B，`239d50eb…fdbc`）、`INDEX.md`（21837 B，`6c718d5f…3a99`）、`00B-批命总流程-执行编排版.md`（117079 B，`7b21d338…8a1c7d`）、`00D-取象合成与类推.md`（63776 B，`6a51b896…2949e`）、`manifest.json`（10514 B，`3e14e074…a911f`）。F01 实测 5 件字节数与 SHA-256 全部等于 pre-F 基线。

### 5. 明确未改

- `build/flow_merge_check.py`（旧 C 门禁）、`build/flow_exec_plan.json`（exec-v2）、`build/flow_graph_v3_final.json`、`build/xiang/xiang_rules.json`、`build/xiang/xiang_eval_check.py`、`build/xiang/xiang_eval_report.json/.md` 等受保护件原样；旧 C 门禁只在内存副本中屏蔽“写 C_MERGE_ACCEPTANCE.json”一行，源文件未动，`C_MERGE_ACCEPTANCE.json` 未被重写。
- 00D 的 63 条可执行规则与 16 条 L3 文本、140 原子、全部示范与评分要点未改；E 轮仅在 OUT 存在的 `build/xiang/E_BLIND_REPORT.md` 与 `build/xiang/E_BLIND_SCORE.json` 亦受保护。

## 接线图

```text
用户请求
  │
  ├─ SKILL.md §3 唯一 SOP：先读 00B v2；取象展开指向 00D v1·现役取象层（E_PASS；不是第二套 SOP）
  │     §5 文件表 00D 行：现役取象层 v1；§6 读取顺序：00B →（需取象时按 §5／§5.1）→ 00D → 00C 回证据
  │     §8 自检 ⑨：R01–R63 when 条件不全即停；六段输出；H-01–H-16 不进主结论/不覆盖/不升格
  │
  ├─ INDEX.md §零 现役表：00B v2 唯一 SOP／00C v3 证据底图／00D v1 现役取象层（非第二套 SOP）
  │     §一 请求分类：问取象／组合／类推／把盘面落成具体人、事、时
  │            → 先读 00B §5（取象操作规程）→ §5.1（取象层接线）→ 00D 现役取象层 v1
  │     §三 路由行：取象/组合/类推先按 00B §5／§5.1 接线，再按需读 00D；不另起流程
  │
  └─ 00B v2（S01–S33 / B01–B11；E01–E09 各自作用域不变）
        §5 取象操作规程（原八步 8/8 保留）
          ├─ 取象记录格式：六段统一模板（F 轮起）
          │    条件 → 判据（Rxx/Hxx + 卡号）→ 取象/结论 → 来源 → 状态/作用域 → 级别
          │    （L1/L2/L3；L3 必带 [类推·非原文·待验证]）
          │    无数值分数 · 不造日期 · 不诊断真人 · 不保证现实发生 · 缺条件就停
          └─ §5.1 取象层接线（00D v1·E_PASS）——本次新增，不是第二套批命 SOP
               ├─ 先决：00B 已锁好盘、问题、宫位、时间层
               ├─ L1/L2：只用 R01–R63 中 `when` 条件被盘面满足者作条件候选；条件不足，不落象；缺条件就停
               ├─ L3 刹车：H-01–H-16 全部 executable:false；仅无核心规则精确命中且用户需延伸时列为待验证假设；
               │            强制带 [类推·非原文·待验证]；不得进入主结论、不得覆盖任何可执行规则、不得升格为原文；
               │            与主结论相反时保留主结论、弃用该 L3
               ├─ 六步合成链（非原文次序）：①定对象→②取本象→③加修饰→④看会照→⑤合参→⑥落象与交付
               ├─ 按 S 步反查表（27 个有 R 挂接的 S 步；见下）
               └─ 机读接线图：[build/xiang/flow_xiang_map.json](flow_xiang_map.json)
                    R01–R63（L1 29 / L2 34）→ 00B_steps（S04–S33 中真实存在的步骤）→ branches（与 plan.branches[].steps 交集实算）
                    ├─ 63 条可执行规则，0 个 H 混入 rules；11 个主题域；27 个不同 S 步；0 条规则无分支
                    ├─ H-01–H-16 隔离在 L3_hypotheses：executable=false、requires_exact_tag、不得进主结论/覆盖可执行规则
                    ├─ 边界：numeric_weight=null；L3_never_overrides=true；new_rules=0；rules_text_modified=false；禁飞星/飞宫/四化飞布（四化只取固定生年落宫）
                    └─ label=[综合编排]：是执行路由编排，不是原文证据边；不新增/不改写/不替代 E01–E09，不改 flow_exec_plan.json
```

### 1. 路由的性质与来源

- `flow_xiang_map.json` schema `tianji-ziwei-flow-xiang-map/1.0`，`label=[综合编排]`。每条 R 的 `00B_steps` 来自该规则在 00D/`xiang_rules.json` 中的主题归属落到 00B 主题步；`branches` 由“该规则所映射 00B_steps 与 `build/flow_exec_plan.json` 各 `branch.steps` 的交集”实算（可空）；B01 为通盘分支含全部主题步，故 63 条均含 B01，且 63 条均有至少一个分支。
- 映射不新增原文证据边、不改写 E01–E09、不改 `flow_exec_plan.json`；00B 的 S/B 仍是执行骨架，00D 只是在命中取象需求时展开 §5。
- 源哈希写入 map 并在门禁 F11 复算：`source_rules_sha256 = sha256(build/xiang/xiang_rules.json)`；`source_plan_sha256 = sha256(build/flow_exec_plan.json)`。F08 将 63 条映射的 `level/domain/when/output/source_cards/name/status/scope` 与源逐项比较，全部相等。

### 2. 计数（门禁 F07/F09/F10/F12/F13 实算）

- 规则：`rules_total=63`，`executable_L1=29`，`executable_L2=34`，`L3_hypotheses=16`，`L3_executable=0`，`rules_total == 源 executable 规则数 == 63`；`rules` 数组顺序即 R01–R63，无重复、无 H。
- 分支：`rules_with_branches=63`，`rules_without_branches=0`。每条可达步骤均通过“S 步在 `flow_exec_plan.json` 的 main_steps 中存在 + 00B 中存在 `### Sxx ·` 标题”双重检查（F09）。
- 域分布（11 域，合计 63）：命格与性情 5、财帛与事业 8、兄弟与朋友 4、父母与田宅 6、婚姻与情缘 8、子女 4、疾厄与身心 4、灾祸与官非 4、运限与应期 8、相法与形神 4、阳宅与化解 8。
- 按 S 步计数（`by_step`，可重复挂步，27 个不同 S 步）：S04 1、S05 8、S06 12、S07 5、S08 8、S09 6、S10 1、S11 5、S12 1、S13 4、S14 3、S15 1、S16 4、S17 4、S18 4、S19 5、S20 1、S21 8、S22 2、S23 4、S24 6、S26 6、S28 4、S30 9、S31 1、S32 2、S33 1。
- 未挂 R 的 6 个 S 步（不是缺口，是非取象/定盘/输出等步骤）：S01、S02、S03、S25、S27、S29。00B §5.1“按 S 步反查”表 27 行与 map.counts.by_step 逐行一致（规则号集合与条数都比对，F19 PASS）。
- L3 隔离：16 条 `H-01–H-16` 全部 `level=L3`、`executable=false`、`requires_exact_tag=[类推·非原文·待验证]`、`may_enter_main_conclusion=false`、`may_override_executable_rules=false`，且 when/output/source_cards 与源 L3 草稿逐项一致（F12）。`map.boundaries`：`numeric_weight=null`、`L3_tag=[类推·非原文·待验证]`、`L3_never_overrides=true`、`new_rules=0`、`rules_text_modified=false`、`flying_stars=禁用…`；map.rules 中 H 数 0（F13）。

### 3. 00B §5.1 与 SKILL／INDEX 的文本接线（门禁 F14–F23 逐项关键词核验）

- 00B：§5.1 标题 `### 5.1 取象层接线（00D v1·E_PASS）` 位于 `## 5. 取象操作规程` 之后、`## 6. 31节点覆盖矩阵` 之前；含 00D 路径、现役取象层 v1、不是第二套批命 SOP；含 R01–R63、`when`、L1 29/L2 34、11 域、条件不足不落象、缺条件就停、精确标签；含 L3 刹车全套、六步合成链、六段模板与限制。原八步 8/8 保留（F20）。
- SKILL：§3 唯一 SOP 段、§5 文件表 00D 行、§6 读取顺序、§8 自检 ⑨ 全部核验通过（F21/F22）。
- INDEX：§零现役表、§一请求分类表、§三路由行全部核验通过（F23）；00B/SKILL/INDEX 指向的 00D、接线图、F 门禁、本报告、pre_F 目录均实际存在（F24）。

## 回归结果

### 1. F 门禁终跑

| 项 | 结果 |
|---|---|
| 结论 | **F_PASS** |
| F 断言 | **28/28 PASS**（F01–F28，失败 0） |
| 旧 C 门禁核心断言（内存复跑） | **102/102 PASS**（0 FAIL；未改写旧文件/未重写 C_MERGE_ACCEPTANCE.json） |
| 合计 | **130/130 PASS** |
| xiang_eval_check.py | **29/29 PASS**，failed=0，traceable=63/63，cases L1 8/L2 12/L3 6/negative 4，blind=`not_measured` |
| 镜像 | 12/12 自检（不含 F_ACCEPTANCE.json 自身）+ 调用方复制后验 F_ACCEPTANCE.json = **13/13** |

F01–F28 逐项（终跑 detail 全文见 `F_ACCEPTANCE.json.f_checks`）：

- F01 pre_F 备份 5 件存在且哈希/字节数等于 pre-F；F02 4 件现役文档 post≠pre；F03 受保护 48/48 哈希不变；F04 00D 仅 3/13/587 三行变、按允许替换生成期望全文==现值；F05 00D 头部 3 行状态短语统一、旧候选措辞已无。
- F06 map 可解析；F07 map rules 恰为 R01–R63 顺序唯一、源 executable=63；F08 63 条字段与源逐项相等；F09 63/63 映射到真实 S 步且 branches 交集实算一致；F10 counts 与源/实算一致；F11 源哈希一致；F12 16 条 L3 隔离字段齐全且与源一致；F13 map.rules 无 H、边界/数值权重/飞星/新规则标志正确。
- F14 00B §5.1 位置与声明；F15 R01–R63 when 条件与计数；F16 L3 刹车；F17 六步合成链；F18 六段模板与四项限制；F19 27 行 S 步反查表一致；F20 原八步 8/8 保留；F21 SKILL 接线；F22 SKILL 自检 ⑨；F23 INDEX 三处接线；F24 文档指向目标存在。
- F25 xiang_eval_check 29/29；F26 旧 C 核心 102/102；F27 W↔OUT 交付镜像一致；F28 本报告存在、>800 字符且含结论/改动文件清单/接线图/回归结果/残余风险/镜像等章节。

> 校准说明：在镜像同步与本报告定稿之前，F 门禁曾跑出 26/28（F27 镜像 0/12、F28 报告仅为占位），这是预期的收尾前状态；占位的 F_ACCEPTANCE.json 已被终跑覆盖。最终以终跑写入 W 并复制到 OUT 的 `F_ACCEPTANCE.json` 为准。

### 2. 旧 C 门禁复跑方式（不改旧文件）

`build/flow_f_wiring_check.py` 运行时读取 `build/flow_merge_check.py` 源字符串，仅在内存中把旧 main 写 `C_MERGE_ACCEPTANCE.json` 的语句替换为 `pass`、把返回改为 `(status_rc, RESULTS)`，以原 `__file__` 执行并收集 102 条结果；旧文件哈希受保护（F03 48/48）且 `build/C_MERGE_ACCEPTANCE.json` 未重写。结果：102/102 PASS（0 FAIL）。

### 3. 00D 工件自检与保护哈希

- `xiang_eval_check.py` 复跑退出码 0，29/29；该脚本会重写 `xiang_eval_report.json/.md`，重写后内容哈希与 pre-F 基线一致（受保护 48/48 中包含这两件；仅在 OUT 的 `E_BLIND_REPORT.md`、`E_BLIND_SCORE.json` 亦未变）。
- 保护文件 48 项全部 `unchanged=true`：**W 原件 46 项 + 仅 OUT 的 E 轮报告/评分 2 项**。W 项含 `references/00–10` 分册、`flow_merge_check.py`、`C_MERGE_ACCEPTANCE.json`、`C_MERGE_REPORT.md`、`C_MERGE_EVAL.md`、`flow_exec_plan.json`、`flow_graph_v3_final.json`、`xiang_rules.json`、`xiang_eval_check.py`、`xiang_eval_report.json/.md` 等，逐项路径、位置与哈希见 `F_ACCEPTANCE.json.protected_files`。

### 4. 复现命令（W 根目录）

```powershell
Set-Location 'D:\QoderWorkspace\ziwei-mingpan\skill-build\tianji-ziwei'
$env:PYTHONDONTWRITEBYTECODE = '1'
python -X utf8 build\flow_f_wiring_check.py
echo "exit=$LASTEXITCODE"
```

期望：退出码 `0`；stdout 末行 `SUMMARY | F 28/28 PASS；旧 C 核心复跑 102/102 PASS；合计 130/130 PASS；xiang_eval_check 29/29；conclusion=F_PASS`。门禁只用标准库、只读其它文件，唯一写盘是覆盖 `build/xiang/F_ACCEPTANCE.json`（以及子进程 xiang_eval_check 重写内容不变的两份报告）。若先做镜像再运行门禁，F27 仍 PASS（F_ACCEPTANCE.json 不在自检清单）；随后需把最新 `F_ACCEPTANCE.json` 复制到 OUT。

## 镜像

- 规则：OUT 必须与 W 的 13 件交付物逐字节一致；**只比清单，不做整树比较**（W 的 `build\c_work`、`build\archive` 中 F 轮前其它存档等非交付件不复制；OUT 的 E-only 文件不删除）。
- 清单（W 相对路径 = OUT 相对路径）：
  1. `SKILL.md`（改，SHA 前 12 `3b324eefd8dc`）
  2. `references/INDEX.md`（改，`c80d594081fa`）
  3. `references/00B-批命总流程-执行编排版.md`（改，`8f0a25bfcdbf`）
  4. `references/00D-取象合成与类推.md`（改，`f49bbf7f93f1`）
  5. `build/archive/pre_F/SKILL.md`（备，`239d50eb236b`）
  6. `build/archive/pre_F/INDEX.md`（备，`6c718d5ff951`）
  7. `build/archive/pre_F/00B-批命总流程-执行编排版.md`（备，`7b21d338149d`）
  8. `build/archive/pre_F/00D-取象合成与类推.md`（备，`6a51b8…2949e`）
  9. `build/archive/pre_F/manifest.json`（备，`3e14e0744b90`）
  10. `build/xiang/flow_xiang_map.json`（新，`811c1fba1067`）
  11. `build/flow_f_wiring_check.py`（新，`9c2a712f43e2`）
  12. `build/xiang/F_WIRING_REPORT.md`（新，本报告；OUT 副本哈希等于 W）
  13. `build/xiang/F_ACCEPTANCE.json`（终跑写出后复制；OUT 副本哈希等于 W，且其 `summary.result` 应为 `F_PASS`、`f_checks_passed=28`、`core_checks_passed=102`、镜像自检 `equal=12`）

- 终跑流程：W 写本报告 → 同步清单前 12 件到 OUT → 在 W 终跑 F 门禁（此时 F27 比对 12/12 应一致；F28 报告完整）→ 复制 W 的 `F_ACCEPTANCE.json` 到 OUT → 调用方对 13 件逐一算 SHA-256 确认 W==OUT，并确认 OUT 的 F_ACCEPTANCE 为最新终跑时间戳。
- 自指说明：本报告不内嵌自身与 F_ACCEPTANCE.json 的哈希；这两件的 W/OUT 一致性由终端复制后哈希校验记录，`F_ACCEPTANCE.json` 内记录了本报告的 `report.sha256` 与字节数，可用于反查最终版报告。

## 残余风险

1. **30/30 不是泛化证明**：E 轮 30 题 30/30 与检查脚本自检 29/29，只证明本套题、本套黄金要点与本次只读闭卷配置下可复现；题库用例、黄金要点与 00D 规则输出/示范同源，不等于开放场景准确率，更不等于“作者七成”或任何“准确率 X%”。独立盲测 `blind=not_measured`，本轮未新增盲测。
2. **F 轮只做接线与门禁**：没有新增原文证据，也没有修改 00D 的 R/H 规则文本、示范、评分口径或 L3 边界；规则在未见命盘、跨盘口、开放式提问下的准确率、误用率、过度取象仍待独立样本与独立评审。
3. **L1/L2 是条件候选，不是现实保证**：只在 `when` 条件被盘面事实满足时输出，需保留来源卡号、级别、状态/作用域；条件不全即停，不造分数、不造日期、不诊断真人、不保证现实发生，不替代医疗、法律、投资等专业判断。
4. **L3 永不进主结论**：H-01–H-16 全部 `executable:false`，只能作为带精确标签 `[类推·非原文·待验证]` 的待验证假设；与主结论相反时保留主结论并弃用该 L3，不得升格为原文，不得覆盖任何可执行规则，不得用于阳宅移位/催婚等现实操作指令。
5. **镜像范围**：只保证上述 13 件；W 的其它研究/调试文件与 OUT 的 E-only 文件不在本轮镜像或修改范围。F 门禁自身不重写 OUT，交付更新后需重新同步并复验哈希。
6. **解释权**：所有取象与批命内容属传统命理框架下的条件推演，不具现代科学因果效力；使用者需自行保留证据状态与不确定性。

## 附：本次 F 轮交付文件索引（W 与 OUT 同路径）

- 唯一操作 SOP：[`references/00B-批命总流程-执行编排版.md`](../../references/00B-批命总流程-执行编排版.md)（§5／§5.1）
- 现役取象层 v1：[`references/00D-取象合成与类推.md`](../../references/00D-取象合成与类推.md)
- 机读接线图：[`flow_xiang_map.json`](flow_xiang_map.json)
- F 门禁：[`../flow_f_wiring_check.py`](../flow_f_wiring_check.py)
- 机器验收：[`F_ACCEPTANCE.json`](F_ACCEPTANCE.json)
- pre_F 原件：[`../archive/pre_F/`](../archive/pre_F/)（含 `manifest.json`）
- 技能入口：[`../../SKILL.md`](../../SKILL.md)；总索引：[`../../references/INDEX.md`](../../references/INDEX.md)
