# 天纪紫微斗数 v1.1 封版报告 —— 断法 + 内置纯排盘（自包含）

- 封版日期：2026-12-27
- 成品目录：`D:\Harness\tianji-ziwei-v1.1\`（295 文件）
- 成品压缩包：`D:\Harness\tianji-ziwei-v1.1.zip`（顶层唯一目录 `tianji-ziwei-v1.1/`，295 个文件条目、无空目录条目）
- 安装位置：`<SKILLS_DIR>/tianji-ziwei/`（完整安装 v1.1 内容；原 `ziwei-tianji-pan` 独立技能保留不动）
- 本报告在包内路径：`build/FINAL_SKILL_REPORT.md`；v1.0 原报告原样留档为 `build/FINAL_SKILL_REPORT_v1.0.md`

## 1. 封版结论

| 项目 | 结果 | 说明 |
|---|---|---|
| 排盘模块内置 | PASS | `paipan/` 下 8 个资产文件（6 脚本 + 规则 + MIT LICENSE），全部在 skill 内相对定位，无外部 skill / 绝对路径依赖 |
| 三套排盘测试 | PASS | 在 skill 根目录执行，退出码全 0：`test_ziwei_pan` 338/338、`test_ziwei_html` 197/197、`test_ziwei_liunian_html` 382/382（合计 917 断言，0 失败） |
| 固定示例逐项一致 | PASS | `--solar 1990-05-15 --hour 12:00 --sex 男 --year 2072 --format md` 输出与 v1.0 前原排盘基线逐字节一致（UTF-8 文本 SHA-256 相同）；农历、时辰、both 入口同盘一致 |
| 天纪·C 合轨回归 `flow_merge_check.py` | PASS | 102/102 PASS，0 FAIL，exit 0；00B 的 S01–S33、B01–B11、E01–E09 结构与约束全保留 |
| 天纪·取象层 `xiang_eval_check.py` | PASS | checks_passed 29 / checks_total 29，failed 0，traceable 63/63；cases L1 8 / L2 12 / L3 6 / negative 4；blind=not_measured（沿用） |
| 天纪·取象 manifest | PASS | 重建后 inputs 17 + outputs 28 = 45/45 逐项哈希与字节匹配，0 失配；`generated_at=2026-12-27T19:28:32+08:00`，status READY |
| 规则基线无回退 | PASS | 可执行规则 63 条（L1 29 / L2 34）、L3 候补 16 条、原子 140 条（L1 61 / L2 63 / L3 16）均与 v1.0 一致；`00D`、`xiang_rules.json`、`xiang_atoms.jsonl` 与 v1.0 包哈希相同 |
| 旧评测不动 | PASS | `evals/` 7 件与 v1.0 逐字节一致；未重跑 G7；63 条 R 规则正文、16 条 H 候补、取材口径、G7 记录均未改 |

## 2. 新增 paipan 模块文件（8 件，均随包内置）

| 包内相对路径 | 字节 | SHA-256 | 与源 `ziwei-tianji-pan` 对照 |
|---|---:|---|---|
| `paipan/LICENSE` | 1263 | `630e0ee1785ab52f581b57d1a0a09c6106be3b2744f1b6f619d54f2bf89346b7` | 原样 |
| `paipan/references/paipan-rules.md` | 18731 | `fefecb1fa7feedca490bce132b518683f835a87b3885d86538b4e77f82b75a34` | 原样 |
| `paipan/scripts/ziwei_pan.py` | 60006 | `dfe09bbc73f8d3efeb7d8536931885e02daf9a7653cbb9395e5762ce1b20033f` | 原样（纯排盘引擎，不改） |
| `paipan/scripts/ziwei_html.py` | 25301 | `c9108b825f4995ba8e5e2076e19273993e10aa745c55573e1967b5fc4203e9b1` | 原样（本命 HTML） |
| `paipan/scripts/ziwei_liunian_html.py` | 22584 | `554f26fdf0fa90800041cb3b3533cd50e434a0b612d51e0ff56cc504da8a26db` | 原样（流年 HTML） |
| `paipan/scripts/test_ziwei_pan.py` | 27736 | `b9eea006b639dc5872ada57469d2396b0822fdec2d5d08eefc4431d0023b1a8b` | 仅内嵌布局断言适配，见 §5.1 |
| `paipan/scripts/test_ziwei_html.py` | 14039 | `03cd34655ede16797a3c90b4c2154c3a7d1cb4fc94ea5837932f401454698c88` | 原样 |
| `paipan/scripts/test_ziwei_liunian_html.py` | 24206 | `53c65565223e95a8392542c9c39542a460830b141d847e1d4a2e2eef963b32a5` | 原样 |

说明：解压/安装后不携带 `__pycache__`。`ziwei_pan.py` 默认 `--daxian tianji`（首限在命宫本宫起，阳男阴女顺行、阴男阳女逆行；壬干四化天梁禄、紫微权、左辅科、武曲忌），三脚本只依赖 Python 3 标准库与同目录模块（`__file__` 定位），不读取外部 skill 路径。`ziwei-tianji-pan` 的 `README.md`、`SKILL.md` 不重复拷入（入口统一由本 skill `SKILL.md §0` 承担，避免出现第二份同名入口）；`LICENSE` 作为 MIT 归属随模块保留。

## 3. 改动文件清单（对 v1.0 包内 286 件逐一比对，内容变化 3 件 + 新增 paipan 8 件 + 报告 1 件）

| 文件 | v1.0 字节 / SHA-256 | v1.1 字节 / SHA-256 | 改动 |
|---|---:|---:|---|
| `SKILL.md` | 22253 / `28c9c48c5c24bdb5ad7c37d4b45f8e7563ef3b9b1dc7bb26bef5b62540ecfb44` | 27692 / `10e748aaa6719e0921252ce900f15984ef76380c3c025b70875e718e4cfc5af5` | frontmatter description、新增 §0、§3 读盘流程、§6 第 2 条、§8 自检 ⓪ |
| `references/00B-批命总流程-执行编排版.md` | 130095 / `457c1f2135dbfdd7a0a786c1c0eef56a2ce5741b56936b26c541627cad141cf4` | 130711 / `1cc065b434e2a80affae88c9bf57d557be841d71259b7618d136a6ad7746f327` | 仅在 S02 节末追加一条「自动排盘硬规则（前置）」；其余章节未动 |
| `build/xiang/manifest.json` | 11977 / 旧 inputs 哈希 | 11977 / `f1e03dbf34adc235b40e914caa35055f4d5d096ddc110773099dfe282e518a22` | `_build_manifest.py` 重建：SKILL.md、00B 两条 inputs 哈希更新；outputs 哈希随报告/清单重算 |

未变（哈希与 v1.0 相同的关键基线）：`references/00D-取象合成与类推.md`（67026 B，`669474f4…`）、`build/xiang/xiang_rules.json`（229204 B，`a3f76957…`）、`build/xiang/xiang_atoms.jsonl`（138763 B，`4e8839b1…`）、`build/xiang/xiang_eval_cases.jsonl`、`xiang_eval_gold.jsonl`、`build/flow_exec_plan.json`（122087 B，`9ad9cb8f…`）、`build/flow_graph_v3_final.json`（699609 B，`f01ee8b7…`）、`references/00C`、`00-批命流程.md`、其余 01–10 分册、`evals/` 7 件。v1.0 目录与 `tianji-ziwei-v1.0.zip`（2311242 B，`7bbe350c911057f401c66928ce6c16aa08d6287ac03eaafe54266ea54500137c`）未改动、未覆盖。

## 4. SKILL.md 改动明细（133 行 → 181 行）

1. **frontmatter description**：保留原关键词（天纪、倪海厦、紫微斗数、批命、看盘、十二宫、星曜、四化、格局、大限流年、命例、阳宅化解与相法），明写「内置纯排盘脚本（paipan/scripts，天纪口径）」「用户给出出生日期或时辰、性别并问紫微、天纪、看盘、批命、大限、流年时，自动先调用内置排盘脚本 paipan/scripts/ziwei_pan.py 起盘，再按 00B/00D 解读；用户无需特别说排盘」「盘面只由脚本计算，不口算星曜宫位」。
2. **新增「## §0 自动排盘（强制前置）」**（置于总标题之后、§1 之前）：
   - 开篇硬规则：看盘题必先起盘，用户不必说“排盘”；给出出生日期（阳历/农历）＋时辰或钟点＋性别并问看盘/批命/事业/财帛/婚姻/六亲/疾厄/大限/流年/小限/流月等，一律先在本 skill 根目录跑内置脚本，读 stdout 的 Markdown 盘面，再走 00B、00D；只问概念/星义/宫义/规则/命例/相法/化解且不涉具体盘时不排盘，直接读分册；不调用、不依赖外部排盘 skill 或绝对路径。
   - **0.1 出生资料核对**：必填三项（出生日期阳历或农历须问清、出生时辰/钟点、性别男/女）；缺哪项只追问哪项，不猜时辰、不默认性别、不凑盘；资料不齐停在 S02 列缺口，不排半盘、不给断语；农历闰月 `--leap`；真太阳时/经度仅在用户给出出生地或经度时传入，未给按脚本默认不擅自补。
   - **0.2 起盘命令（cwd = 本 skill 根目录）**：阳历 `python paipan\scripts\ziwei_pan.py --solar 1990-05-15 --hour 12:00 --sex 男 --daxian tianji --format md`；`--shichen 午 --year 2072` 变体；农历 `--lunar 1990-04-21 --hour 12:00 --sex 男 --format md`（同为该日）；图文 `--format html --out 命盘.html`；流年 HTML `python paipan\scripts\ziwei_liunian_html.py --solar 1990-05-15 --hour 12:00 --sex 男 --year 2026 --month 1 --out 流年盘.html`。
   - **0.3 口径与排盘纪律**：默认 `--daxian tianji` 及天纪顺逆、壬干四化表；不擅自改用其他流派，仅用户明确要求对照时显式 `--daxian quanshu` 或 `--daxian common` 并标注；盘面（年干支、命身宫、五行局、生年四化、十二宫干支宫名、星曜庙旺、大限、小限、流年、流月、警告栏）逐项取自脚本 stdout 或 HTML，禁口算、补星、改宫位、改四化、改起限岁数；脚本只排盘不产断语；报错则修参数重跑，仍失败如实报告标待核、不回退手排；列出随包资产与测试脚本路径。
3. **§3 读盘流程**：在 S0–S6 骨架下新增一条「**S1 起盘定盘（S02–S04）先跑内置排盘脚本**」：按 §0 核对资料→执行 `paipan\scripts\ziwei_pan.py`（流年/流月另用 `paipan\scripts\ziwei_liunian_html.py`）→ stdout Markdown 盘面作为 S02–S04 输入→定盘认命身宫核三方四正后进 S05；此后全部宫位、星曜、四化、庙旺、大限、小限、流年均取自脚本输出；资料不足在 S02 只列缺口并停止；只问规则/概念不排盘。原 S0–S6 字母骨架、E01–E09 约束表、路由说明未改。
4. **§6 回答规程第 2 条「先定类」**：补一句「带出生资料的看盘/批命题先按 §0 跑内置排盘脚本取盘面，再进 00B」；先读 00B v2、用 00C/flow_graph_v3_final 查证据状态等原规程未改。
5. **§8 自检**：前置自检项「⓪ 看盘/批命题且出生资料齐时，是否先按 §0 跑了内置排盘脚本，盘面逐项照用脚本输出（未口算、未补星、未改宫位与大限口径）；资料不齐是否先列缺口」；原有 ①–⑨ 及 §9、§10（10.1 级别判定、10.2 取材口径）一字未改。

## 5. 00B 改动明细（969 行 → 970 行；唯一新增 1 条）

- 位置：`### S02 · 校时定盘、排十二宫与固定四化` 节末「编排备注」之后新增一条：
  > **自动排盘硬规则（前置）**：属看盘/批命且出生资料齐备时，先在本 skill 根目录执行 `paipan\scripts\ziwei_pan.py`（阳历 `--solar` 或农历 `--lunar`，`--hour` 或 `--shichen`，`--sex`，默认 `--daxian tianji`，`--format md`），把 stdout 输出的 Markdown 盘面作为本步输入，不得绕过脚本手排；缺时辰、缺性别或历法不明时本步只列缺口并停止，不得猜；只问规则/概念、不涉及具体盘时不走排盘。宫位、星曜、四化、庙旺、大限、小限、流年均逐项照抄脚本输出，脚本只排盘不产断语。
- 未改：S01–S33 全部标题与五字段（适用条件/判据/动作·结论/来源/状态）、B01–B11 分支、E01–E09 约束卡与嵌入点、`[原文边]`/`[综合编排]` 标签、Mermaid 图、引文与卡号、§1 约束条款。S02 标题下前 4 行仍含 `[综合编排]`，机读计划 `flow_exec_plan.json` 与 `flow_graph_v3_final.json` 未改。

### 5.1 排盘测试适配说明（只动布局断言，不动任何计算断言）

原 `ziwei-tianji-pan/scripts/test_ziwei_pan.py` 的 `test_static_scan` 假定顶层有 `SKILL.md`、`README.md`（独立技能布局）。嵌入后测试文件位于 `<skill>/paipan/scripts/`，`ROOT = dirname(HERE) = <skill>/paipan`，入口由宿主 `SKILL.md` 承担，因此把顶层清单断言改为位置感知：当 `basename(ROOT) == "paipan"` 且宿主 `SKILL.md` 存在时，`allowed_top = {"LICENSE", "scripts", "references"}`；独立布局仍用原集合 `{"SKILL.md","README.md","LICENSE","scripts","references"}`。其余断言（星曜、五行局、命身宫、小限、四化、大限三口径、HTML、流年 HTML、CLI、静态扫描禁词）一行未改，断言总数仍为 338。`ziwei_html.py`、`ziwei_liunian_html.py`、两个 HTML 测试、规则与 LICENSE 与源文件逐字节相同。

## 6. 排盘测试结果（最终包内文件，cwd = skill 根）

```
python paipan\scripts\test_ziwei_pan.py            → test_ziwei_pan: 338 通过 / 0 失败（共 338 断言）        exit 0
python paipan\scripts\test_ziwei_html.py           → test_ziwei_html: 197 通过 / 0 失败（共 197 断言）        exit 0
python paipan\scripts\test_ziwei_liunian_html.py   → test_ziwei_liunian_html: 382 通过 / 0 失败（共 382 断言） exit 0
```

固定示例（原 `ziwei-tianji-pan` 测试同口径）：

```
python paipan\scripts\ziwei_pan.py --solar 1990-05-15 --hour 12:00 --sex 男 --year 2072 --format md
```

- 退出码 0，stdout 73 行；与改造前原排盘输出文件逐行逐字符相同（规范化换行后 `text_equal=True`，UTF-8 文本 1596 字符，SHA-256 `da2706ff60d463bc25a4aacaa4331b121d972d5afde28e92b49b9c5f99050214`）。
- 同口径分别以 `--lunar 1990-04-21 --hour 12:00`、`--shichen 午`、`--format both --out` 的 stdout 运行，退出码均 0，文本与阳历基线完全相同（农历/钟点输入解析一致）。
- 逐项核对结果：
  - 年干支 **庚午**（立春分界）；命宫 **丁亥**；身宫 **亥**；五行局 **土五局**；紫微 **戌** ／ 天府 **午**；命主巨门／身主火星。
  - 生年庚四化：禄太阳（财帛）、权武曲（疾厄）、科太阴（财帛）、忌天同（迁移）；十二宫宫干支与星曜庙旺按脚本表输出。
  - 大限（天纪）：首限 5–14 岁亥（命宫）起，阳男顺行，当前 2072 年虚岁 83 落 **75–84 岁 行 午（疾厄宫）**；小限 83 岁行 **寅（田宅宫）**；警告栏为空。
- 流年命宫在 **辰**：由同引擎流年脚本对同盘同目标年核验——`python paipan\scripts\ziwei_liunian_html.py --solar 1990-05-15 --hour 12:00 --sex 男 --year 2072 --month 1 --out 流年盘.html` 退出码 0；生成 HTML 页眉副题实测为 `虚岁 83 · 流年命宫 辰 · 大限 75–84 午 · 小限 寅`，流年命宫栏为 `辰（本命奴仆宫）`，标题 `2072 壬辰 流年紫微盘 · 天纪排盘口径：大限自命宫本宫起顺行`（注：本命 Markdown 报告的「当前运限」段只列虚岁、大限、小限，不打印流年命宫；流年命宫以流年 HTML 输出为准，三套 HTML 测试中同一断言通过）。

## 7. 天纪基线重跑明细（在源 W 根执行，作用于封版 v1.1 同源文件）

1. `python -X utf8 build\flow_merge_check.py` → 末行 `== 汇总：102/102 PASS，0 FAIL → PASS ==`，退出码 0（内部重写 W 的 `build/C_MERGE_ACCEPTANCE.json`；历史保护哈希清单 00–00C/旧图/archive/evals 等全部未变）。
2. `python -X utf8 build\xiang\xiang_eval_check.py` → 退出码 0，末行：
   `{"checks_passed": 29, "checks_total": 29, "failed": 0, "traceable": "63/63", "cases": {"L1": 8, "L2": 12, "L3": 6, "negative": 4}, "blind": "not_measured"}`
   重写 `build/xiang/xiang_eval_report.json/.md`（内容与 v1.0 哈希一致）。
3. `python -X utf8 build\xiang\_build_manifest.py` → 退出码 0，输出 inputs 17 / outputs 28 与 counts；独立校验脚本逐项重算 45 条 SHA-256 与字节：`{"matched":45,"bad":[]}`。
   - 新加入 inputs 的两条关键哈希：`SKILL.md` 27692 B `10e748aaa6719e0921252ce900f15984ef76380c3c025b70875e718e4cfc5af5`；`references/00B-批命总流程-执行编排版.md` 130711 B `1cc065b434e2a80affae88c9bf57d557be841d71259b7618d136a6ad7746f327`。
   - manifest counts：atoms_total 140（L1 61 / L2 63 / L3 16）、rules_registered 79、rules_executable 63（L1 29 / L2 34）、rules_L3_hypotheses_only 16、eval_cases 30、eval_gold 30、self_check_passed 29、self_check_total 29。
   - **边界**：`build/xiang/manifest.json` 沿用原构建器口径，只覆盖 00D 取象层的 17 条 inputs + 28 条 outputs，不枚举 `paipan/`，也未修改构建器去纳入；`paipan/` 8 件完整性以本报告 §2 的 SHA-256 清单为准。

## 8. 成品包与安装

- `D:\Harness\tianji-ziwei-v1.1\`：295 个文件（v1.0 原 286 件 − 0 删除 + paipan 8 件 + 本 v1.1 报告 1 件；旧报告已更名留档）。顶层：`SKILL.md`、`references/`（15 件）、`paipan/`（8 件）、`build/`、`evals/`（7 件）。不含任何 `__pycache__`、`.pyc`、临时输出。
- `D:\Harness\tianji-ziwei-v1.1.zip`：顶层目录 `tianji-ziwei-v1.1/`，295 个文件条目，DEFLATED；解压后目录树与 `D:\Harness\tianji-ziwei-v1.1\` 逐文件哈希一致（校验见交付说明）。
- 安装：`<SKILLS_DIR>/tianji-ziwei/`（Qoder 既有技能目录下新建；原有 `ziwei-tianji-pan` 未删、未改；未另建「紫薇天纪」）。安装后从该目录以 skill 根为 cwd 复跑三套排盘测试与固定示例，全部 exit 0 且结果与包内一致；安装目录逐文件哈希与 v1.1 包一致。
- Qoder 新会话中该 skill 以 `name: tianji-ziwei`、description 自动识别；用户输入「男，1990-05-15 12:00 生，看事业/大限」这类未说“排盘”的句子时，由 description 与 §0 触发先跑 `paipan\scripts\ziwei_pan.py` 再走 00B/00D。

## 9. 边界与未做事项

- 未改 `paipan/scripts/ziwei_pan.py` 与其余排盘引擎逻辑；底层引擎 `build()` 在 `hour=None` 时存在“时辰未知”分支（API 设计特性），但 skill 层 §0.1、§3 与 00B S02 硬规则明确：缺时辰/钟点只追问、不得用缺省模式凑盘，只有资料齐才调用 CLI 并必带 `--hour` 或 `--shichen`。性别为 CLI 必填项（缺失时 argparse exit 2）；资料缺失的拦截由 SKILL.md §0.1 与 00B S02 规则承担。
- 未重跑 G7；未改旧评测轮 `evals/`（含 qa、blind answers、score 脚本）；未改 63 条 R 规则正文、16 条 H 候补、§10 取材口径与任何禁词纪律。
- 未修改 `D:\Harness\tianji-ziwei-v1.0\` 与 `D:\Harness\tianji-ziwei-v1.0.zip`；v1.1 为独立新目录、新压缩包。
- 本层验证为确定性文件/断言/CLI 实测；不宣称做过独立盲测或真实用户会话回放（与 v1.0 的 blind=not_measured 口径一致）。
