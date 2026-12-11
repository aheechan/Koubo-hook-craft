# 成稿后的制作资料包（Mode E）

## 0. 什么时候用

脚本已经确认，进入制作准备阶段时使用。

用户的工作流是：

1. 先建节目文件夹（例如 `<PROJECT_ROOT>`）。
2. 写稿、改稿、确认。
3. 确认后，执行本流程：收集图片/视频、做双语 TXT、写素材清单。

不要在这个阶段重新改结构。发现事实问题，先标注，再回到稿件确认。

## 1. 文件夹合同

```text
ep-XX <English Title>/
  Agent_Work/
    image/
    video/
  素材清单.md
  <Project>_中英双语_orig.txt
  <Project>_中文纯口播稿.txt
  <Project>_英文纯口播稿.txt
  <Project>_中英分段对照.txt
  <已有的本地素材 / 工程文件>
```

- 第一份确认稿：`<Project>_中英双语_orig.txt`。
- 验收后才生成三份纯口播稿；文件名不带 v1/v2/v7。
- `orig` 是当前确认基线；改稿时先改 `orig`，再重新生成纯口播稿，不新增版本号。
- 所有收集到的图片/视频统一放 `Agent_Work/image/`、`Agent_Work/video/`，不要散落在节目根目录。
- **项目隔离**：批量生成前核对项目名、章节、人物/地点/年代；文件名带 `EPxx_` 前缀，不用跨项目通用的 `S01_`。
- **生成后审计**：别的项目的人物/地点/事件不得出现在本项目素材库；发现即移回正确项目，并从错误项目总表删除。

- `Agent_Work/image/`：人物、奖项、组织、公司、模型、benchmark、网页截图、真实/档案/AI 场景图。
- `Agent_Work/video/`：官方视频、演示片段、录屏；每条 ≤ 60 秒、≤ 100 MB。
- `素材清单.md`：文件、概念、来源、时长/大小、使用备注。
- 不覆盖用户已有工程文件；不删除用户素材。

## 2. 概念盘点

**三道顺序闸门（不能跳）：**

1. **事实核对**：逐条核年份、数字、人名、任职、产品名、发布日、因果；标 `confirmed / corrected / unverified / interpretation`；未核实内容先改软或删掉。产出 URL + 结论记录，才算通过。
2. **网络收集**：通过闸门 1 后，才找官方图、新闻图、纪录片、发布会、论文页、Wikimedia、档案馆；记录来源/许可；做“素材与事实一致”审计。
   - Logo 不拿照片凑数：优先 SVG/官方 brand kit，经 `Special:FilePath/...svg?width=1600` 转透明 PNG。
   - 检查 alpha 通道、尺寸、完整 wordmark；不要用被遮挡的产品图。
3. **API 生成**：通过闸门 2 后，才用 API 补缺口；生成前确认事实锁定、真实素材已收集、缺口清单已列。

**禁止：** 先跑图再补事实；先收集素材才发现稿子数字错了。

从定稿中逐段扫一遍，列出所有需要视觉支撑的概念：

**素材顺序（硬规则）：**

1. **先搜索互联网原始图片/视频**：官方素材、新闻图、纪录片、发布会、论文页、Wikimedia、Library of Congress、博物馆/档案馆。
2. 下载核验：人物、时间、地点、许可；记录 source URL + license。
3. **只有找不到、不能用、或场景不存在时，才用 API 生成。**
4. AI 图是补充，不是默认；能先用真实素材，就不要先跑图。
5. AI 图文件名含 `AI`；同一内容多镜头 `_AI_01`、`_AI_02`；不加视觉水印，保存原始尺寸。

从定稿中逐段扫一遍，列出所有需要视觉支撑的概念：

- **人物**：创始人、研究者、合作者、出镜人。
- **奖项/荣誉**：Marr Prize、清华特等奖学金等。
- **组织/公司**：Sand.ai、美团、光年之外、清华、MSRA、BAAI、上海创智学院、摩尔线程、字节跳动。
- **模型/产品**：MAGI-1、MAGI-2、MAGI-2 Preview、daVinci-MagiHuman、Seedance 2.5、VidMuse。
- **技术概念**：MoE、Head Parallel、自回归、扩散、音画同出、Swin Transformer。
- **benchmark/榜单**：Physics-IQ、Artificial Analysis。
- **硬件**：H100、MTT S5000。
- **关键数字**：价格、参数、时长、分辨率、ARR、融资。
- **网页/报道**：发布稿、评测、融资、收购。

每个概念至少一张图；重要概念可以有 2–3 个变体（人物照/logo/截图/场景图）。不做信息图。

## 3. 来源优先级

### 3.0 实体优先检索

以下内容必须先 online_search，不得直接 AI：

```text
具体人物
书名 / 版本 / 书封
电影海报 / 剧照
具体作品 / 文物
具体地点 / 建筑
具体事件 / 新闻版面
档案 / 文件 / 手稿
```

顺序：

```text
online_search
→ 可用真实图
→ 仍不可用，才允许 AI
```

搜索前置硬规则：

```text
每个实体 ≥3 条 query
每个实体 ≥3 类来源
至少 1 类必须是 bing / google / baidu
```

来源类别：

```text
web_search    bing / google / baidu
open_gallery  wikimedia / openverse / flickr
museum        met / smithsonian / rijksmuseum / artic
archive       loc / archive.org / gallica / nypl
official      press kit / publisher / company newsroom
```

只有：

```text
≥3 类来源都实际尝试
每次失败有 error / retry 记录
```

才允许写：

```text
no_result
```

否则：

```text
search_pending
```

只跑 `openverse + wikimedia` 不算完成搜索。

AI 只能做：

```text
氛围
象征
通用场景
不承担身份、版本、文字、事实
```

禁止：

```text
AI 伪造真实人物
AI 伪造具体书封
AI 伪造电影海报
AI 伪造新闻截图
AI 伪造档案文件
```

1. 官方素材：官网、官方博客、GitHub、Hugging Face、官方视频。
2. 一手文档：论文、技术报告、API 价格页、benchmark 官方榜。
3. 高可信媒体：36Kr、PingWest、上海证券报、财经网等。
4. 公共图库：Wikimedia Commons（logo、人物、建筑）。
5. **不生成自制信息图/时间线/对比卡/看板**；数据、图表、动态交给视频阶段 skill。

不要用：

- 搜索引擎缩略图、带水印的图库图、无法追溯的社交媒体转发图。
- 未经证实的“内部截图”。
- 把官方 demo 截图说成“我实测”。

## 4. 图片命名

概念优先，不按下载顺序。

```text
曹越_肖像.jpg
王慧文_演讲照片.jpg
Sand.ai_logo.png
MAGI-2_品牌视觉.jpg
MAGI-2_数独演示.png
EP19_S02_清华_晨雾.jpg
EP20_15_York_Gallows_AI.jpg
```

规则：

- 中文概念 + 类型/场景，必要时加序号。
- 不用 `image1.png`、`下载.jpg`、`截图2026.png`。
- 同一概念多版本：`_01`、`_02`，并在清单里说明差异。
- **AI 素材文件名必须含 `AI`**：`EP19_S02_AI_清华_晨雾.jpg`、`EP20_S01_AI_夜路_军警.jpg`。
- **同一内容多镜头**：`<概念>_AI_01.jpg`、`<概念>_AI_02.jpg`…；序号就是视频阶段的拼接顺序。
- **不再用 `_信息图` / `_信息卡` 命名**，因为不再生成这类文件。

## 5. 网页截图

优先截：

- 页面标题 + 品牌/logo + 关键数字。
- 榜单的前 5–10 行。
- 官方发布页的首屏。
- 融资/收购报道的标题与关键段。

规格：

- 1440×1000 或 1920×1080（仅网页截图；AI 图保持原始尺寸）。
- 隐藏滚动条；避免 cookie 弹窗遮挡。
- 文件用 PNG。

失败处理：

- 若页面反爬/安全验证，不要交空白截图。
- 改用官方 logo、官方博客配图、论文首页，或自制“来源卡”。
- 自制卡必须写来源 URL 和日期。

## 6. 视频

优先级：

1. 官方发布的 demo / trailer。
2. 官方博客内嵌的 mp4。
3. 可下载的第三方实测视频。
4. 必要时录屏；录屏也要 ≤ 60 秒。

规格：

- 每条 ≤ 60 秒，≤ 100 MB。
- H.264 / AAC，1080p 优先。
- 长视频用 ffmpeg 切片，不交整段超长文件。
- 文件名概念化：`MAGI-2_官方预告片_片段01.mp4`。

`ffmpeg` 切片示例：

```bash
ffmpeg -y -ss 0 -i input.mp4 -t 25 \
  -c:v libx264 -crf 22 -preset fast \
  -c:a aac -b:a 128k -movflags +faststart output.mp4
```

## 7. 双语 TXT

结构：

```text
EP-XX / ENGLISH TITLE
中英双语口播稿 / Bilingual Script
Version / Runtime / Pricing note

PART 1 / 中文稿
PART 2 / ENGLISH SCRIPT
FACT-CHECK NOTES / 核查备注
SOURCES / 主要来源
```

规则：

- 中文保留定稿结构；去掉 Markdown 表格/加粗，改成纯文本口播格式。
- 英文不是逐字直译，按英文口播节奏重写；保留同一事实、数字、限制披露。
- 价格单位统一；如果中文用美元，英文也用美元。
- 英文标题可用节目文件夹名，但要在文件头同时写中文标题。
- 不省略“冷水/限制/反例”部分。
- UTF-8 编码。
- 如要配音，再从双语稿分离出纯中文、纯英文两份，共用 `P01…Pnn` 段落编号；合并零碎段落时以最长段落为基准，最多溢出 20%。
- **纯口播稿只保留 `Pxx` + 正文**：不要标题、日期、字数/时长、章节标题、核查备注、来源、制作说明或 Markdown 符号；它不是双语稿，不要带 `PART 1 / PART 2`。

**分段反例：EP-20**

EP-20 为 51 段 / 830 秒，平均约 16 秒一段，切得过碎；连续论证被拆成句子级段落。

以后按语义单元/场景单元分段：

- 一段 = 一个完整判断、动作或场景，通常 30–60 秒；
- 短钩子可 <20 秒，但不要连续；
- 15 分钟节目通常 25–40 段；
- 先合并，再保留少量短段做节奏；合并仍按“最长段落 + 最多溢出 20%”。

### 7.1 画面素材，不做信息卡

- 素材阶段只交：真实档案、官方截图、AI 场景图、logo、参考图。
- **不生成**信息卡、时间线、对比卡、数据看板、带文字排版的图表。
- 需要中英文字幕、标题、数字动画、图表、时间线，统一由视频阶段 skill 做；素材表只写 `explainer_scene` / `visual_task`。
- 每个主要概念至少 **2–3 个可切换画面**：wide / detail / alternate；同一段落按长度和重要性给 **2–6 张**。
- 10 分钟节目按 **39–52 个有效画面位** 设计，约每分钟 4–5 个。
- 参考配比：<20 秒 2–3 张；20–45 秒 3–4 张；45–75 秒 4–6 张；超过 75 秒先拆段，再给 6 张以上。
- 不要一张图反复推拉完整段。
- AI 变体同 prompt 换机位/景别，文件名用 `_AI_01`、`_AI_02` 排序；不再加视觉水印。
- 多图参考 app 用于人物互动、logo 上设备、参考图加工；纯场景优先文生图。
- Logo 上设备：用真实 logo 作参考，Prompt 写“blank plate/screen”；出图核验，变形就后贴真实 logo；文件名含 `AI`、清单标 `synthetic`，不加视觉水印。

### 7.2 档案与生成素材（所有影片通用）

- 优先 Wikimedia Commons、Library of Congress、博物馆/档案馆、官方素材；记录 source URL + license。
- 没有可靠图时，用地图、档案插图，或明确标注的 AI 生成图；不要用信息卡补。
- **AI 生成图可用**：文件名含 `AI`，素材清单标 `synthetic`；**不再加右下角 `AI-GENERATED` 水印，保存原始尺寸，不压成 1920×1080**。
- 默认生成渠道：RunningHub AI App `2130919237806985218`；用 `scripts/runninghub_seedream.py`，key 放 `~/.dsh/secrets/runninghub.env`。详见 `references/runninghub-seedream.md`。
- 不用 AI 伪造官方文件、真实人物肖像、真实新闻截图。
- **不生成静帧推拉 / Ken Burns 视频**；动态全部由视频阶段 skill 处理。
- 涉及敏感历史、殖民地、受害者题材：避免异域化，不把复杂因果压成单一原因，不把当事人写成被动数字。
- 来源不明或许可不清的图标 `check`，不要直接当可发布素材。
- 新增/重命名/删除素材，**完成即更新**：`素材清单.md`、来源/AI manifest、总表 `.json/.csv/.md`；不要延后。
- 交付前审计：所有 `assets` / `assets_zh` 路径存在；所有 `_AI` 图都在 `synthetic_assets`。

## 8. 素材段落总表

当稿件被重新分段为 `P01…Pnn` 时：

- 不做时间线；**段落编号是唯一索引**。
- 一份总表同时服务 `video-explainer`、`video-shotcraft`、`OpenMotion`，不另建平行文档。
- **所有 Agent_Work 图片/视频必须落到某个 P 的 `assets` 或 `assets_zh`**；不能有孤儿素材。用不上的移出 `Agent_Work`。
- 每个素材在 `asset_plan` 里标 `order` + `开头/中段/结尾`；顺序以 plan 为准，不靠文件名。
- 总表附录列出每个素材首次出现的 P、段内部分、顺序；审计 `media count == unique asset_plan count`。
- 每段字段：`P | 幕 | zh | en | est_sec | producer | explainer_scene | shotcraft_fit / motion | openmotion_block | assets | assets_zh | note`
- 生产归属二选一：
  - `video-explainer`：图表、标题、数据、引用、logo、对比、架构图、时间线。
  - `video-creation`：需要新生成的电影感、人物表演、广告变体、隐喻镜头。
- `video-shotcraft` 只用 `fit=high` 的标题/数字/引用/收尾段；diagram/process/matrix 留给 explainer。
- `OpenMotion` 用 `openmotion_block` 搭 37 秒 opener；全片仍走 explainer。
- 每个 `P` 至少给一个现有素材；creation 段写“待生成”，并给当前 fallback。
- 同时输出 `.md`、`.csv`、`.json`：md 给人看，csv 给表格，json 给工具直接读。

## 9. 素材清单模板

```markdown
# EP-XX 素材清单

## 人物
| 文件 | 概念 | 来源 | 备注 |

## 奖项 / Benchmark
| 文件 | 概念 | 来源 | 备注 |

## 组织 / 公司
| 文件 | 概念 | 来源 | 备注 |

## 模型 / 技术
| 文件 | 概念 | 来源 | 备注 |

## 视频
| 文件 | 概念 | 来源 | 时长 / 大小 |

## 稿件
| 文件 | 内容 |
```

## 10. 交付前检查

- [ ] 每个提及的人物、奖项、组织、公司、模型、benchmark 都有对应真实/档案/场景图；不要求信息卡。
- [ ] 文件名是概念名，不是下载序号。
- [ ] 没有空白/安全验证/404 截图。
- [ ] 参考视频全部 ≤ 60 秒、≤ 100 MB；没有自制动效。
- [ ] 素材清单里每个文件都有来源。
- [ ] 双语 TXT 与定稿事实一致；没有漏译段落。
- [ ] 没有自制信息图/时间线/对比卡/看板。
- [ ] 没有伪造亲历/实测。

## 11. 失败模式

| 症状 | 原因 | 修复 |
|---|---|---|
| 截图为空白/验证页 | 反爬、登录墙、加载超时 | 用官方图/logo/论文页/真实素材 |
| 图片名全是数字 | 先下载后命名 | 下载时就按概念命名，清单兜底 |
| 视频超 100MB | 直接下整段 | ffmpeg 切片，保留关键 25–60 秒 |
| 双语稿英文像论文 | 逐字直译 | 按英文口播节奏重写，保留事实 |
| 素材很多但用不上 | 没有按稿件概念盘点 | 先列概念清单，再收集 |
| 版权风险 | 来源不明 | 优先官方/公共图库；清单标来源；公开使用前复核 |
