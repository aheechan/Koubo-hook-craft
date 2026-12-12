# START HERE — koubo-hook-craft

版本：v183  
入口：新 agent 先读这一页，再读 `SKILL.md`。

## 0. 开始前只问三件事

```text
1. 本条片子的生产语言？
   zh / en / bilingual

2. COMFY_API_TOKEN？
   TTS / i2v / Lip-sync 共用

3. RUNNINGHUB_API_KEY？
   i2i / 文生图 / 图生图
```

其余参数使用默认值，agent 直接开始执行。

默认地址：

```text
API_GATEWAY=http://192.168.0.109:8000
COMFY_URL=http://192.168.0.109:8188
```

### 0.1 新项目启动清单

```text
1. koubo init
   → 自动复制 templates/ 的空表头
2. asset_registry 使用 v5:
   role / lifecycle / entity_id 从第一天填写
3. assign_assets --phase plan
   → 先自动运行 check_new_project.py
4. assign_assets --phase finalize
```

## 1. 默认执行顺序

```text
step0  目录 / 凭据
step1a 事实 / 红线 / P 划分
step1b TTS / sentence_timing / SRT
step2.5 实体 / 搜索 / data / visual_units / pre_shot
step2.6 API 生图
step2.5b asset_registry / footage
step3  Lip-sync
step4  i2v / shot_plan / media / plate / step25
ready
```

`Agent_Work/Manual_Tipz/` 是下游产物目录：

```text
不属于本 skill
不触发任何 gate
不检查
```

命令：

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py next <project>
python scripts/koubo.py advance <project>
python scripts/koubo.py gate <project> --step stepX --dry-run
python scripts/koubo.py ready <project>
```

gate fail 先读：

```text
Agent_Work/state/EPxx_gate_*.json
```

## 2. 语言

### 中文成片

```text
VO_render/EPxx_ZH_Pxx_vo.mp3
VO_render/EPxx_ZH_full.mp3
EPxx_sentence_timing_zh.json
EPxx_ZH.srt
```

### 英文成片

```text
VO_render/EPxx_Pxx_vo.mp3
VO_render/EPxx_EN_full.mp3
EPxx_sentence_timing.json
EPxx_EN_full.srt
```

### 双语

```text
中文稿用于内容 / 字幕 / 校对
英文稿用于英文版
两条音轨不能混成一条
```

Lip-sync 的 `vo_sec` 取**实际成片音轨**的 P 时长。

## 3. P 与素材

```text
P 20–35s，+5s 容忍
sentence 1.5–9s
```

每 P 静帧：

```text
图片 1.5–5s
同一 (P, asset_id) 不可重复
```

所需不同 asset 数：

```text
ceil(P 时长 / 5s)
```

不够就补 unit，不允许重复同一张图硬填。

## 4. i2v

```text
unit_count(P) >= 4：i2v 必选
unit_count(P) < 4：不做 i2v，用静帧
```

条数：

```text
unit>=6 且 floor(vo_sec/3)>=4：
n = 4..min(8, unit_count, floor(vo_sec/3))

4<=unit<6：
n = 1..min(8, unit_count, floor(vo_sec/3))
```

如果：

```text
floor(vo_sec / 3) < 4
```

该 P 不做 i2v，改用静帧。

约束：

```text
每条 i2v 3–9s
不同 visual_unit
不同 first_frame
同一 (P, unit_id) 不重复
```

### 4.1 首帧预处理

每个 i2v 首帧必须先过：

```text
scripts/prepare_i2v_frame.py
→ 16:9 cover-crop
→ 输出图 + .json
→ registry role=i2v_frame
```

硬规则：

```text
未过脚本的原始图不得提交 i2v
网络搜索的人物不得裁切、不得进入 i2v
```

### 4.2 分配器（唯一写源）

素材绑定不手写，由分配器产出：

```bash
python scripts/assign_assets.py <project> <prefix> --phase plan
python scripts/assign_assets.py <project> <prefix> --phase finalize
```

`plan` 产出：

```text
pre_shot_plan.csv
i2v_plan.csv
asset_registry.lifecycle
```

`plan` 会先运行：

```text
scripts/check_new_project.py
```

缺文件、缺列、person 缺 entity_id、data_card 缺 unit_id：

```text
直接 fail
不进入分配
```

`finalize` 产出：

```text
shot_plan.csv
media_manifest.csv
spare_i2v.csv
asset_registry 终态
```

mirror 根：

```text
<Project>/delivery/
```

不在 `Agent_Work/` 下。

lifecycle：

```text
人物：
  approved → person_verified → used_still

静帧：
  approved → available → selected_still → used_still

i2v：
  approved → available → selected_frame → framed(16:9)
  → i2v_source（原图作废）
  → 成片 used_i2v
```

不变式：

```text
I1 role=person 永不进 i2v
I2 visual_id 只消耗一次
I3 原图 selected_frame 后作废
```

不要手写 `pre_shot` 的 asset 绑定。  
不要手改 `asset_registry.lifecycle`。

## 5. Lip-sync

角色图固定：

```text
<Project>/VO_face render/character_ref.png
```

选择规则：

```text
首 P
+ 尾 P
+ 所有 vo_sec < 25s 的 P
```

`vo_sec` 是该 P 实际口播音频时长。

选择文件：

```text
EPxx_lipsync_selection.csv
P / face_asset_id / required / vo_sec
```

输出：

```text
VO_face render/EPxx_Pxx_lipsync.mp4
VO_face render/EPxx_lipsync_manifest.csv
```

manifest：

```text
P / face_asset_id / audio_file / video_file /
status / vo_sec / sha256
```

## 6. 搜索

来源类别：

```text
web_search
open_gallery
museum
archive
official
```

每个实体至少：

```text
3 条 query
3 类来源
至少 1 类 bing / google / baidu
```

候选池：

```text
EPxx_search_candidate_pool.csv
asset_id / file / decision / match_score / duration / source_url
```

评分：

```text
1 无关
2 弱相关
3 相关但不可用
4 可用
5 高度匹配
```

只有：

```text
decision=keep
match_score>=3
```

才计入搜索覆盖。

## 7. 时间

```text
production_plan.duration = 纯语音
sentence_timing.audio_duration = P 语音 + P 间静音
```

句级 timing：

```text
TTS 后按 P 合成 audio
→ faster-whisper 回测
→ sentence_timing / SRT
```

不用估算值伪造句级时间。

### 7.1 生产P

```text
EPxx_中英双语_生产P.txt
```

只给后期人员看：

```text
不是 TTS 输入
不是 READY 文件
不交付下游
不进入 media_manifest
```

### 7.2 orig 的 Outro 与来源

`EPxx_中英双语_orig.txt` 包含：

```text
## Outro / 结尾
## 来源
## Sources
```

Outro 默认不进 P、不进 TTS，用于片尾卡。  
来源不进入 TTS，但作为下游引用依据，必须保留。

## 8. plate

```text
plate_place / plate_event
只从解析文档明确字段取
没有明确值 → 留空
不得从氛围图推断
```

## 9. 发音

TTS 只传 text，因此专名用独立的 `tts_text` 重拼，不改字幕文本。

见：

```text
references/pronunciation.md
```

## 10. 不要做的事

```text
不要复用旧 TTS / 旧 timing 冒充重跑
不要手写 READY
不要让 agent 自己宣布 PASS
不要把 character_refs 当角色图目录
不要把 VO_face render 当 TTS
不要自己扩展 Lip-sync 选 P 规则
不要手写 pre_shot 的 asset 绑定
不要手改 asset_registry.lifecycle
不要把已作废的 i2v_source 原图再当静帧
```

## 11. variation_axes

格式：

```text
category:value
```

示例：

```text
camera:low_angle|space:foreground_occlusion
```

规则：

```text
至少 2 个不同 category
category 必须在枚举内
tone / color 不算独立轴
第 3 次重复必须含 space 或 narrative
```

