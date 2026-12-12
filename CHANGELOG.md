# CHANGELOG

版本命名：

```text
GitHub release: v0.1.83
Skill metadata: v183
```

---

## v0.1.83 / skill v183

### 新项目启动优化

- `START-HERE.md` 改为新项目专用入口
- 新增 `templates/` 空表头
- `koubo init` 自动复制模板
- 新增 `scripts/check_new_project.py`
- `assign_assets --phase plan` 自动预检

### 解决

- 新 agent 不知道先建哪些文件
- 漏 `entity_id` / `lifecycle`
- 漏 `data_card.unit_id`
- 未建 visual_units 就调用分配器

---

## v0.1.82 / skill v182

### 旧项目迁移移出默认入口

- `migrate_roles.py` 说明移到：
  ```text
  references/legacy-migration.md
  ```
- `START-HERE.md` 不再出现迁移
- 新项目路径不再被旧 role 干扰

---

## v0.1.81 / skill v181

### D3 修复

- 数据卡登记要求 `unit_id`
- 同一人物句子的多 unit：
  ```text
  portrait / plate unit 绑定人物
  其他 unit 回通用素材池
  ```
- 人物资产缺失时给出明确错误

---

## v0.1.80 / skill v180

### v178 缺陷修复方案 v2

- `asset_registry` v5 新增 `entity_id`
- `media_mirror_root` 改为项目根 `delivery`
- `trim_out` 按成片时长 clamp
- `gate2b` 检查 data_card unit_id
- `gate4` 补 I3 `i2v_source_reuse`

---

## v0.1.79 / skill v179

### D1–D9

- D1 finalize 回填 plate / motion
- D2 finalize 自动建 mirror
- D3 数据卡 / 人物 / 人物 i2v
- D5 R3 按 shot 引用判孤儿
- D6 trim 相对偏移
- D7 Manual_Tipz 不进入 gate
- D8 i2v 文件名零填充
- D9 migrate_roles.py

---

## v0.1.78 / skill v178

### 全链路交付完整性

- 新增 `assign_assets.py`
- `pre_shot_plan` v2 增加 `first_frame_asset`
- `asset_registry` v4 增加 `lifecycle`
- `spare_i2v.csv`
- gate4 R3 / R5 / R7
- READY counts

---

## v0.1.77 / skill v177

### i2v 首帧

- 首帧必须先过 `prepare_i2v_frame.py`
- 16:9 cover-crop
- 图片 + `.json`
- 网络搜索人物不得裁切、不得进入 i2v

---

## v0.1.76 / skill v176

### 写作与来源

- `orig` 末尾必须有 Outro / 来源 / Sources
- 来源可被下游引用
- 来源分级不再进入 gate

---

## v0.1.75 / skill v175

### 交付文件

- 生产P只给后期看
- Lip-sync 仅后期素材
- footage 白名单
- 删除 image/video 中间层
- 搜索来源按 web_search 判定

---

## v0.1.74 / skill v174

### 交付完整性

- i2v 数量与 unit 数规则
- variation_axes 改为 `category:value`

---

## v0.1.73 / skill v173

### Lip-sync

- 首 P + 尾 P + `vo_sec < 25s` 的 P
- 角色图固定 `VO_face render/character_ref.png`
- selection / manifest / gate3

---

## v0.1.72 / skill v172

- step1a / step1b 拆分
- `gate1a_writing` / `gate1b_writing`

---

## v0.1.71 / skill v171

- `step25_review.py` 重跑 gate0/1a/1b/2/2c/2b/3

---

## v0.1.70 / skill v170

- 3 次 gate fail → blocked
- `approve --unblock`

---

## v0.1.69 / skill v169

- 红线机械信号
- P0 / requirement policy

---

## v0.1.68 / skill v168

- fact 10 status
- data_inventory / data_card contract
- asset_registry 补 sha / dhash / 权属

---

## v0.1.65 / skill v165

- 第三方审查指南

---

## v0.1.64 / skill v164

- gate2c 数量 / 丰富性 / 时间

---

## v0.1.63 / skill v163

- step2.6 API 生图
- gate2c_api
- `--dry-run`

---

## v0.1.61 / skill v161

- A′ 执行层：
  ```text
  workflow.json / policy / contracts / gates / koubo.py
  ```

---

## v0.1.60 / skill v160

- 删除人工搜图机制

---

## v0.1.59 / skill v159

- 写作阶段细化
- plate_meta 对接

---

## v0.1.58 / skill v158

- 目录合同
- check_structure

---

## v0.1.57 / skill v157

- 搜索优先级

---

## v0.1.56 / skill v156

- 软上限

---

## v0.1.55 / skill v155

- attention budget / execution runbook

---

## v0.1.54 / skill v154

- 搜索覆盖 26–39%

---

## v0.1.53 / skill v153

- shot_plan 校验
- time_coverage
- media_manifest
- P0 禁止 AI

---

## v0.1.52 / skill v152

- confirmed decisions
- v141 附录

---

## v0.1.51 / skill v151

- 编码重建
- 10.6k 行干净 SKILL

---

## v0.1.50 / 内部 v150

- 编码损坏，不发布

---

## v0.1.41 / 内部 v141

- 人工搜图与 i2i 早期固化
- 仅保留 7.9.13 片段

---

## 主线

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
→ v174 i2v/axes
→ v178 分配器
→ v180 close-loop
→ v183 新项目入口
```
