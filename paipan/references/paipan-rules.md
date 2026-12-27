# 天纪紫微排盘规则

本文件是 `scripts/ziwei_pan.py`、`scripts/ziwei_html.py`、`scripts/ziwei_liunian_html.py` 的计算口径说明。只记录盘面如何生成；凡本文未列的细目，以三个脚本中的常量和函数为准。

## 1. 坐标与历法

### 1.1 基本符号

- 天干：甲乙丙丁戊己庚辛壬癸，索引 0–9。
- 地支：子丑寅卯辰巳午未申酉戌亥，索引 0–11。命盘方位以寅为起点，`pan_to_zhi(0)=寅`，即 `ZHI[(idx+2)%12]`；`zhi_to_pan(寅)=0`。
- 八卦宫位顺序自命宫起逆布十二宫：命宫、兄弟、妻妾、子女、财帛、疾厄、迁移、奴仆、官禄、田宅、福德、父母。`palace_names_by_branch(ming_zhi)` 把第 i 个宫名放在 `shift(ming_zhi, -i)`。`palace_label(name)` 输出时给非命宫宫名加“宫”字。
- 顺时针移位 `shift(zhi, steps)` 为地支索引加 steps 后模 12。

### 1.2 时区、钟点与真太阳时

- 全部计算以北京时间 `UTC+8` 为基准；儒略日、节气、朔望均由脚本内的天文近似算法给出，不调用外部服务。
- 钟表时 `HH:MM` 转时辰：`((hour+1)//2)%12`，即 23:00–00:59 子、01:00–02:59 丑、…、11:00–12:59 午、…、21:00–22:59 亥。
- 只给 `--shichen` 时取该时辰中点钟点：子 00:00、丑 02:00、寅 04:00、卯 06:00、辰 08:00、巳 10:00、午 12:00、未 14:00、申 16:00、酉 18:00、戌 20:00、亥 22:00。此时 `clock_known` 仍为 False，Markdown 输入不显示钟点。
- 未给钟点也未给时辰：`resolve` 以午时占位并写入告警；时系诸星（昌曲、空劫、火铃、台辅封诰）不具备确定前提。
- 给了 `--longitude` 且未加 `--no-true-solar`：先把钟表时换算为真太阳时再定时辰、定日期。校正量 = 经度相对东经 120° 的分钟差 `(longitude-120)*4` + 均时差。结果四舍五入到分钟，跨日则移动日期。告警中写明校正量、校正前后钟点、是否跨时辰、距时辰边界是否在 15 分钟内。
- 不给经度：直接按钟表时定时辰（`true_solar` 不触发）。

### 1.3 农历、闰月、晚子时

- `solar_to_lunar(y,m,d)` 与 `lunar_to_solar(y,m,d,leap)` 由脚本内的朔日中气算法换算；农历月名、日名只用于展示。
- 闰月生：`leap_policy="next-month"`（默认）把生月作下一月（闰十二月作正月）；`split15` 前十五日作本月，后十五日或之后作下一月。仅安星取 `month_num` 受影响，原始农历年月日保留在 `info["lunar"]`。
- 晚子时（钟点 23 点）且 `late_zishi="next-day"`（默认）：农历日按次日计，`solar_date` 进一日、`solar_input` 保留原日期，并写入告警；`same-day` 不进位。
- 该日朔落在子夜附近（`shuo_near_midnight`）时，告警提示农历换算可能差一日。

### 1.4 年柱、月柱、日柱、时柱口径

- 年柱以立春为界。`year_divide="exact"`（默认）按立春精确时刻判定；`year_divide="day"` 在立春当日即算新年。所得 `year_gan`、`year_zhi` 决定阴阳、生年四化、年干/年支系诸星与身主。
- 年干支索引用 `gz_from_index`（60 甲子），`year_gz_index`、`day_gz_index`、`year_gz_of` 在脚本 549–581 行。`liunian_gz(year)` 取对应公历年的年干支。
- 日柱、时柱用于部分辅助星曜；核心排盘所需月数取安星用 `month_num`、日数取农历 `ld`、时数取 `ZHI.index(hour_zhi)`。

## 2. 命身宫、五行局、命主身主

### 2.1 命宫与身宫

以农历生月从寅起顺数，再以生时逆/顺数：

```text
month_idx = (month_num - 1) % 12        # 寅 = 0
tsteps    = ZHI.index(hour_zhi)          # 子 = 0 … 亥 = 11
ming_pos  = (month_idx - tsteps) % 12
shen_pos  = (month_idx + tsteps) % 12
ming_zhi  = pan_to_zhi(ming_pos)
shen_zhi  = pan_to_zhi(shen_pos)
```

命宫与身宫同支时盘面在命宫同时标“命宫◆身宫”。`meta["ming_zhi"]` 记录命宫支。

### 2.2 五行局

命宫干支的纳音五行定局：水二局、木三局、金四局、土五局、火六局。`NAYIN_LABELS` 为六十甲子纳音序列，`nayin_of(gan,zhi)` 在六十甲子中定位后取名；`WUXING_TO_JU={"水":2,"木":3,"金":4,"土":5,"火":6}`，`JU_NAME` 给中文名。局数即大限首限起始虚岁，也用于紫微定位与长生十二神起点。

### 2.3 命主与身主

命主按命宫地支查 `SOUL_STAR`；身主按生年地支查 `BODY_STAR`。两表定义在 `ziwei_pan.py` 221–228 行，`format_report` 的“命主／身主”行直接取表值。

## 3. 安星

### 3.1 紫微与天府

```text
offset = 最小的非负整数，使 (day_num + offset) % ju == 0
quotient = (day_num + offset) // ju
base_pos = (quotient - 1) % 12
若 offset 为偶数: ziwei_pos = (base_pos + offset) % 12
若 offset 为奇数: ziwei_pos = (base_pos - offset) % 12
ziwei_zhi = pan_to_zhi(ziwei_pos)
tianfu_pos = (12 - ziwei_pos) % 12
tianfu_zhi = pan_to_zhi(tianfu_pos)
```

`day_num` 为农历生日数。紫微与天府关于命盘纵向中轴镜像，`test_ziwei_pan.py` 的 `test_ziwei_tianfu_mirror` 对全部 12 支逐一验证。

### 3.2 十四主星

以紫微位为 0 基准，北斗诸星逆布：紫微 0、天机 −1、太阳 −3、武曲 −4、天同 −5、廉贞 −8。以南斗天府位为 0 基准，南斗诸星顺布：天府 0、太阴 +1、贪狼 +2、巨门 +3、天相 +4、天梁 +5、七杀 +6、破军 +10。

主星排序 `MAJOR_STARS = ("紫微","天机","太阳","武曲","天同","廉贞","天府","太阴","贪狼","巨门","天相","天梁","七杀","破军")`。

### 3.3 辅星、煞星、杂曜

下列 `step = ZHI.index(hour_zhi)`、`m = month_num-1`、`ys = ZHI.index(year_zhi)`、`day = day_num`。移位均按第 1.1 节 `shift`。

| 依据 | 规则 |
|---|---|
| 生时 | 文昌：戌 − step；文曲：辰 + step；地劫：亥 + step；地空：亥 − step；台辅：午 + step；封诰：寅 + step |
| 生月 | 左辅：辰 + m；右弼：戌 − m；天刑：酉 + m；天姚：丑 + m |
| 生年干 | 天魁、天钺：查 `KUI_YUE`；禄存：查 `LUCUN`；擎羊：禄存位 +1；陀罗：禄存位 −1；截空：查 `JIELU` |
| 生年支 | 天马：查 `TIANMA`；火星、铃星：从 `HUOLING[year_zhi]` 的火、铃起点各 + step；天哭：午 − ys；天虚：午 + ys；龙池：辰 + ys；凤阁：戌 − ys；红鸾：卯 − ys；天喜：红鸾对宫（+6） |
| 生年支杂曜 | 孤辰、寡宿、华盖、咸池、破碎按 `stars_by_branch` 内的年支分组查表 |
| 生日 | 三台：左辅位 + (day−1)；八座：右弼位 − (day−1)；恩光：文昌位 + (day−2)；天贵：文曲位 + (day−2) |
| 命身宫 | 天伤：命宫 −7；天使：命宫 −5；天才：命宫 + ys；天寿：身宫 + ys |
| 年干四化 | 按 `MUTAGEN[year_gan]` 给星曜打生年四化标记；辅星文昌、文曲、左辅、右弼同样参与 |
| 旬空 | 以年柱确定旬首，`XUNKONG` 给所空两支，在该支追加“旬空” |

同宫同名星只保留一次；不同星可共宫。表中未列的更细条目以 `stars_by_branch`（625–788 行）的分组字典为准。

### 3.4 庙旺等级

`BRIGHTNESS` 给每个星名一份“宫支 → 等级”字典，七级常量：庙、旺、得地、利益、平和、不得地、落陷。`stars_by_branch` 生成星曜三元组 `(星名, 庙旺或 None, 生年四化字或 None)`；无庙旺记录者第二项为 None。`禄存` 全支取庙。

### 3.5 十二长生与博士十二神

- 十二长生起点 `CHANGSHENG_START[ju]`：水二局申、木三局亥、金四局巳、土五局申、火六局寅。阳男阴女顺行，其余逆行；依次布长生、沐浴、冠带、临官、帝旺、衰、病、死、墓、绝、胎、养。
- 博士十二神自禄存位起，方向与长生同规则（阳男阴女顺、其余逆）；依次博士、力士、青龙、小耗、将军、奏书、蜚廉、喜神、病符、大耗、伏兵、官府。
- 两套神煞以三元组或附加标记形式写入宫位星曜；`ziwei_html.py` 以细字层展示。

## 4. 四化

### 4.1 十干四化表

`MUTAGEN` 每干四项依次为化禄、化权、化科、化忌：

| 干 | 化禄 | 化权 | 化科 | 化忌 |
|---|---|---|---|---|
| 甲 | 廉贞 | 破军 | 武曲 | 太阳 |
| 乙 | 天机 | 天梁 | 紫微 | 太阴 |
| 丙 | 天同 | 天机 | 文昌 | 廉贞 |
| 丁 | 太阴 | 天同 | 天机 | 巨门 |
| 戊 | 贪狼 | 太阴 | 右弼 | 天机 |
| 己 | 武曲 | 贪狼 | 天梁 | 文曲 |
| 庚 | 太阳 | 武曲 | 太阴 | 天同 |
| 辛 | 巨门 | 太阳 | 文曲 | 文昌 |
| 壬 | 天梁 | 紫微 | 左辅 | 武曲 |
| 癸 | 破军 | 巨门 | 太阴 | 贪狼 |

**壬干固定为天梁禄、紫微权、左辅科、武曲忌。** 天府不在任何一干的四化表内，不能把壬干化科标到天府或其所在宫位。左辅、右弼、文昌、文曲是辅星，但化禄权科忌的判定只看星名是否在该干四项内，不按主星/辅星区分。

### 4.2 三层四化

| 层 | 取干 | 说明 |
|---|---|---|
| 生年四化 | `info["year_gan"]` | `meta["mutagen"]` 保存四星；基础盘星曜三元组第三项写单字“禄权科忌” |
| 大限四化 | 当前大限宫位的天干 | 宫干由五虎遁得，见第 5.1 节；流年盘虚线框 `限` 字标记 |
| 流年四化 | `current_gz[0]` | 流年盘 `流` 字标记 |

同一星曜可同时带多层标记（例：武曲可同时为生年权、流年忌、大限忌）；同一星也可同时为两层同一类标记（例：左辅在流年干壬与大限宫干壬时同带 `流科` 与 `限科`）。标记按星名精确匹配，不按宫位匹配。

## 5. 运限

### 5.1 十二宫宫干（五虎遁）

年干起寅宫干：甲己起丙、乙庚起戊、丙辛起庚、丁壬起壬、戊癸起甲。代码 `YIN_GAN` 把年干索引映射到寅宫天干索引：`{0:2,5:2,1:4,6:4,2:6,7:6,3:8,8:8,4:0,9:0}`。自寅起第 i 支宫干为 `GAN[(寅干索引+i)%10]`。例 1990 庚年寅宫起戊，顺排得午宫为壬午。大限四化取所行大限宫位的宫干，因此同一流年下，行不同大限时大限四化可以不同。

### 5.2 天纪大限

- 方向：`forward = (阳年 and 男) or (阴年 and 女)`。阳年即年干索引偶数；阴年即奇数。阳男阴女顺行，阴男阳女逆行。
- 首限：不论阴阳男女，皆自本命命宫本宫起。
- 序列：第 i 宫（i=0…11）地支为 `shift(ming_zhi, +i if forward else -i)`，岁数 `(ju+10i, ju+10i+9)`，宫名为该支在本命盘中的宫名。
- 第 i 限宫干由该支在本命盘的宫干决定；`cur_daxian` 为目标年虚岁落入的那一限。
- 标签：`天纪排盘口径：大限自命宫本宫起顺行` 或 `…逆行`。

### 5.3 quanshu 对照与 common 别名

- `daxian_convention` 接受 `tianji`、`quanshu`、`common`；`None` 归一为 `tianji`，`common` 也归一为 `tianji`；大小写与首尾空白被忽略，未知值抛 `ValueError`。
- `quanshu`：阳男阴女首限自父母宫起顺行，阴男阳女首限自兄弟宫起逆行；首限起始岁仍为局数，每限仍 10 年。即 `build_rows(shift(ming_zhi, +1) if forward else shift(ming_zhi, -1))`。
- `r["yun"]["daxian"]` 是当前生效序列；`daxian_tianji`、`daxian_quanshu`、`daxian_common` 始终同时返回，便于对照。`r["daxian_convention"]` 记录归一后的口径。
- `quanshu` 标签：`对照口径（quanshu）：大限自父母宫起顺行` 或 `…自兄弟宫起逆行`。流年盘大限四化与角标会改为 quanshu 生效大限，流年四化仍按流年干，不随口径改变。

### 5.4 小限

- 起宫 `XIAOXIAN_START[year_zhi]`：寅午戌→辰，申子辰→戌，巳酉丑→未，亥卯未→丑。
- 方向不论年干阴阳：男顺女逆。
- 对 i=0…11，该支为 `shift(起宫, +i if male else -i)`，所管虚岁为 `i+1 + 12j`（j=0…8），即每 12 年重复。
- `cur_xiaoxian` 取包含目标年虚岁的那一支；童限岁数不在小限序列时可为 `None`。

### 5.5 童限

`TONGLIAN_ORDER` 给 1–6 岁依次：命宫、财帛、疾厄、妻妾、福德、官禄；另列 15 岁命宫。该表原样保留供参照，不参与 `age_at`/`xiaoxian_at` 查找。

### 5.6 目标年与虚岁

- `current_year = int(target_year)`；未给则取当前北京时间年份（`now` 可注入）。给了 `deceased_year` 则 `current_year = min(current_year, deceased_year)`。
- 虚岁 `age = current_year - 出生公历年 + 1`。
- `current_gz = liunian_gz(current_year)`。
- 流年命宫 = 流年地支所在宫位；`flow_gan = current_gz[0]` 决定流年四化与年干系流曜。

## 6. 流年盘与流月盘

### 6.1 四层宫位叠放

`build_html(r, target_year, month=1)`：

1. 十二宫位置与星曜沿用 `r["palaces"]`（输入 `r` 最好由同一 `target_year` 构建，使 `r["cur_daxian"]`、`r["cur_xiaoxian"]` 与渲染目标年一致）。
2. 大限宫名层：`palace_names_by_branch(r["cur_daxian"]["zhi"])`，若当前年无大限则用空表或跳过；目标年在大限序列内时每宫得到一个宫名。
3. 流年宫名层：以流年地支为命宫，`palace_names_by_branch(flow_zhi)`。
4. 小限宫名层：以当前小限支为命宫，`palace_names_by_branch(xx_zhi)`；无小限则用流年层占位。
5. 流月宫名层：默认 `month=1` 的流月命宫为斗君；点击按钮时浏览器内用同一套算法重排本层宫名。

### 6.2 斗君与流月

- `doujun(flow_zhi, lunar_birth_month, birth_hour_zhi) = shift(shift(flow_zhi, -(lunar_birth_month-1)), ZHI.index(birth_hour_zhi))`。即流年支起正月逆数至生月，再顺数生时。
- 第 m 个流月命宫支（m=1…12）= `shift(斗君, m-1)`；宫名以该支为命宫重排十二宫。
- 流月干支：以流年干按五虎遁起寅宫为正月，第 m 月天干顺推、地支自寅顺推。例流年壬，正月壬寅、二月癸卯、…、七月戊申、腊月癸丑（2072 展示数据同此）。
- 页面把十二个月的 `{label, gz, zhi, benming, ...}` 嵌入内联 JSON；`month` 参数被钳制到 1–12，初始按钮 `data-idx=month-1` 高亮，`ap(idx)` 渲染对应的流月层。

### 6.3 流曜

流曜用流年干、流年支，不用生年。记 `lu = LUCUN[flow_gan]`、`kui,yue = KUI_YUE[flow_gan]`：

| 流曜 | 落支 |
|---|---|
| 流禄 | `LUCUN[flow_gan]` |
| 流羊 | 流禄 +1 |
| 流陀 | 流禄 −1 |
| 流魁、流钺 | `KUI_YUE[flow_gan]` 的两支 |
| 流马 | `TIANMA[flow_zhi]` |
| 流鸾 | `LUAN[flow_zhi]` |
| 流喜 | 流鸾 +6（对宫） |
| 太岁 | `flow_zhi` |
| 岁破 | `flow_zhi + 6` |

`ziwei_liunian_html.py` 的 `LU_CUN`、`KUI_YUE`、`MA_GROUP`、`LUAN` 为独立渲染查找表，当前取值与 `ziwei_pan.py` 同名表一致。流曜以独立小标签落在所属宫格底部；不入 `stars` 三元组，不参与四化匹配。

### 6.4 流年盘页面结构

- `header`：标题、`虚岁 · 流年命宫 · 大限 · 小限` 副题、口径标签与初始流月印章。
- 八项元信息：流年、流年命宫、大限、小限、斗君/流月、本命、生年四化、流年四化。
- `.p` 十二宫格：CSS Grid 固定 4×4 区域，流年命宫额外类 `ln-ming`；每宫含宫名/干支、星曜区（主星粗体、辅煞中字、杂曜细字、庙旺右上小字、四化小标签）、流曜条、四层宫名、宫脚（大限岁数 `p-dx`、命身标记、流年命/大限命/小限命角标）。
- `.center` 中宫：目标年、虚岁、流年命宫、当前大限与小限、三层四化的完整清单、五行局、命主身主、紫微天府位置、流禄/流羊、流陀/流马、流魁/流钺、流鸾/流喜、太岁/岁破、流月行。
- `.ly-bar` 十二月份按钮与切换条；三张 `.ln-card`（流年四化、大限四化、生年四化）。
- 三张 `.ln-table`：流曜落宫、流年十二宫速查、十二流月速查；末尾 `.legend` 与 `footer`。
- 所有文本经 `esc()` 转义后写入 HTML；脚本数据 JSON 的中文不转义，尖括号由 JSON 编码处理。无外链资源、无 `fetch`/`XMLHttpRequest`/`eval`/`document.write`。

## 7. 输出约定与固定校验

### 7.1 返回结构与输出

- `build` 返回顶层键：`info`、`meta`、`palaces`、`yun`、`board`、`current_year`、`age`、`cur_daxian`、`cur_xiaoxian`、`current_gz`、`warnings`、`place`、`sex`、`daxian_convention`。
- `board`：地支 → 星曜三元组列表的原始字典；`palaces` 是按寅起顺排的整理结果。
- `format_report(r)` 只输出：输入、命身与局、十二宫表、四化（生年干）、大限、小限、童限、当前运限、警告。无任何命理评断段落。
- `ziwei_html.render_html(r, gen_note=None)` 输出本命盘 HTML；`ziwei_liunian_html.build_html(r, target_year, month=1)` 输出流年盘 HTML。二者均无随机数与时间戳，同一输入重复调用完全一致。

### 7.2 固定样例（1990-05-15，钟点 12:00，男）

- 农历 1990 年四月廿一日午时；庚午年；命宫丁亥，身宫亥，土五局；紫微戌，天府午；命主巨门，身主火星。
- 生年四化（庚）：太阳禄、武曲权、太阴科、天同忌。
- 天纪大限：5–14 亥命宫、15–24 子父母、25–34 丑福德、35–44 寅田宅、45–54 卯官禄、55–64 辰奴仆、65–74 巳迁移、75–84 午疾厄、85–94 未财帛、95–104 申子女、105–114 酉妻妾、115–124 戌兄弟。
- 2026 丙午年虚岁 37：天纪当前大限寅（田宅，35–44）。quanshu 对照当前大限卯（官禄，35–44）。
- 2072 壬辰年虚岁 83：流年命宫辰，天纪当前大限壬午（疾厄，75–84），小限寅（田宅，83 岁）；流年四化与大限四化均为天梁禄、紫微权、左辅科、武曲忌。流禄在亥、流羊在子、流陀在戌、流马在寅、流魁在卯、流钺在巳、流鸾在亥、流喜在巳、太岁辰、岁破戌；斗君未，正月壬寅，流月命宫未，七月戊申流月命宫丑。

### 7.3 自检

改动任何常量或渲染逻辑后运行：

```powershell
$env:PYTHONIOENCODING='utf-8'
python scripts/test_ziwei_pan.py
python scripts/test_ziwei_html.py
python scripts/test_ziwei_liunian_html.py
```

`test_ziwei_pan.py` 覆盖十干四化、紫微安星、天数镜像、纳音局、历法、命身、小限、天纪/quanshu 全部方向组合、Markdown 与 CLI；`test_ziwei_html.py` 覆盖页面结构、十二宫、生年四化、当前高亮、对照、转义与确定性；`test_ziwei_liunian_html.py` 覆盖三层四化叠加（含左辅化科与天府不误标）、中宫与流曜表、流月按钮与钳制、脚本安全、对照口径、HTML 标签配对。
