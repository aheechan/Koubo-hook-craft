# CHANGELOG

版本命名：

```text
GitHub release: v0.1.74
Skill metadata: v174
```

本文件记录关键迭代节点。更早的版本没有完整 Git 历史，以下按实际 skill 演进整理。

---

## v0.1.74 / skill v174

### 新增

- `i2v_plan` 合同与 gate4 检查
- `unit_count >= 4` 的 P 必须 i2v
- i2v 条数：`4..min(8, unit_count, floor(vo_sec/3))`
- `unit_count < 4` 或 `floor(vo_sec/3) < 4` 的 P 不做 i2v
- `visual_units.variation_axes` 改为 `category:value`

### 解决

- i2v 数量与 unit 数矛盾
- i2v 内容重复
- i2v 时长不足
- 重复母题轴靠关键词误判

---

## v0.1.73 / skill v173

### 新增

- Lip-sync 选择集：
  ```text
  首 P + 尾 P + 所有 vo_sec < 25s 的 P
  ```
- 角色图固定：
  ```text
  VO_face render/character_ref.png
  ```
- selection / manifest 合同
- gate3 校验文件、路径、sha256、集合

### 解决

- Lip-sync 只做一个 P 也能过 gate
- 角色图来源不明
- `en_sec` 与中文项目不兼容
- manifest 字段缺失

---

## v0.1.72 / skill v172

### 新增

- 状态机拆分：
  ```text
  step1a 事实 / 红线 / P
  step1b TTS / timing / SRT
  ```
- `gate1a_writing.py`
- `gate1b_writing.py`

### 解决

- 未完成事实/红线就做 TTS
- TTS 的 P 编号与 production_plan 不一致

---

## v0.1.71 / skill v171

### 新增

- `step25_review.py` 重跑：
  ```text
  gate0
  gate1a
  gate1b
  gate2_search
  gate2c_api
  gate2b_asset
  gate3_lipsync
  ```

### 解决

- step25 只查 PASS 文件
- agent 手写 `step25_review.json` 可绕过

---

## v0.1.70 / skill v170

### 新增

- 连续 gate fail 3 次 → blocked
- `approve --unblock`
- `max_gate_attempts` 读 policy

### 解决

- 无限重试
- gate 失败后 agent 继续循环
- `approve` 只是写文件，没有安全阀

---

## v0.1.69 / skill v169

### 新增

- P0 / requirement 读取 policy
- redline 机械信号：
  ```text
  first_person_experience
  fake_deadline
  threat
  ```

### 解决

- 红线全靠 agent 自觉
- policy 字段声明但不读取

---

## v0.1.68 / skill v168

### 新增

- fact 标签统一为 10 种
- data_inventory / data_card contract
- asset_registry 补：
  ```text
  sha256 / dhash / source_url / license / author / retrieved_at
  ```
- concept-proxy 四元组进 visual_units

### 解决

- 事实标签两套
- 数据卡无合同
- 去重/权属无字段
- 概念代理字段缺失

---

## v0.1.67 / skill v167

### 新增

- step1a/step1b 之前的 R1–R7 修复
- `require_*` 开关真正被 gate 读取
- 空表提示

---

## v0.1.65 / skill v165

### 新增

- 第三方审查指南
- `references/third-party-review.md`

---

## v0.1.64 / skill v164

### 新增

- gate2c 数量 / 丰富性 / 时间检查
- API 资产绑定 unit
- 首帧唯一
- pre_shot 时长覆盖

### 解决

- i2v 首帧重复
- 同一 unit 多条 i2v
- 画面时长与音频不一致

---

## v0.1.63 / skill v163

### 新增

- `step2.6 API 生图`
- `gate2c_api.py`
- `koubo gate --dry-run`

### 解决

- API 生图没有独立阶段
- 先 API 后搜索
- dry-run 无入口

---

## v0.1.61 / skill v161

### 新增

- A′ 执行层：
  ```text
  workflow.json
  policy/
  contracts/
  gates/
  scripts/koubo.py
  run_state
  ```

### 解决

- 规则只在 prose
- 跳过阶段
- 字段/路径漂移

---

## v0.1.60 / skill v160

### 删除

- 人工搜图机制
- manual_refs / manual_i2i
- manual-image-request-protocol
- v141 人工附录

### 解决

- 人工路径与自动搜索并存
- 目录和文档混乱

---

## v0.1.59 / skill v159

### 新增

- 写作阶段细化
- `references/writing-stage.md`
- plate_meta 对接键
- 人物第一次出现 → plate_person

### 解决

- 写作规则太粗
- plate 与 entity_occurrence 脱节

---

## v0.1.58 / skill v158

### 新增

- `references/directory-contract.md`
- `scripts/check_structure.py`
- `state/` 目录

### 解决

- Agent_Work 根目录乱放
- 多套路径并存
- 旧目录当作有效输入

---

## v0.1.57 / skill v157

### 新增

- 搜索优先级：
  ```text
  人物 > 作品 > 产品 > 公司/机构 > 地址/地标
  ```
- 搜索覆盖不足时禁止 API / READY

### 解决

- 覆盖率低时先补氛围图
- P0 被概念图挤掉

---

## v0.1.56 / skill v156

### 新增

- 实际使用 / 预排使用改为：
  ```text
  硬门槛 ≥13%
  上限 26% 是软目标
  ```
- 搜索覆盖上限 39% 为软目标

### 解决

- P0 用得多反而被判失败
- 画面丰富被误判为超限

---

## v0.1.55 / skill v155

### 新增

- `references/attention-budget.md`
- `references/execution-runbook.md`

### 解决

- 执行时没有阶段注意力
- 细节和全局混在一起

---

## v0.1.54 / skill v154

### 变更

- 搜索覆盖从 26–35 改为 26–39

### 解决

- 搜索上限过窄
- 候选足够却无法通过

---

## v0.1.53 / skill v153

### 变更

- shot_plan 校验：
  ```text
  图片 1.5–5s
  i2v 3–9s
  长句允许拆分
  ```
- `time_coverage.py` 重写
- `build_media_manifest.py`
- P0 禁止 `_AI`

### 解决

- 脚本阈值与 skill 文档不一致
- 覆盖率口径错误
- 媒体清单双端缺失
- P0 可用 AI 替代

---

## v0.1.52 / skill v152

### 新增

- `references/confirmed-decisions.md`
- v141 历史片段附录

### 解决

- CONFIRMED / REJECTED / PENDING 混在一起
- 旧规则被当成当前规则

---

## v0.1.51 / skill v151

### 重建

- v150 因编码损坏不可用
- 基于 references 重建干净 `SKILL.md`
- 10,601 bytes，无 mojibake

### 解决

- 旧文件 GBK/UTF-8 混排
- 大量章节不可读

---

## v0.1.50 / 内部 v150

### 状态

- 损坏版本，不发布

### 问题

- 文件编码混乱
- 3000+ 行不可读
- 不能作为当前规则

---

## v0.1.41 / 内部 v141

### 状态

- 早期人工搜图与 i2i 固化
- 仅保留 `7.9.13` 片段
- 无完整备份

### 问题

- 人工搜图
- i2i 与 i2v 混淆
- 角色图与 visual_bible 混淆

---

## 总结

这套 skill 的演进主线：

```text
v141 人工流程
→ v151 编码重建
→ v152 规则确认
→ v153 脚本正确性
→ v155 执行手册
→ v158 目录合同
→ v161 状态机
→ v164 API 门闸
→ v167 内容合同
→ v171 独立 step25
→ v172 step1a/1b
→ v173 Lip-sync
→ v174 i2v / axes
```
