# 架构说明

## 1. 定位

```text
koubo-hook-craft
  上游：脚本 → 事实 → 搜索 → 资产 → Lip-sync → shot_plan → READY

video-explainer
  下游：READY → 动效 → 渲染 → 成片
```

本 skill 不负责最终渲染。

---

## 2. 执行层 A′

```text
workflow.json          步骤 / 依赖 / 门闸
policy/default.json    阈值 / 开关
contracts/             字段 / 主键 / 枚举
gates/                 只读检查器
scripts/koubo.py       唯一入口
<project>/Agent_Work/state/  状态 / 证据
```

### 2.1 状态流转

```text
step0
→ step1a
→ step1b
→ step2.5
→ step2.6
→ step2.5b
→ step3
→ step4
→ ready
```

### 2.2 gate 原则

```text
gate 只读项目
gate 输出 pass / fail + evidence
gate 不推进 state
只有 koubo.py 能写 state
```

### 2.3 失败处理

```text
gate fail
→ attempt + 1
→ 3 次后 blocked
→ approve --unblock 解锁
```

---

## 3. 单一事实源

```text
EPxx_asset_registry.csv
```

核心实体、数据卡、face 资产、visual selection 都必须进入 registry。

---

## 4. 内容层

```text
fact_check
redline_review
data_inventory
data_card_inventory
visual_units
```

这些不是“氛围参考”，是内容严谨性的结构化证据。

---

## 5. Lip-sync

```text
角色图：
  VO_face render/character_ref.png

选择：
  首 P + 尾 P + 所有 vo_sec < 25s 的 P

输出：
  VO_face render/EPxx_Pxx_lipsync.mp4
  VO_face render/EPxx_lipsync_manifest.csv
```

`vo_sec` 是实际口播音频时长，不是 `en_sec`。

---

## 6. i2v

```text
unit_count >= 4 且 floor(vo_sec/3) >= 4
→ n_i2v = 4..min(8, unit_count, floor(vo_sec/3))

否则
→ 不做 i2v，用静帧
```

约束：

```text
不同 unit
不同 first_frame
同一 (P, unit_id) 不重复
每条 3–9s
```

---

## 7. 已知边界

```text
视觉识图 gate：未接入
TTS 只传 text：无 voice / speed / SSML
中文 TTS：需要独立中文轨
step25：同一套 gate 重跑，不是独立 reviewer
```

---

## 8. 为什么不把所有规则写进 prose

```text
prose 可以解释
gate 才能阻断
```

所以：

```text
硬规则 → contract / gate
策略 → policy
创作判断 → reference + 人审
```
