# Koubo Hook Craft

**English** | [中文](README.zh.md)

**Version: v0.1.83**  
**Skill internal version: v183**  
**Scope: an upstream production system for talking-head videos. It does not render the final cut.**

`koubo-hook-craft` turns an already-written Chinese or English talking-head script into a 1080p video asset pack that can be handed to `video-explainer` for rendering.

It covers:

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

---

## 1. Where a new project starts

A new agent reads this first:

[START-HERE.md](START-HERE.md)

```bash
python scripts/koubo.py init <project>
```

`init` does:

```text
creates Agent_Work / VO_render / VO_face render
copies the empty CSV headers from templates/*.csv
```

New projects use v5 directly:

```text
asset_registry.lifecycle
asset_registry.entity_id
```

New projects never need `migrate_roles.py`.

---

## 2. Main pipeline for new projects

```text
step0   directory / credentials
step1a  facts / redline / P segmentation
step1b  TTS / sentence_timing / SRT
step2.5 entities / search / data / visual_units
step2.6 API image generation
step2.5b asset_registry / footage
step3   lip-sync
step4   i2v / shot_plan / media / plate / step25
ready
```

Core commands:

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py next <project>
python scripts/koubo.py gate <project> --step stepX --dry-run
python scripts/koubo.py advance <project>
python scripts/koubo.py ready <project>
```

---

## 3. Allocator

Asset bindings are not written by hand; the allocator produces them:

```bash
python scripts/assign_assets.py <project> <prefix> --phase plan
python scripts/assign_assets.py <project> <prefix> --phase finalize
```

Before `plan`, it runs this automatically:

```text
scripts/check_new_project.py
```

which checks:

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

`plan` produces:

```text
pre_shot_plan.csv
i2v_plan.csv
asset_registry.lifecycle
```

`finalize` produces:

```text
shot_plan.csv
media_manifest.csv
spare_i2v.csv
asset_registry final state
```

`finalize` copies the shot assets to:

```text
<Project>/delivery/
```

Only then can `media_manifest`'s `match` be true.

---

## 4. Main features

### 4.1 Writing and facts

```text
confirmed / corrected / qualified / paraphrase /
secondary / unverified / interpretation /
author_argument / disputed / political_context
```

`unverified` does not enter TTS.

### 4.2 Search

```text
≥3 queries
≥3 source classes
at least 1 web_search class
```

Candidate pool:

```text
EPxx_search_candidate_pool.csv
asset_id / file / decision / match_score / duration / source_url
```

Scores run 1–5; only `keep + score>=3` counts toward coverage.

### 4.3 Coverage

```text
search coverage: hard floor ≥26%, soft target ≤39%
actual usage:    hard floor ≥13%, soft target ≤26%
pre-scheduled:   hard floor ≥13%, soft target ≤26%
```

### 4.4 Assets

```text
asset_registry is the single source of truth
images 1.5–5s
i2v 3–9s
the same (P, asset_id) is never repeated
sha256 / dhash / source_url / license / author / retrieved_at
```

Lifecycle:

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
unit_count >= 4: i2v required
unit_count < 4:  no i2v
```

Shot count:

```text
unit>=6 and floor(vo_sec/3)>=4:
n = 4..min(8, unit_count, floor(vo_sec/3))

4<=unit<6:
n = 1..min(8, unit_count, floor(vo_sec/3))
```

First frame:

```text
must go through scripts/prepare_i2v_frame.py first
16:9 cover-crop
outputs an image + .json
asset_registry role=i2v_frame
```

People found through web search:

```text
must not be cropped
must not enter i2v
```

### 4.6 Lip-sync

Character reference image, fixed path:

```text
<Project>/VO_face render/character_ref.png
```

Selection:

```text
first P + last P + every P whose vo_sec < 25s
```

`vo_sec` is the actual voice-over duration of that P.

Outputs:

```text
VO_face render/EPxx_Pxx_lipsync.mp4
VO_face render/EPxx_lipsync_manifest.csv
```

Lip-sync is only secondary material for post-production:

```text
enters lipsync_manifest
enters READY
does not enter shot_plan
does not enter media_manifest
does not enter footage
```

---

## 5. Why it is built this way

### 5.1 New projects work out of the box

`init` lays down the headers, `check_new_project` pre-checks, `assign_assets` allocates.

### 5.2 Execution is verifiable

```text
gate does not pass → cannot move on
```

### 5.3 The allocator is the only writer

```text
agents do not hand-write pre_shot bindings
nobody edits lifecycle by hand
```

### 5.4 Delivery can be reconciled

```text
R1 asset_type ↔ media_type
R2 i2v set
R3 orphans
R5 manifest coverage
R6 READY counts
R7 pre_shot ↔ shot_plan
```

### 5.5 Downstream boundaries are explicit

```text
Agent_Work/Manual_Tipz
  downstream output directory
  triggers no gate
  is not checked

<Project>/delivery
  mirror root
  not under Agent_Work
```

---

## 6. Repository layout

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
  VO_render/
  VO_face render/
  delivery/
```

---

## 7. Quick start

### 7.1 Install

Pick one of the two ways below.

**From a release (no git needed):**

1. Open [Releases](https://github.com/aheechan/Koubo-hook-craft/releases) and download `Koubo-hook-craft_v0.1.83.zip` from `v0.1.83`.
2. Unzip it anywhere — the archive contains one `Koubo-hook-craft_v0.1.83/` folder.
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

### 7.2 Credentials

```powershell
$env:API_GATEWAY="http://<gateway>:8000"
$env:COMFY_URL="http://<comfy>:8188"
$env:COMFY_API_TOKEN="<token>"
$env:RUNNINGHUB_API_KEY="<key>"
```

### 7.3 Create a project

```bash
python scripts/koubo.py init <project>
python scripts/koubo.py next <project>
```

### 7.4 Allocate

```bash
python scripts/assign_assets.py <project> <prefix> --phase plan
python scripts/assign_assets.py <project> <prefix> --phase finalize
```

### 7.5 Accept

```bash
python scripts/koubo.py gate <project> --step step4
python scripts/koubo.py ready <project>
```

---

## 8. Older projects

Only projects that already have an old `asset_registry.csv` need this:

[references/legacy-migration.md](references/legacy-migration.md)

New projects do not.

---

## 9. Known limitations

```text
the visual recognition gate is not wired in yet
TTS only accepts text — no voice / speed / SSML
proper-noun pronunciation relies on tts_text / pronunciation.md
Chinese TTS needs its own Chinese track
R4 visual de-duplication is an exact visual_id match
```

---

## 10. Version

```text
Release: v0.1.83
Skill:   v183
```

Changelog:

[CHANGELOG.md](CHANGELOG.md)

Architecture notes:

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

Publishing notes:

[docs/PUBLISHING.md](docs/PUBLISHING.md)

---

## 11. License

MIT — see [LICENSE](LICENSE).
