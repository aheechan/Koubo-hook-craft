---
name: koubo-hook-craft
description: 口播视频制作技能：从中文/英文脚本、事实核对、P 划分、TTS 与句级时间轴，到实体与素材检索、数据卡、visual_units、i2v、shot_plan、READY 和下游交接。用于技术解说、历史/商业/文化分析等长视频；强调可认证人物、作品、产品、地标，先搜索后 API，禁止用 AI 替代核心实体。包含 Lip-sync、资产登记、重复母题变化和覆盖率门闸。
metadata:
  version: "183"
---

# 口播视频制作 Skill

新 agent 先读：

```text
START-HERE.md
```

新项目不需要 `migrate_roles.py`。  
只有已有旧 `asset_registry` 的项目才看 `references/legacy-migration.md`。

本 skill 负责把已经写好的中英文口播稿做成可渲染的 1080p 视频资产包。  
`video-explainer` 负责最终动效与渲染；本 skill 负责到 `READY` 为止的上游。

## 0. 模式

| 模式 | 用途 | 主参考 |
|---|---|---|
| A 写作 | 选题、结构、口播稿 | `references/causal-extraction.md`、`hook-taxonomy.md` |
| B 改写 | 已有脚本重写 | `references/writing-playbook.md` |
| C 审稿 | 事实、逻辑、表达审查 | `references/qa-rubric.md` |
| D 制作 | 成稿后的素材与时间轴 | `references/production-material-pass.md` |
| E 制作资料包 | 纯资料、双语 TXT、素材清单 | `references/production-material-pass.md` |

写作规则与制作规则分开。  
没有定稿，不进入素材和 API。

## 0A. 执行层 A′

本 skill 的执行权不在 prose，而在状态机。

```text
workflow.json        步骤 / 依赖 / 门闸
policy/              阈值 / 来源 / 项目覆盖
contracts/           字段 / 主键 / 枚举
gates/               只读门闸
scripts/koubo.py     唯一入口
```

命令：

```text
python scripts/koubo.py status <project>
python scripts/koubo.py next <project>
python scripts/koubo.py gate <project> [--step stepX]
python scripts/koubo.py advance <project>
python scripts/koubo.py approve <project> <name>
python scripts/koubo.py ready <project>
```

状态：

```text
project/Agent_Work/state/EPxx_state.json
project/Agent_Work/state/EPxx_approvals.json
```

规则：

```text
gate fail → 不 advance
不 advance → 下一阶段禁止
READY 只能由 koubo.py ready 生成
```

A′ 不替代 SKILL，而是把 SKILL 的硬规则变成可执行门闸。

项目差异：

```text
policy/default.json        所有项目共享
policy/<prefix>.json       单个项目覆盖，可选
```

不得把单个项目的规则写进 default 或 gate。

## 1. 单一事实源

```text
EPxx_production_plan.csv
EPxx_sentence_timing.json
EPxx_content_plan.csv
EPxx_attention_plan.csv
EPxx_visual_units.csv
EPxx_asset_registry.csv
EPxx_shot_plan.csv
```

`EPxx_asset_registry.csv` 是资产身份、来源、角色、质量和 used_in 的唯一事实源。  
`shot_plan` 只记录时间与引用，不保存第二套资产状态。

## 2. 核心流程

```text
步骤0  项目建立 / 目录 scaffold / check_structure / 凭据自检
步骤1a 事实核对 / 红线 / P 划分 / production_plan
步骤1b TTS / sentence_timing / SRT
步骤2.5 实体登记 / 搜索 / 数据卡 / visual_units / pre_shot_plan
步骤2.6  API 生图（搜索门闸通过后）
步骤2.5b 只有 approved 资产进 footage
步骤3  Lip-sync
步骤4  i2v_plan / i2v / shot_plan / READY
步骤5  下游 video-explainer
```

目录合同：

```text
references/directory-contract.md
scripts/check_structure.py <project_dir>
```

新项目先 scaffold，禁止在 `Agent_Work` 根目录新增临时分类目录。

执行细化：

```text
references/execution-runbook.md
references/attention-budget.md
```

脚本编号对照：

| 文档步骤 | check_pipeline step | gate |
|---|---|---|
| 步骤0 项目建立 | step0 | gate0 |
| 步骤1a 事实/红线/P | step1a | gate1a |
| 步骤1b TTS/时间轴 | step1b | gate1b |
| 步骤2.5 实体/搜索/pre_shot | step2.5 | gate2 |
| 步骤2.6 API 生图 | step2.6 | gate2c |
| 步骤2.5b 资产落位 | step2.5b | gate2b |
| 步骤3 Lip-sync | step3 | gate3 |
| 步骤4 shot_plan/READY | step4 | gate4 |
| READY | ready | koubo ready |

### 2A. 每步必须产出的文件

```text
step0
  Agent_Work/online_search/
  Agent_Work/shot_plan/
  Agent_Work/state/
  VO_render/
  VO_face render/

step1a
  EPxx_fact_check.csv
  EPxx_redline_review.csv
  EPxx_production_plan.csv

step1b
  VO_render/EPxx_Pxx_vo.mp3
  VO_render/EPxx_EN_full.mp3
  EPxx_sentence_timing.json
  EPxx_EN_full.srt

step2.5
  EPxx_entity_register.csv
  EPxx_entity_occurrence.csv
  EPxx_online_search_log.csv
  EPxx_search_candidate_pool.csv
  EPxx_data_inventory.csv
  EPxx_data_card_inventory.csv
  EPxx_visual_units.csv
  EPxx_pre_shot_plan.csv

step2.6
  EPxx_api_gen_log.csv
  Agent_Work/online_search/image/api_gen/

step2.5b
  EPxx_asset_registry.csv
  Agent_Work/shot_plan/footage/

step3
  EPxx_lipsync_selection.csv
  VO_face render/EPxx_lipsync_manifest.csv
  VO_face render/EPxx_Pxx_lipsync.mp4

step4
  EPxx_i2v_plan.csv
  EPxx_shot_plan.csv
  EPxx_media_manifest.csv
  EPxx_plate_meta.csv
  EPxx_spare_i2v.csv
  EPxx_step25_review.json
  EPxx_中英双语_生产P.txt

ready
  EPxx_READY.json
```

gate 失败时，evidence 必须回显缺失文件与下一步动作。


## 3. 步骤1a：事实核对、红线、P 划分

### 3.0 写作细化

完整写作规则：

```text
references/writing-stage.md
```

必须覆盖：

```text
信念变化
核心承诺
结构
事实 / 推断 / 评价分层
证据
口播节奏
英文重写
人物第一次出现
P 划分
三遍改稿
```

### 3.1 事实核对

先跑 `references/fact-check-protocol.md`，输出 `EPxx_fact_check.csv`。

状态：

```text
confirmed / corrected / qualified / paraphrase / secondary / unverified /
interpretation / author_argument / disputed / political_context
```

有 `unverified` 不得进入 TTS。  
二手引述必须写“据……”，不能伪装成逐字引语。

红线检查输出：

```text
EPxx_redline_review.csv
```

字段：

```text
review_id
sentence_id
signal
evidence
status
reviewer
```

`status=fail` 不得进入 TTS。  
`我实测 / 我亲历 / 我采访` 出现时，必须有：

```text
signal=first_person_experience
status=pass
```

否则 gate1a fail。

### 3.2 P 划分

```text
P：20–35s，+5s 容忍
每个 P 必须有完整语义
```

P 超过 35s 或低于 20s 必须重切。

## 3B. 步骤1b：TTS 与时间轴

### 3.3 TTS

```text
VO_render/EPxx_Pxx_vo.mp3
VO_render/EPxx_EN_full.mp3
```

P 间静音：

```text
默认 0.7s
P >20s：1.3s
P >33s：1.7s
最后 P：1.3s
```

TTS 走：

```text
API_GATEWAY
COMFY_API_TOKEN
```

与 i2v / Lip-sync 共用同一个 token。  
凭据缺失在 step0 用 `scripts/check_credentials.py` 自检。

### 3.4 句级时间轴

```text
sentence 1.5–9s
```

输出：

```text
EPxx_sentence_timing.json
EPxx_EN_full.srt
```

长句用 word timestamps 拆分；短句合并。  
不改音频就不重新 TTS。

P 级时长来自：

```text
P TTS 音频
+ P 间静音
```

句级时间来自：

```text
合成整段音频
→ faster-whisper 回测
→ sentence_timing / SRT
```

不能用 P 级时长伪造句级 t_in/t_out。

### 3C. 生产语言

```text
zh       中文主音轨
en       英文主音轨
bilingual 中文内容 + 英文版，两条音轨分开
```

中文轨：

```text
VO_render/EPxx_ZH_Pxx_vo.mp3
VO_render/EPxx_ZH_full.mp3
EPxx_sentence_timing_zh.json
EPxx_ZH.srt
```

英文轨：

```text
VO_render/EPxx_Pxx_vo.mp3
VO_render/EPxx_EN_full.mp3
EPxx_sentence_timing.json
EPxx_EN_full.srt
```

Lip-sync 的 `vo_sec` 取成片实际音轨的 P 时长。  
中英不能混成一条 TTS 音轨。

## 3D. orig 的片尾与来源

`EPxx_中英双语_orig.txt` 必须包含：

```text
## Outro / 结尾
ZH:
EN:

## 来源
1. 来源名
   URL

## Sources
1. Source name
   URL
```

规则（硬规定）：

```text
orig 末尾必须有 Outro / 结尾
orig 末尾必须有 来源 / Sources
位置与 EP22 的中英双语_orig 一致
下游会自动查阅并引用
不得删除、不得只留中文或只留英文
```

Outro 默认不进入 P，不进入 TTS；用于片尾卡/文字卡。  
来源不进入 TTS，但作为下游引用依据，必须保留。

如果 Outro 要被朗读，必须在 production_plan 中显式建 P；否则不读。

## 3A. 兼容产物（进入步骤4前）

以下两个文件是上游交付兼容层，不是新的事实源：

```text
EPxx_素材定位总表.json
EPxx_中英对照素材时间线.txt
```

产出时机：

```text
pre_shot_plan 冻结后
shot_plan 之前
```

用途：

```text
check_pipeline.py 的 step1/step4 兼容检查
下游 video-explainer 的 P 级索引
```

## 4. 步骤2.5：搜索与资产

### 4.1 核心可认证资产（P0）

核心范围只包括文章明确提及的：

```text
人物
作品
产品
地标
```

`search_priority = P0`。

P0 必须是：

```text
verified_identity
verified_edition
verified_logo
verified_building
verified_archive
verified_reference
```

P0 不得用：

```text
AI 图
氛围图
概念图
相似图
卡通角色
```

替代。

P0 未完成：

```text
不进入 pre_shot_plan
不写 READY
```

检查：

```text
scripts/check_core_entities.py <EPxx_entity_register.csv>
```

### 4.2 实体清单

文件：

```text
EPxx_entity_register.csv
```

字段：

```text
entity_id
entity_type
canonical_name
aliases_zh
aliases_en
first_sentence_id
first_P
role_in_story
required_asset
search_queries
source_classes
search_priority
attempted_sources
candidate_count
verified_asset_ids
status
notes
```

每个实体：

```text
≥3 条 search_queries
≥3 类 source_classes
至少 1 类为 bing / google / baidu
```

来源类别：

```text
web_search
open_gallery
museum
archive
official
```

只有三类都实际尝试并记录 error/retry，才允许写：

```text
no_result
```

否则：

```text
search_pending
```

检查：

```text
scripts/check_entity_register.py <EPxx_entity_register.csv> <EPxx_sentence_timing.json>
```

人物第一次出现还必须产出：

```text
EPxx_entity_occurrence.csv
```

字段：

```text
sentence_id / P / entity / entity_type / mention_type /
matched_alias / required / first_appearance / visual_required /
person_plate_status
```

`first_appearance=true` + `person` → `visual_required=true`。

### 4.3 搜索顺序

```text
P0 人物 / 作品 / 产品 / 地标
→ 直接关联物
→ 概念 / 氛围 / 通用场景
```

搜索渠道包括：

```text
Bing Images
Google Images
Baidu Images
Wikimedia Commons
Openverse
Flickr
The Met
NASA
Library of Congress
Internet Archive
Pexels
Pixabay
Europeana
Smithsonian
Rijksmuseum
Art Institute of Chicago
Open Library
BnF Gallica
NYPL
TMDb
官方 press kit
X API
```

### 4.4A API 生图门闸

`step2.6` 的 `gate2c_api` 必须检查：

```text
1. 搜索门闸已通过
2. P0 未被 API 替代
3. API 资产绑定 visual_unit
4. 一个 unit 一个主资产
5. visual_id 唯一
6. i2v 首帧唯一
7. 每 P i2v 数 ≤ 独立 unit 数
8. i2v：unit>=4 的 P 必须做
   unit>=6 且 floor(vo_sec/3)>=4：n = 4..min(8, unit, floor(vo_sec/3))
   4<=unit<6：n = 1..min(8, unit, floor(vo_sec/3))
   unit<4 或 floor(vo_sec/3)<4：不做 i2v，用静帧
9. 图片 1.5–5s，i2v 3–9s
10. pre_shot 覆盖 sentence 且总时长 = 音频
11. 重复母题至少 2 个变化轴
```

失败：

```text
不进入 step2.5b
不进入 footage
```

### 4.5 数据卡

```text
一事实一卡
数据卡不进 footage
```

文件：

```text
EPxx_data_inventory.csv
EPxx_data_card_inventory.csv
Agent_Work/shot_plan/data_cards/
```

`data_inventory` 字段：

```text
data_id / claim_id / fact / value / unit / period /
source_url / source_tier / notes
```

`data_card_inventory` 字段：

```text
card_id / data_id / card_text / source_url / ai_redraw / status
```

数据卡登记到 `asset_registry` 时：

```text
role = data_card
unit_id = 对应 visual_unit.unit_id（必填）
status = approved
```

`unit_id` 缺失时，分配器无法把卡片绑到对应 unit，视为登记不合格。

gate 检查：

```text
data_id 唯一
一个 data_id 只对应一张卡
card_text 不重复
ai_redraw=true 必须 status=approved 且有 source_url
```

数据卡采用 B 方案：

```text
API 生图 / 排版后登记
ai_redraw=true
status=approved
source_url 必填
```

只允许 AI 生成背景/版式，不允许 AI 重画关键数字。  
数字以 data_inventory 为准；AI 只负责视觉呈现。

可追溯样例：

```text
EP22 / shot_plan/footage/ep22_scene_card_03.png
```

### 4.6 visual_units

```text
EPxx_visual_units.csv
```

每个 visual unit 必须有：

```text
unit_id
P
sentence_ids
concept
visible_proxy
shot_brief
repeat_of
variation_axes
concept_class
proxy_class
proxy_object
proxy_basis
symbolic_level
adult_non_explicit
carrier
```

`concept_class` 必须在枚举内。  
`proxy_class` 必须与概念兼容。  
`symbolic_level=high` 必须有盲测记录。

同一母题重复出现时：

```text
第 2 次：至少换 2 个不同类别轴
第 3 次：必须包含空间关系或叙事功能
```

轴类别：

```text
camera / shot_size / people / foreground /
screen / time / space / narrative
```

书写格式：

```text
category:value
```

示例：

```text
camera:low_angle|space:foreground_occlusion
shot_size:wide|narrative:reverse
```

禁止：

```text
机位|色调
光色|机位
只换颜色
没有 category:
category 不在枚举内
```

### 4.7 覆盖率

搜索覆盖：

```text
硬门槛：≥26%
目标上限：39%（软目标，不因超过而失败）
```

实际使用：

```text
硬门槛：≥13%
目标上限：26%（软目标，不因超过而失败）
```

预排使用：

```text
硬门槛：≥13%
目标上限：26%（软目标，不因超过而失败）
```

计算：

```text
T_total = audio_duration
T_search = Σ min(5s, 每个唯一 keep + score≥3 的候选可承载时长)
T_used = 实际 shot_plan 中真实/搜索素材时长
planned_usage = pre_shot 中真实/搜索素材时长 / T_total
```

排除：

```text
_AI
i2v
data_card
```

P0 只是优先级，不是百分比。  
P0 不设 26% 上限。

搜索优先级：

```text
人物 > 作品 > 产品 > 公司/机构 > 地址/地标
> 直接关联物 > 概念/氛围
```

关键人物、作品、产品、地标优先占用覆盖率和素材预算。  
氛围图不得挤掉 P0。

搜索覆盖不足时的补法：

```text
人物
→ 作品
→ 产品
→ 公司/机构
→ 地址/地标
→ 直接关联物
→ 概念/氛围
```

优先级：

```text
人物 > 作品 > 产品 > 公司/机构 > 地址/地标
```

搜索覆盖低于 26%：

```text
禁止进入 API
禁止写 READY
先补 P0 候选
```

搜索覆盖超过 39%：

```text
软目标提示
不因此拒绝
```

## 5. 步骤2.5b：素材落位

```text
registry status=approved
→ 才允许复制到 Agent_Work/shot_plan/footage
```

footage 白名单：

```text
role ∈ {person, work, place, archive, broll, visual, shot}
```

硬排除：

```text
lip_sync_source
data_card
```

`lip_sync_source` 只进 `VO_face render/`，永不复制到 footage。  
`data_card` 只进 `shot_plan/data_cards/`，永不复制到 footage。

核心实体、数据卡、face 资产、visual selection 都必须进入：

```text
EPxx_asset_registry.csv
```

不得各自维护第二套状态。

数据卡不进 footage。  
logo 不进 footage。  
源图/人工 refs 不直接进 footage。

## 6. 步骤3：Lip-sync

### 6.1 角色图来源

固定文件：

```text
<Project>/VO_face render/character_ref.png
```

这是唯一角色图来源。

asset_registry 登记：

```text
asset_id = character_ref
role = lip_sync_source
source_type = upload
status = approved
file = VO_face render/character_ref.png
```

如果角色图本身是 AI 生成，`source_type=ai`；用户上传则 `upload`。  
路径不变。

不是 visual_bible  
不是 P0  
不是真实人物 plate  
不是书封/海报

### 6.2 选择哪些 P

先算每个 P 的实际口播时长：

```text
vo_sec = 该 P 的 VO_render/EPxx_Pxx_vo.mp3 实际时长
```

Lip-sync 选择规则：

```text
首 P
+ 尾 P
+ 所有 vo_sec < 25s 的 P
```

重复的 P 去重。  
`vo_sec` 不是 plan 估算值，不是 `en_sec`，是实际口播音频时长。

selection 文件：

```text
EPxx_lipsync_selection.csv
```

字段：

```text
P
face_asset_id
required
vo_sec
```

规则：

```text
required=true 的 P 集合
必须正好等于 {首 P, 尾 P, 所有 vo_sec<25s 的 P}
```

### 6.3 输入输出

输入：

```text
VO_render/EPxx_Pxx_vo.mp3
VO_face render/character_ref.png
```

face 必须在 registry：

```text
role = lip_sync_source
status = approved
file = VO_face render/character_ref.png
```

输出：

```text
VO_face render/EPxx_Pxx_lipsync.mp4
VO_face render/EPxx_lipsync_manifest.csv
```

manifest 字段：

```text
P
face_asset_id
audio_file
video_file
status
vo_sec
sha256
```

要求：

```text
P 集合 == selection required=true 的 P
status 全部 ok
audio_file 在 VO_render/
video_file 在 VO_face render/
sha256 与视频一致
```

### 6.4 不变

```text
sentence_timing
P 划分
音频
```

Lip-sync 后只改变口型视频，不改这三项。

Lip-sync 成片只作后期二次制作素材：

```text
进 lipsync_manifest
进 READY
不进入 shot_plan
不进入 media_manifest
不进入 footage
```

## 7. 步骤4：i2v、shot_plan、READY

### 7.1 i2v plan

每个 i2v 首帧必须先过：

```text
scripts/prepare_i2v_frame.py
```

产物：

```text
Agent_Work/shot_plan/i2v_frames/EPxx_Pxx_<unit>_16x9.jpg
Agent_Work/shot_plan/i2v_frames/EPxx_Pxx_<unit>_16x9.jpg.json
```

要求：

```text
16:9 cover-crop
不拉伸
target_size 16:9
.json 写 source / crop_box / mode / stretched
```

asset_registry 登记：

```text
role = i2v_frame
file = 已处理 16:9 图
sha256 / dhash 必填
```

硬规则：

```text
未过 prepare_i2v_frame.py 的原始图不得提交 i2v
所有网络搜索的人物不得裁切、不得进入 i2v
人物图只能用于人物 plate / persona，不得作为 i2v 首帧
```

先写 EPxx_i2v_plan.csv
first_frame_asset 必填，且必须是 registry 中 role=i2v_frame 的已处理图
unit>=4 的 P 必须做 i2v
unit>=6 且 floor(vo_sec/3)>=4：n = 4..min(8, unit_count, floor(vo_sec/3))
4<=unit<6：n = 1..min(8, unit_count, floor(vo_sec/3))
unit<4 或 floor(vo_sec/3)<4：不做 i2v，用静帧
i2v 3–9s
每条 i2v 使用不同 unit、不同 first_frame
允许插入未使用但匹配的 footage 素材，但不能与已用 asset 重复

### 7.1b 分配器与 lifecycle

asset 绑定由分配器产出，agent 不手写：

```bash
python scripts/assign_assets.py <project> <prefix> --phase plan
python scripts/assign_assets.py <project> <prefix> --phase finalize
```

`plan` 前自动运行：

```text
scripts/check_new_project.py
```

检查输入文件、person.entity_id、data_card.unit_id、visual_units 唯一性。  
不通过则不进入分配。

lifecycle：

```text
人物：approved → person_verified → used_still
静帧：approved → available → selected_still → used_still
i2v： approved → available → selected_frame → framed(16:9)
      → i2v_source（原图作废）→ 成片 used_i2v
```

不变式：

```text
I1 role=person 永不进 i2v
I2 visual_id 只消耗一次
I3 原图 selected_frame 后作废，不可再作静帧
```

### 7.2 shot_plan

```text
每个 sentence 至少一镜
图片 1.5–5s
i2v 3–9s
总时长等于完整音频
不得重叠
不得重复使用同一个 (P, asset_id)
```

字段至少：

```text
placement_id
P
sentence_id
t_in
t_out
asset_id
asset_type
role
motion
status
plate_person
plate_ai
plate_person_verified
visual_unit_id
```

### 7.3 验证

```text
scripts/validate_shot_plan.py <project_dir> EPxx
scripts/check_pipeline.py <project_dir> EPxx 4
```

### 7.4 Manifest 区分

```text
asset_manifest.csv
  上游单端：asset_id / file / exists / sha256 / size / used_in

media_manifest.csv
  下游双端：asset_id / source_file / mirror_file / sha256 / mirror_sha256 / size / match
```

READY 使用 `media_manifest.csv`，`match=true` 才允许渲染。

### 7.5 READY

`EPxx_READY.json` 必须包含：

```text
status = ready
run_id
finished_at
sentence_timing
shot_plan
asset_table
media_manifest
content_plan
step25_review
asset_registry
plate_meta
lipsync_manifest
audio_duration
counts
```

没有：

```text
media_manifest
valid shot_plan
lip-sync manifest
```

不得写 READY。

`step25_review.json` 必须是独立 gate 输出：

```text
reviewer_mode = independent_gate
evidence = [gate 名称或证据文件]
checks 全 pass
```

agent 手写一个 `status=PASS` 不构成通过。

### 7.6 中英双语_生产P（后期参考）

文件：

```text
EPxx_中英双语_生产P.txt
```

内容：

```text
P 编号
ASSETS: 该 P 的素材路径
EN: 时间码
ZH: 中文段
EN: 英文段
```

用途：

```text
只给后期人员查看
不是 TTS 输入
不是 READY 文件
不交付下游
不进入 media_manifest
```

生产P可以包含更细的镜头/素材信息；它不替代 `shot_plan`。  
下游只读 `READY` 与正式交付文件。

## 8. 资产与素材规则

### 8.1 命名

```text
EPxx_...
```

AI 图必须含 `AI` 或 `_AI_01`。  
不覆盖旧文件。  
不把跨项目素材混入。

### 8.2 去重

```text
visual_id = dHash 16 hex
dhash = dHash 16 hex
sha256 = 文件哈希
```

asset_registry 必须记录：

```text
sha256
dhash
visual_id
source_url
```

按 sha256 + dHash + source_url 去重。  
重复候选拒绝，不进入 footage。

gate2b 检查：

```text
sha256 唯一
dhash 唯一
visual_id 唯一
registry.sha256 == 实际文件 sha256
```

### 8.3 真实人物

第一次出现必须有：

```text
真实本人肖像
plate_person
source
verified=true
```

剪影、背影、相似脸、AI 角色都不算。  
第二次出现不强制。

### 8.4 plate_meta 对接

```text
entity_register.first_sentence_id
  = entity_occurrence.sentence_id

entity_occurrence.first_appearance=true
  → shot_plan 该 sentence 必须有 plate_person

asset_registry.visible_person
  → shot_plan.plate_person

verified_asset_ids
  → plate_person_source / verified
```

`EPxx_plate_meta.csv` 由 shot_plan 派生：

```text
placement_id
P
sentence_id
t_in
plate_time
plate_place
plate_event
plate_person
plate_person_source
plate_person_verified
```

`t_in` 是显示起点，不使用 plate_out。  
plate 持续到下一个 placement 的 `t_in`。  
空 `plate_person` 是素材缺口，不是合规。

`plate_place` / `plate_event`：

```text
只从解析文档、sentence 或 shot_brief 的明确字段取
没有明确值 → 留空
不得从氛围图推断
```

留空不是错误；编造才是错误。

### 8.5 权属

asset_registry 必须记录：

```text
source_url
license
author
retrieved_at
```

核心角色 `person / work / product / place / archive / lip_sync_source`：

```text
四个字段都不能为空
```

许可只记录，不作为唯一门槛；但核心人物、书封、海报、档案必须可追溯。

gate2b 检查：

```text
approved + ownership role
→ source_url / license / author / retrieved_at 全部非空
```

## 9. 生成规则

### 9.1 提示词字段

```text
GENRE
TONE
CHARGE
CASTING
SUBJECT
ALLOWED PROXIES
FORBIDDEN
LIGHT / CAMERA
```

`CHARGE: high` 只提高构图、距离、视线、权力关系，不放开裸露、性行为、暴力奇观。

### 9.2 Casting

不设全局固定比例。

```text
时代 + 地点 + 叙事决定
历史场景以该时代该地主要人群为主
mixed 必须有叙事理由
```

不为多样性硬塞无关族裔面孔。

### 9.3 实体优先

```text
人物 / 书封 / 海报 / 产品 / 地标 / 档案
→ online_search
→ 真实图
→ 人工
→ 仍不可用才 AI
```

AI 不得伪造：

```text
真实人物
具体书封
电影海报
新闻截图
档案文字
```

## 10. 下游交接

下游只读：

```text
EPxx_READY.json
EPxx_shot_plan.csv
EPxx_media_manifest.csv
EPxx_asset_registry.csv
EPxx_素材定位总表.json
EPxx_plate_meta.csv
EPxx_中英双语_orig.txt
```

`orig` 的 Outro / 来源 / Sources 由下游查阅并引用。

## 11. 参考文件

```text
references/fact-check-protocol.md
references/pronunciation.md
references/writing-stage.md
references/writing-playbook.md
references/qa-rubric.md
references/production-material-pass.md
references/entity-register.md
references/person-plate-contract.md
references/step25-gate.md
references/symbolic-visual-prompts.md
references/data-visual-prompts.md
references/concept-proxy-grammar.md
references/runninghub-seedream.md
references/confirmed-decisions.md
references/attention-budget.md
references/execution-runbook.md
references/directory-contract.md
references/third-party-review.md
```

执行层：

```text
workflow.json
policy/default.json
contracts/entity_register.json
contracts/entity_occurrence.json
contracts/asset_registry.json
contracts/shot_plan.json
contracts/api_gen_log.json
contracts/visual_units.json
contracts/pre_shot_plan.json
contracts/i2v_plan.json
contracts/spare_i2v.json
contracts/search_candidate_pool.json
contracts/lipsync_selection.json
contracts/lipsync_manifest.json
contracts/fact_check.json
contracts/redline_review.json
contracts/data_inventory.json
contracts/data_card_inventory.json
gates/
tests/
```

脚本：

```text
scripts/check_entity_register.py
scripts/check_core_entities.py
scripts/validate_shot_plan.py
scripts/check_pipeline.py
scripts/check_structure.py
scripts/check_credentials.py
scripts/build_asset_manifest.py
scripts/build_media_manifest.py
scripts/time_coverage.py
scripts/koubo.py
scripts/step25_review.py
scripts/prepare_i2v_frame.py
scripts/runninghub_seedream.py
scripts/runninghub_multiref.py
```

## 12. 禁止

```text
先 API 后搜索
用 AI 替代 P0
用氛围图替代关键人物/作品/产品/地标
跳过 entity 搜索门闸
跳过 media_manifest 写 READY
重复使用同一 (P, asset_id)
覆盖旧资产
把数据卡当 footage
```

## 13. 已确认决策

完整矩阵：

```text
references/confirmed-decisions.md
```

只有 `CONFIRMED` 条目可以强制执行。  
`PENDING` 不是规则，`REJECTED` 不得再用。

## 14. 注意力预算

```text
20% 全局总线
60% 当前阶段门闸
20% 下一阶段依赖与回归
```

每阶段切换先过五问：

```text
P0 是否完整？
搜索是否有 3 类来源记录？
资产是否在 registry？
shot_plan 是否有时长/资产/覆盖？
是否真的可以 READY？
```

完整规则：

```text
references/attention-budget.md
```
