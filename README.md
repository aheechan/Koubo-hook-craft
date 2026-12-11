# Koubo Hook Craft

**English** | [中文](README.zh.md)

**Version: v0.1.74**  
**Skill internal version: v174**  
**Scope: an upstream production system for talking-head videos. It does not render the final cut.**

`koubo-hook-craft` turns an already-written Chinese or English talking-head script into a 1080p video asset pack that can be handed to `video-explainer` for rendering.

It covers the complete upstream chain from script to `READY`:

```text
fact check
→ redline review
→ P segmentation
→ TTS / sentence_timing / SRT
→ entities and search
→ data cards
→ visual_units
→ API image generation
→ asset_registry / footage
→ lip-sync
→ i2v / shot_plan
→ media_manifest / plate_meta
→ step25 / READY
```

Final motion design, layout and frame-by-frame rendering are handled by `video-explainer`.

---

## 1. What problem it solves

What usually derails a talking-head video is not "failing to write a good prompt", but this:

```text
looking for images before facts are verified
replacing key people or works with AI
calling APIs before search is finished
directories drifting into chaos
fields drifting with every edit
choosing lip-sync P's by gut feeling
shot_plan no longer matching the media files
writing READY by hand
```

This skill turns those actions into:

```text
a state machine
contracts
gates
evidence
human approval points
```

It does not guarantee the content will be good, but it guarantees:

```text
stages cannot be skipped
fields cannot drift
paths cannot be misplaced
no gate means no READY
```

---

## 2. Core design: A′

### 2.1 State machine

```text
step0   directory / credentials
step1a  facts / redline / P segmentation
step1b  TTS / sentence_timing / SRT
step2.5 entities / search / data / visual_units / pre_shot
step2.6 API image generation
step2.5b asset_registry / footage
step3   lip-sync
step4   i2v / shot_plan / media / plate / step25
ready
```

State is stored at:

```text
<project>/Agent_Work/state/EPxx_state.json
```

On `gate fail`:

```text
no advance
3 consecutive fails → blocked
```

### 2.2 Single entry point

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py status <project>
python scripts/koubo.py next <project>
python scripts/koubo.py advance <project>
python scripts/koubo.py gate <project> --step step2.5 --dry-run
python scripts/koubo.py approve <project> unblock --unblock
python scripts/koubo.py ready <project>
```

### 2.3 Contracts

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

Fields, primary keys, enums and required entries are defined by contracts, not by memory.

### 2.4 Gates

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

Each gate only decides "pass / fail" and writes its evidence to:

```text
Agent_Work/state/EPxx_gate_*.json
```

### 2.5 step25

`step25_review.py` re-runs:

```text
gate0
gate1a
gate1b
gate2_search
gate2c_api
gate2b_asset
gate3_lipsync
```

gate4 runs it itself; it does not trust a hand-written `step25_review.json` from the agent.

---

## 3. Main features

### 3.1 Writing and facts

```text
fact status: confirmed / corrected / qualified / paraphrase /
secondary / unverified / interpretation / author_argument /
disputed / political_context
```

`unverified` must not enter TTS.

Redline checks:

```text
first_person_experience
fake_deadline
threat
correlation_as_causation (human review)
```

### 3.2 Search

For every entity:

```text
≥3 queries
≥3 source_classes
at least one of bing / google / baidu
```

Source classes:

```text
web_search
open_gallery
museum
archive
official
```

Candidate pool:

```text
EPxx_search_candidate_pool.csv
asset_id / file / decision / match_score / duration / source_url
```

`match_score` ranges 0–4; only `keep + score>=3` counts toward coverage.

### 3.3 Coverage

```text
search coverage: hard floor ≥26%, soft target ≤39%
actual usage:    hard floor ≥13%, soft target ≤26%
pre-scheduled:   hard floor ≥13%, soft target ≤26%
```

P0 is a priority, not a percentage.

### 3.4 Assets

```text
asset_registry is the single source of truth
images 1.5–5s
i2v 3–9s
the same (P, asset_id) is never repeated
sha256 / dhash / source_url / license / author / retrieved_at
```

### 3.5 i2v

```text
unit_count(P) >= 4: i2v required
unit_count(P) < 4:  no i2v

n_i2v = 4..min(8, unit_count, floor(vo_sec/3))

floor(vo_sec/3) < 4
→ no i2v, use still frames instead
```

### 3.6 Lip-sync

Character reference image, fixed path:

```text
<Project>/VO_face render/character_ref.png
```

Selection:

```text
first P
+ last P
+ every P whose vo_sec < 25s
```

`vo_sec` is the actual duration of that P's voice-over audio, not `en_sec`.

### 3.7 Languages

Supported:

```text
zh
en
bilingual
```

Chinese track:

```text
VO_render/EPxx_ZH_Pxx_vo.mp3
VO_render/EPxx_ZH_full.mp3
EPxx_sentence_timing_zh.json
EPxx_ZH.srt
```

English track:

```text
VO_render/EPxx_Pxx_vo.mp3
VO_render/EPxx_EN_full.mp3
EPxx_sentence_timing.json
EPxx_EN_full.srt
```

---

## 4. Why it is built this way

### 4.1 Execution is verifiable

Not "the docs say it should be done this way", but:

```text
gate does not pass → cannot move on
```

### 4.2 Changes are contained

Thresholds live in:

```text
policy/default.json
```

Fields live in:

```text
contracts/
```

Steps live in:

```text
workflow.json
```

They are not scattered across a pile of prompts.

### 4.3 Everything is traceable

Every gate emits:

```text
checks
evidence
artifact hash
```

When something fails, look here first:

```text
Agent_Work/state/EPxx_gate_*.json
```

### 4.4 Suited to unattended runs

```text
state records the current step
gates block bad advances
3 fails → blocked automatically
approve --unblock lifts the block
```

### 4.5 Reusable across projects

```text
policy/default.json        shared by all projects
policy/<prefix>.json       per-project override
```

Single-project rules are never written into the default policy.

---

## 5. Repository layout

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

Per-project working directory:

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

## 6. Quick start

### 6.1 Install

Pick one of the two ways below.

**From a release (no git needed):**

1. Open [Releases](https://github.com/aheechan/Koubo-hook-craft/releases) and download `Koubo-hook-craft_v0.1.74.zip` from `v0.1.74`.
2. Unzip it anywhere — the archive contains one `Koubo-hook-craft_v0.1.74/` folder.
3. Install the dependencies inside that folder:

```bash
python -m pip install -r requirements.txt
```

Verify the download against `SHA256SUMS.txt` in the same release if you want to be sure it arrived intact.

**From source:**

```bash
git clone https://github.com/aheechan/Koubo-hook-craft.git
cd Koubo-hook-craft
python -m pip install -r requirements.txt
```

Requirements:

```text
Python 3.10+
ffmpeg
ComfyUI / API gateway
RunningHub key (optional, for i2i)
```

### 6.2 Credentials

```powershell
$env:API_GATEWAY="http://<gateway>:8000"
$env:COMFY_URL="http://<comfy>:8188"
$env:COMFY_API_TOKEN="<token>"
$env:RUNNINGHUB_API_KEY="<key>"
```

Check them:

```bash
python scripts/check_credentials.py
```

### 6.3 Create a project

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py next <project>
```

### 6.4 Run the gates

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

## 7. Known limitations

```text
1. The visual recognition gate is not wired in yet (D4)
   close_read_assets only produces a worklist; it makes no visual judgement

2. TTS only accepts text
   there is no voice / speed / SSML / pronunciation dictionary interface

3. Proper-noun pronunciation relies on references/pronunciation.md
   respelled through tts_text; subtitles cannot be changed

4. Chinese TTS needs its own Chinese track
   it cannot be mixed into a single track with English

5. variation_axes now uses category:value
   the old format is no longer supported

6. step25 re-runs the same gates
   it is not an independent reviewer or a human review
```

---

## 8. Version

```text
Release: v0.1.74
Skill:   v174
```

Changelog:

[CHANGELOG.md](CHANGELOG.md)

Architecture notes:

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

Entry point for new agents:

[START-HERE.md](START-HERE.md)

---

## 9. License

MIT — see [LICENSE](LICENSE).
