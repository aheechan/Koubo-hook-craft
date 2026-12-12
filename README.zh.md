# Koubo Hook Craft

**中文** | [English](README.md)

**版本：v0.1.83**  
**Skill 内部版本：v183**  
**定位：口播视频上游生产系统，不负责最终渲染。**

`koubo-hook-craft` 把已经写好的中英文口播稿，变成可交给 `video-explainer` 渲染的 1080p 视频资产包。

覆盖：

```text
事实核对
→ 红线审查
→ P 划分
→ TTS / sentence_timing / SRT
→ 实体与搜索
→ 数据卡
→ visual_units
→ API 生图
→ asset_registry / footage
→ Lip-sync
→ i2v / shot_plan
→ media_manifest / plate_meta
→ step25 / READY
```

---

## 1. 新项目从哪开始

新 agent 先读：

[START-HERE.md](START-HERE.md)

```bash
python scripts/koubo.py init <project>
```

`init` 会：

```text
建 Agent_Work / VO_render / VO_face render
复制 templates/*.csv 空表头
```

新项目直接使用 v5：

```text
asset_registry.lifecycle
asset_registry.entity_id
```

新项目不需要 `migrate_roles.py`。

---

## 2. 新项目主流程

```text
step0   目录 / 凭据
step1a  事实 / 红线 / P 划分
step1b  TTS / sentence_timing / SRT
step2.5 实体 / 搜索 / data / visual_units
step2.6 API 生图
step2.5b asset_registry / footage
step3   Lip-sync
step4   i2v / shot_plan / media / plate / step25
ready
```

核心命令：

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py next <project>
python scripts/koubo.py gate <project> --step stepX --dry-run
python scripts/koubo.py advance <project>
python scripts/koubo.py ready <project>
```

---

## 3. 分配器

素材绑定不手写，由分配器产出：

```bash
python scripts/assign_assets.py <project> <prefix> --phase plan
python scripts/assign_assets.py <project> <prefix> --phase finalize
```

`plan` 前自动运行：

```text
scripts/check_new_project.py
```

检查：

```text
production_plan
entity_register
entity_occurrence
visual_units
asset_registry
sentence_timing
person.entity_id
data_card.unit_id
```

`plan` 产出：

```text
pre_shot_plan.csv
i2v_plan.csv
asset_registry.lifecycle
```

`finalize` 产出：

```text
shot_plan.csv
media_manifest.csv
spare_i2v.csv
asset_registry 终态
```

`finalize` 自动把 shot 资产复制到：

```text
<Project>/delivery/
```

`media_manifest` 的 `match` 才能为 true。

---

## 4. 主要功能

### 4.1 写作与事实

```text
confirmed / corrected / qualified / paraphrase /
secondary / unverified / interpretation /
author_argument / disputed / political_context
```

`unverified` 不进入 TTS。

### 4.2 搜索

```text
≥3 query
≥3 类来源
至少 1 类 web_search
```

候选池：

```text
EPxx_search_candidate_pool.csv
asset_id / file / decision / match_score / duration / source_url
```

评分 1–5，`keep + score>=3` 计入覆盖。

### 4.3 覆盖率

```text
搜索覆盖：硬门槛 ≥26%，软目标 ≤39%
实际使用：硬门槛 ≥13%，软目标 ≤26%
预排使用：硬门槛 ≥13%，软目标 ≤26%
```

### 4.4 资产

```text
asset_registry 是唯一事实源
图片 1.5–5s
i2v 3–9s
同一 (P, asset_id) 不重复
sha256 / dhash / source_url / license / author / retrieved_at
```

lifecycle：

```text
available
person_verified
selected_still
used_still
selected_frame
framed
i2v_source
used_i2v
spare
```

### 4.5 i2v

```text
unit_count >= 4：i2v 必选
unit_count < 4：不做 i2v
```

条数：

```text
unit>=6 且 floor(vo_sec/3)>=4：
n = 4..min(8, unit_count, floor(vo_sec/3))

4<=unit<6：
n = 1..min(8, unit_count, floor(vo_sec/3))
```

首帧：

```text
必须先过 scripts/prepare_i2v_frame.py
16:9 cover-crop
输出图 + .json
asset_registry role=i2v_frame
```

网络搜索的人物：

```text
不得裁切
不得进入 i2v
```

### 4.6 Lip-sync

角色图固定：

```text
<Project>/VO_face render/character_ref.png
```

选择：

```text
首 P + 尾 P + 所有 vo_sec < 25s 的 P
```

`vo_sec` 是该 P 实际口播音频时长。

输出：

```text
VO_face render/EPxx_Pxx_lipsync.mp4
VO_face render/EPxx_lipsync_manifest.csv
```

Lip-sync 只作后期二次制作素材：

```text
进 lipsync_manifest
进 READY
不进 shot_plan
不进 media_manifest
不进 footage
```

---

## 5. 优势

### 5.1 新项目开箱即用

`init` 自动铺表头，`check_new_project` 自动预检，`assign_assets` 自动分配。

### 5.2 执行可验证

```text
gate 不通过 → 不能进入下一步
```

### 5.3 分配器是唯一写源

```text
agent 不手写 pre_shot 绑定
不手改 lifecycle
```

### 5.4 交付可对账

```text
R1 asset_type ↔ media_type
R2 i2v 集合
R3 孤儿
R5 manifest 覆盖
R6 READY counts
R7 pre_shot ↔ shot_plan
```

### 5.5 下游边界清楚

```text
Agent_Work/Manual_Tipz
  下游产物目录
  不触发 gate
  不检查

<Project>/delivery
  镜像根
  不在 Agent_Work 下
```

---

## 6. 目录结构

```text
Koubo-hook-craft/
  SKILL.md
  START-HERE.md
  workflow.json
  VERSION
  README.md
  README.zh.md
  CHANGELOG.md
  LICENSE
  requirements.txt
  .gitignore
  policy/
  contracts/
  gates/
  scripts/
  references/
  templates/
  assets/
  examples/
  tests/
  docs/
```

项目运行目录：

```text
<Project>/
  Agent_Work/
    online_search/
    shot_plan/
      footage/
      data_cards/
      i2v/
      i2v_frames/
    state/
  VO_render/
  VO_face render/
  delivery/
```

---

## 7. 快速开始

### 7.1 安装

下面两种方式任选其一。

**从发布包安装（不需要 git）：**

1. 打开 [Releases](https://github.com/aheechan/Koubo-hook-craft/releases)，在 `v0.1.83` 下下载 `Koubo-hook-craft_v0.1.83.zip`。
2. 解压到任意目录，压缩包内只有一个 `Koubo-hook-craft_v0.1.83/` 文件夹。
3. 在该文件夹内安装依赖：

```bash
python -m pip install -r requirements.txt
```

需要核对完整性时，用同一 Release 里的 `SHA256SUMS.txt` 校验下载文件。

**从源码安装：**

```bash
git clone https://github.com/aheechan/Koubo-hook-craft.git
cd Koubo-hook-craft
python -m pip install -r requirements.txt
```

### 7.2 凭据

```powershell
$env:API_GATEWAY="http://<gateway>:8000"
$env:COMFY_URL="http://<comfy>:8188"
$env:COMFY_API_TOKEN="<token>"
$env:RUNNINGHUB_API_KEY="<key>"
```

### 7.3 建项目

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py next <project>
```

### 7.4 分配

```bash
python scripts/assign_assets.py <project> <prefix> --phase plan
python scripts/assign_assets.py <project> <prefix> --phase finalize
```

### 7.5 验收

```bash
python scripts/koubo.py gate <project> --step step4
python scripts/koubo.py ready <project>
```

---

## 8. 旧项目

只有已有旧 `asset_registry.csv` 的项目才需要：

[references/legacy-migration.md](references/legacy-migration.md)

新项目不需要。

---

## 9. 已知限制

```text
视觉识别 gate 尚未接入
TTS 只接收 text，无 voice / speed / SSML
专名发音依赖 tts_text / pronunciation.md
中文 TTS 需要独立中文轨
R4 visual 去重为 visual_id 精确唯一
```

---

## 10. 版本

```text
Release: v0.1.83
Skill:   v183
```

迭代记录：

[CHANGELOG.md](CHANGELOG.md)

架构说明：

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

GitHub 发布：

[docs/PUBLISHING.md](docs/PUBLISHING.md)

---

## 11. 许可

MIT，见 [LICENSE](LICENSE)。
