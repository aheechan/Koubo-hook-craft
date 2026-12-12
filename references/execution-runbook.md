# 完整执行手册（v155）

本文件是 `SKILL.md` 的执行细化版。  
发生冲突时，以 `SKILL.md` + `confirmed-decisions.md` 为准。

## 0. 项目建立

```text
ep-XX <English Title>/
  Agent_Work/
    online_search/
      image/
        candidates/
        api_gen/
        api_gen_refs/
      video/
      entity/
      visual_units/
        search/
        search_all/
      logs/
    shot_plan/
      footage/
      data_cards/
      i2v/
      i2v_frames/
    state/
    _archive_YYYYMMDD/
  VO_render/
  VO_face render/
  EPxx_...
```

产出：

```text
EPxx_source_zh.txt
EPxx_source_en.txt
EPxx_中英双语_orig.txt
EPxx_visual_bible.md
```

`orig` 是确认基线，改稿只改 orig，不新增 v1/v2/v7。

---

## 1. 步骤1a：事实、红线、P

### 1.1 事实

产出：

```text
EPxx_fact_check.csv
```

状态：

```text
confirmed / corrected / qualified / paraphrase / secondary / unverified /
interpretation / author_argument / disputed / political_context
```

`unverified` 不得进 TTS。

红线：

```text
EPxx_redline_review.csv
review_id / sentence_id / signal / evidence / status / reviewer
```

`status=fail` 不得进 TTS。

### 1.2 P

产出：

```text
EPxx_production_plan.csv
```

```text
P 20–35s，+5s 容忍
```

## 1B. 步骤1b：TTS 与时间轴

### 1.3 TTS

产出：

```text
VO_render/EPxx_Pxx_vo.mp3
VO_render/EPxx_EN_full.mp3
```

静音：

```text
默认 0.7s
P >20s：1.3s
P >33s：1.7s
最后 P：1.3s
```

### 1.4 时间轴

产出：

```text
EPxx_sentence_timing.json
EPxx_EN_full.srt
```

```text
sentence 1.5–9s
```

---

## 2. 实体与人物

### 2.1 entity_register

产出：

```text
EPxx_entity_register.csv
```

17 字段：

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

### 2.2 entity_occurrence

产出：

```text
EPxx_entity_occurrence.csv
```

字段：

```text
sentence_id
P
entity
entity_type
mention_type
matched_alias
required
first_appearance
visual_required
person_plate_status
```

### 2.3 P0

```text
P0 = 人物 / 作品 / 产品 / 地标
```

P0 必须：

```text
verified_identity / verified_edition / verified_logo /
verified_building / verified_archive / verified_reference
```

P0 不得：

```text
AI / 氛围图 / 概念图 / 相似图 / 卡通角色
```

---

## 3. 搜索

### 3.1 来源

每个实体：

```text
≥3 query
≥3 类 source_classes
至少 1 类 bing / google / baidu
```

类别：

```text
web_search
open_gallery
museum
archive
official
```

映射到资产 `source_type`：

```text
web_search   → search
open_gallery → search
museum       → museum
archive      → archive
official     → official
```

`ai` / `api` 只用于生成资产，不用于搜索来源。

### 3.2 日志

```text
EPxx_online_search_log.csv
EPxx_entity_search_log.csv
EPxx_search_retry.csv
EPxx_image_script_match.csv
```

只有 3 类都实际尝试并记录 error/retry，才允许：

```text
no_result
```

否则：

```text
search_pending
```

---

## 4. 数据与视觉单位

### 4.1 数据

```text
EPxx_data_inventory.csv
EPxx_data_card_inventory.csv
Agent_Work/shot_plan/data_cards/
```

一事实一卡。数据卡不走 footage。

### 4.2 attention / shot_brief

```text
EPxx_attention_plan.csv
EPxx_shot_brief.csv
```

### 4.3 visual_units

```text
EPxx_visual_units.csv
```

重复母题：

```text
第 2 次：换 2 轴
第 3 次：换空间关系或叙事功能
```

---

## 5. 预排与覆盖率

产出：

```text
EPxx_pre_shot_plan.csv
```

规则：

```text
图片 1.5–5s
i2v 3–9s
```

指标只统计**真实/搜索素材**：

```text
搜索覆盖：硬门槛 ≥26%，软目标 ≤39%
实际使用：硬门槛 ≥13%，软目标 ≤26%
预排使用：硬门槛 ≥13%，软目标 ≤26%
```

排除：

```text
_AI
i2v
data_card
```

P0 不是百分比，P0 是优先级。

---

## 6. 资产登记与落位

单一事实源：

```text
EPxx_asset_registry.csv
```

核心资产、数据卡、face 资产、visual selection 都必须进入 registry，不得各自维护第二套状态。

状态：

```text
planned / candidate / approved / rejected / used
```

只有 approved 进：

```text
Agent_Work/shot_plan/footage/
```

---

## 7. Lip-sync

角色图固定：

```text
<Project>/VO_face render/character_ref.png
```

选择集：

```text
EPxx_lipsync_selection.csv
P / face_asset_id / required / vo_sec
```

选择规则：

```text
首 P
+ 尾 P
+ 所有 vo_sec < 25s 的 P
```

`vo_sec` 是该 P 实际口播音频时长，不是 plan 估算值，不是 `en_sec`。

输入：

```text
VO_render/EPxx_Pxx_vo.mp3
VO_face render/character_ref.png
approved face asset (role=lip_sync_source)
```

产出：

```text
VO_face render/EPxx_Pxx_lipsync.mp4
VO_face render/EPxx_lipsync_manifest.csv
```

manifest：

```text
P / face_asset_id / audio_file / video_file /
status / vo_sec / sha256
```

Lip-sync 只处理口型，不改 P、TTS、sentence_timing。  
角色头像只属于这一层。

## 8. i2v / shot_plan

首帧必须先过：

```text
scripts/prepare_i2v_frame.py
→ 16:9 cover-crop
→ 图片 + .json
→ asset_registry role=i2v_frame
```

产出：

```text
EPxx_i2v_plan.csv
Agent_Work/shot_plan/i2v/EPxx_Pxx_i2v.mp4
EPxx_shot_plan.csv
```

硬规则：

```text
未过 prepare_i2v_frame.py 的原始图不得提交 i2v
网络搜索的人物不得裁切、不得进入 i2v
```

规则：

```text
每 sentence 至少一镜
图片 1.5–5s
i2v 3–9s
总时长 = 完整音频
无重叠
同一 (P, asset_id) 不重复
```

长句：

```text
≤5s：一镜
>5s：允许拆分或使用 i2v
```

---

## 9. plate_meta

由 shot_plan 派生：

```text
EPxx_plate_meta.csv
```

只保留有 plate 的行：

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

### 9.1 与前步骤的对接键

```text
entity_register.first_sentence_id
        =
entity_occurrence.sentence_id
```

```text
entity_occurrence.first_appearance=true
        →
shot_plan.sentence_id
        →
该 sentence 的 placement 必须有 plate_person
```

```text
asset_registry.visible_person
        →
shot_plan.plate_person
```

```text
entity_register.verified_asset_ids
        →
plate_person_source / verified
```

### 9.2 位置准确性

```text
t_in 是 plate 显示起点
不使用 plate_out
plate_time / place / event 只写该 placement 的事实
plate_person 必须是 entity_occurrence 中的人
```

### 9.3 校验

```text
每个 first_appearance=true 的人物
→ 至少一个 placement 有 plate_person

每个 plate_person 非空
→ 必须出现在 entity_occurrence

每个 visible_person 非空
→ 必须有 plate_person

空 plate_person
→ 是素材缺口，不是合规
```

`plate_meta` 是派生文件，冲突时以 shot_plan 为准。

---

## 10. 媒体清单

```text
asset_manifest.csv
  上游单端

media_manifest.csv
  下游双端
  source_file / mirror_file / sha256 / mirror_sha256 / match
```

READY 使用 media_manifest，`match=true` 才可渲染。

---

## 11. 门闸与 READY

```text
validate_shot_plan.py
check_entity_register.py
check_core_entities.py
time_coverage.py
check_pipeline.py <project> EPxx 4
```

产出：

```text
EPxx_step25_review.json
EPxx_READY.json
```

READY 必须包含：

```text
shot_plan
media_manifest
step25_review
asset_registry
plate_meta
lipsync_manifest
```

没有这些，不得写 READY。

---

## 12. 下游

只读：

```text
EPxx_READY.json
EPxx_shot_plan.csv
EPxx_media_manifest.csv
EPxx_asset_registry.csv
EPxx_plate_meta.csv
EPxx_素材定位总表.json
```

不读 refs / i2i 原始目录。
