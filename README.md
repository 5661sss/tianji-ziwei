# 天纪紫微斗数 Skill（tianji-ziwei）

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC_BY--NC--SA_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Code License: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](paipan/LICENSE)
[![CI](https://github.com/5661sss/tianji-ziwei/actions/workflows/ci.yml/badge.svg)](https://github.com/5661sss/tianji-ziwei/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)

> 倪海厦《天纪》紫微斗数 17 集逐帧笔记蒸馏 Skill：内置天纪口径排盘脚本 + 核心证据卡证据库。

## 特性

- **15 册 references**（`INDEX.md` 指路）：批命流程、星曜格局、宫位断事、婚姻六亲、大限流年、阳宅相法等主题证据卡。
- **00B 唯一操作 SOP**：S01–S33 主步骤 / B01–B11 分支 / E01–E09 明确约束，证据底图 00C + `flow_graph_v3_final.json`（31 节点、506 核心证据卡）。
- **00D 取象层**：R01–R63 可执行取象规则（L1/L2）+ H-01–H-16 L3 类推候补，条件不全即停。
- **内置脚本**（`paipan/scripts/`）：`ziwei_pan.py`（本命盘 + Markdown）、`ziwei_html.py`（本命图文盘）、`ziwei_liunian_html.py`（交互流年盘）；天纪口径：首限命宫起 5–14 岁；壬干四化天梁禄、紫微权、左辅科、武曲忌。盘面只由脚本输出，不口算。
- **evals 自测集** + 三套回归测试（338 + 197 + 382 = 917 断言，纯标准库）。

## 仓库结构

| 路径 | 内容 |
|---|---|
| `SKILL.md` | Skill 入口：自动排盘前置、批命流程路由、回答规程、自检与硬规则 |
| `references/` | 15 册证据卡分册：00B 操作 SOP、00C 证据底图、00D 取象层、01–10 主题分册、INDEX.md 总索引 |
| `build/` | 机器证据图（`flow_graph_v3_final.json` 等）、原子证据（`atoms/`）、取象规则（`xiang/`）、执行编排（`flow_exec_plan.json`） |
| `evals/` | 自测题集与盲测评分（`qa.jsonl` 等） |
| `paipan/` | 内置纯排盘脚本（`scripts/`）+ 排盘口径（`references/paipan-rules.md`）+ 三套测试 + MIT LICENSE |

## 安装

复制整个目录到所用 agent 的 skills 目录（Qoder 为 `~/.qoder-cn/skills/tianji-ziwei/`）：

```bash
cp -r tianji-ziwei ~/.qoder-cn/skills/tianji-ziwei
```

## 快速开始

排盘（Markdown 盘面）：

```powershell
$env:PYTHONIOENCODING='utf-8'
python paipan/scripts/ziwei_pan.py --solar 1990-05-15 --hour 12:00 --sex 男 --daxian tianji --format md
```

跑测试：

```bash
python paipan/scripts/test_ziwei_pan.py          # 338 断言
python paipan/scripts/test_ziwei_html.py         # 197 断言
python paipan/scripts/test_ziwei_liunian_html.py # 382 断言
```

## 取象大胆（细象放开）

### 2.1 细象放开（取象大胆）

- 把盘面落到具体人、事、物、时（人物特征、物件、身体部位、行业、场景、应期）时，**鼓励大胆取象、多给具体候选**：顺着星义、庙旺、四化、宫位、会照的象一路往细里想，不怕说具体、不怕联想，不要动辄用“笔记未记载”收口；笔记无原文而象理可推的细象，按 00D 的 L3 类推处理，照旧带 `[类推·非原文·待验证]` 标签。
- 红线不变：L1/L2 只认原文与 R01–R63 的 `when` 条件；L3 细象候选不进主结论、不覆盖可执行规则、不冒充倪师原话；不造日期、不做真人诊断/现实保证。

细取象要大胆、要具体；凡超出原文的细象一律按 L3 类推处理，必带 `[类推·非原文·待验证]` 标签。

## 许可

- **内容**（`SKILL.md`、`references/`、`build/`、`evals/` 及文档）：[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)（署名-非商业性使用-相同方式共享 4.0 国际），全文见根目录 `LICENSE`。
- **代码**（`paipan/`）：MIT License，见 `paipan/LICENSE`（含上游 `jinchenma94/bazi-skill` 署名）。
- 除 `paipan/` 外，本仓库全部内容禁止商业使用。

## 来源与版权声明

`references/`、`build/`、`evals/` 中的逐字引文与时间码，蒸馏自倪海厦《天纪》紫微斗数公开课程的逐帧学习笔记；课程及原话的著作权归倪海厦方及权利人所有。本仓库仅作个人学习、研究与交流使用，禁止任何商业使用；权利人如有异议，将立即删除相关内容。

命理内容属传统文化研究，不构成医疗、法律或投资建议。

## 贡献与致谢

- 贡献指南：[CONTRIBUTING.md](CONTRIBUTING.md)
- 变更记录：[CHANGELOG.md](CHANGELOG.md)
- 第三方署名：[NOTICE.md](NOTICE.md)

致谢倪海厦《天纪》课程，以及日历核心上游 [jinchenma94/bazi-skill](https://github.com/jinchenma94/bazi-skill)（MIT）。

## English

**tianji-ziwei** is a distilled skill for Zi Wei Dou Shu (Purple Star Astrology), built from frame-by-frame study notes of Ni Haixia's 17-episode *Tian Ji* course. It bundles an evidence library (15 reference volumes, 500+ evidence cards, flow SOP) and a pure-Python chart calculator (`paipan/scripts/`) with three test suites (917 assertions). Content is licensed CC BY-NC-SA 4.0 (non-commercial); code under `paipan/` is MIT. For study and research only — not medical, legal, or investment advice.
