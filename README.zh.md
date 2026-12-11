# Koubo Hook Craft

**中文** | [English](README.md)

**版本：v0.1.74**  
**Skill 内部版本：v174**  
**定位：口播视频上游生产系统，不负责最终渲染。**

`koubo-hook-craft` 把已经写好的中英文口播稿，变成可交给 `video-explainer` 渲染的 1080p 视频资产包。

它覆盖从脚本到 `READY` 的完整上游：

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

最终动效、版式、逐帧渲染由 `video-explainer` 负责。

---

## 1. 它解决什么问题

口播视频制作最容易失控的不是“不会写 prompt”，而是：

```text
事实没核完就先找图
核心人物/作品用 AI 替代
搜索没跑完就先调 API
目录越做越乱
字段越改越漂移
Lip-sync 选 P 靠临时判断
shot_plan 和媒体文件对不上
READY 靠手工写
```

这个 skill 把这些动作变成：

```text
状态机
合同
门闸
证据
人工批准点
```

它不保证内容一定好看，但保证：

```text
阶段不能跳过
字段不能漂移
路径不能乱放
没有 gate 不能 READY
```

---

## 2. 核心设计：A′

### 2.1 状态机

```text
step0   目录 / 凭据
step1a  事实 / 红线 / P 划分
step1b  TTS / sentence_timing / SRT
step2.5 实体 / 搜索 / data / visual_units / pre_shot
step2.6 API 生图
step2.5b asset_registry / footage
step3   Lip-sync
step4   i2v / shot_plan / media / plate / step25
ready
```

状态保存在：

```text
<project>/Agent_Work/state/EPxx_state.json
```

`gate fail`：

```text
不 advance
连续 3 次 fail → blocked
```

### 2.2 单一入口

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py status <project>
python scripts/koubo.py next <project>
python scripts/koubo.py advance <project>
python scripts/koubo.py gate <project> --step step2.5 --dry-run
python scripts/koubo.py approve <project> unblock --unblock
python scripts/koubo.py ready <project>
```

### 2.3 合同

```text
contracts/
  entity_register.json
  entity_occurrence.json
  asset_registry.json
  shot_plan.json
  api_gen_log.json
  visual_units.json
  pre_shot_plan.json
  i2v_plan.json
  search_candidate_pool.json
  lipsync_selection.json
  lipsync_manifest.json
  fact_check.json
  redline_review.json
  data_inventory.json
  data_card_inventory.json
```

字段、主键、枚举、必填项由合同定义，不靠记忆。

### 2.4 门闸

```text
gates/
  gate0_structure.py
  gate1a_writing.py
  gate1b_writing.py
  gate2_search.py
  gate2c_api.py
  gate2b_asset.py
  gate3_lipsync.py
  gate4_shot_ready.py
```

每个 gate 只做“通过 / 不通过”，并把证据写入：

```text
Agent_Work/state/EPxx_gate_*.json
```

### 2.5 step25

`step25_review.py` 重新运行：

```text
gate0
gate1a
gate1b
gate2_search
gate2c_api
gate2b_asset
gate3_lipsync
```

gate4 主动运行它，不信任 agent 手写的 `step25_review.json`。

---

## 3. 主要功能

### 3.1 写作与事实

```text
事实状态：confirmed / corrected / qualified / paraphrase /
secondary / unverified / interpretation / author_argument /
disputed / political_context
```

`unverified` 不得进入 TTS。

红线检查：

```text
first_person_experience
fake_deadline
threat
correlation_as_causation（人工）
```

### 3.2 搜索

每个实体：

```text
≥3 query
≥3 类 source_classes
至少 1 类 bing / google / baidu
```

来源类别：

```text
web_search
open_gallery
museum
archive
official
```

候选池：

```text
EPxx_search_candidate_pool.csv
asset_id / file / decision / match_score / duration / source_url
```

`match_score` 0–4，`keep + score>=3` 才计入覆盖。

### 3.3 覆盖率

```text
搜索覆盖：硬门槛 ≥26%，软目标 ≤39%
实际使用：硬门槛 ≥13%，软目标 ≤26%
预排使用：硬门槛 ≥13%，软目标 ≤26%
```

P0 是优先级，不是百分比。

### 3.4 资产

```text
asset_registry 是唯一事实源
图片 1.5–5s
i2v 3–9s
同一 (P, asset_id) 不重复
sha256 / dhash / source_url / license / author / retrieved_at
```

### 3.5 i2v

```text
unit_count(P) >= 4：i2v 必选
unit_count(P) < 4：不做 i2v

n_i2v = 4..min(8, unit_count, floor(vo_sec/3))

floor(vo_sec/3) < 4
→ 不做 i2v，用静帧
```

### 3.6 Lip-sync

角色图固定：

```text
<Project>/VO_face render/character_ref.png
```

选择：

```text
首 P
+ 尾 P
+ 所有 vo_sec < 25s 的 P
```

`vo_sec` 是该 P 实际口播音频时长，不是 `en_sec`。

### 3.7 语言

支持：

```text
zh
en
bilingual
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

---

## 4. 优势

### 4.1 执行可验证

不是“文档说应该这样”，而是：

```text
gate 不通过 → 不能进入下一步
```

### 4.2 变更可控

阈值在：

```text
policy/default.json
```

字段在：

```text
contracts/
```

步骤在：

```text
workflow.json
```

不是散落在多个 prompt 里。

### 4.3 可追溯

每个 gate 输出：

```text
checks
evidence
artifact hash
```

失败先看：

```text
Agent_Work/state/EPxx_gate_*.json
```

### 4.4 适合无人值守

```text
state 记录当前步骤
gate 阻断错误推进
3 次失败自动 blocked
approve --unblock 解封
```

### 4.5 适合多项目复用

```text
policy/default.json        全项目共享
policy/<prefix>.json       单项目覆盖
```

不把单项目规则写进默认策略。

---

## 5. 目录结构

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
    _archive_YYYYMMDD/
  VO_render/
  VO_face render/
    character_ref.png
```

---

## 6. 快速开始

### 6.1 安装

下面两种方式任选其一。

**从发布包安装（不需要 git）：**

1. 打开 [Releases](https://github.com/aheechan/Koubo-hook-craft/releases)，在 `v0.1.74` 下下载 `Koubo-hook-craft_v0.1.74.zip`。
2. 解压到任意目录，压缩包内只有一个 `Koubo-hook-craft_v0.1.74/` 文件夹。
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

需要：

```text
Python 3.10+
ffmpeg
ComfyUI / API gateway
RunningHub key（可选，i2i 用）
```

### 6.2 凭据

```powershell
$env:API_GATEWAY="http://<gateway>:8000"
$env:COMFY_URL="http://<comfy>:8188"
$env:COMFY_API_TOKEN="<token>"
$env:RUNNINGHUB_API_KEY="<key>"
```

检查：

```bash
python scripts/check_credentials.py
```

### 6.3 建项目

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py next <project>
```

### 6.4 跑门闸

```bash
python scripts/koubo.py gate <project> --step step1a --dry-run
python scripts/koubo.py gate <project> --step step1a
python scripts/koubo.py advance <project>
```

### 6.5 READY

```bash
python scripts/koubo.py ready <project>
```

---

## 7. 已知限制

```text
1. 视觉识别 gate 尚未接入（D4）
   close_read_assets 只生成 worklist，不做视觉判断

2. TTS 只接收 text
   没有 voice / speed / SSML / 发音词典接口

3. 专名发音需要 references/pronunciation.md
   通过 tts_text 重拼，不能改字幕

4. 中文 TTS 需要独立中文轨
   不能和英文混成一条

5. variation_axes 已改为 category:value
   旧格式不再兼容

6. step25 是同一套 gate 重跑
   不是独立 reviewer / 人类审查
```

---

## 8. 版本

```text
Release: v0.1.74
Skill:   v174
```

迭代记录：

[CHANGELOG.md](CHANGELOG.md)

架构说明：

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

使用入口：

[START-HERE.md](START-HERE.md)

---

## 9. 许可

MIT，见 [LICENSE](LICENSE)。
