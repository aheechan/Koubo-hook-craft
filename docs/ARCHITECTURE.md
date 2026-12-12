# 架构说明

## 1. 定位

```text
koubo-hook-craft
  上游：脚本 → 事实 → 搜索 → 资产 → Lip-sync → shot_plan → READY

video-explainer
  下游：READY → 动效 → 渲染 → 成片
```

## 2. 执行层 A′

```text
workflow.json          步骤 / 依赖 / 门闸
policy/default.json    阈值 / 开关
contracts/             字段 / 主键 / 枚举
gates/                 只读检查器
scripts/koubo.py       唯一入口
scripts/assign_assets.py 唯一素材分配器
templates/             新项目空表头
<project>/Agent_Work/state/  状态 / 证据
```

## 3. 新项目

```text
koubo init
→ scaffold
→ templates 表头
→ step0
```

`assign_assets --phase plan` 前自动运行：

```text
check_new_project.py
```

## 4. lifecycle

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

## 5. 交付层

```text
R1 asset_type ↔ media_type
R2 i2v 集合
R3 孤儿
R5 manifest 覆盖
R6 READY counts
R7 pre_shot ↔ shot_plan
```

## 6. 上下游边界

```text
Agent_Work/Manual_Tipz
  下游产物
  不触发 gate

<Project>/delivery
  镜像根
  不在 Agent_Work
```

## 7. 旧项目

```text
references/legacy-migration.md
```

仅旧项目使用。

## 8. 已知限制

```text
视觉识别 gate：未接入
TTS 只传 text
中文 TTS 需要独立轨
R4 为 visual_id 精确唯一
```
