# 步骤2.5 退出门 G2.5

位置：`sentence_timing` 冻结后、`shot_plan` 之前。

## 先修正循环依赖

```text
entity_register 不填 first_shot_id
只填 first_sentence_id / first_P
```

`first_shot_id` 改为 `planned_shot_id`，在 `pre_shot_plan` 之后填写。

13%–26% 不能等最终 shot_plan：

```text
步骤2.5 先生成 EPxx_pre_shot_plan.csv
用预排镜头算 planned_usage
planned_usage ≥13% 才允许进步骤3
步骤3 最终 shot_plan 完成后复算
```

## 审查包

```text
EPxx_entity_register.csv
EPxx_asset_pool.csv
EPxx_image_script_match.csv
EPxx_data_inventory.csv
data_cards/
EPxx_visual_units.csv
EPxx_pre_shot_plan.csv
EPxx_asset_manifest.csv
EPxx_step25_review.json
```

## 七组检查

```text
A entity         所有实体有行；无可疑 pending；≥3 查询；first_sentence_id 存在；P0 全部 verified；核心人物/作品/产品/地标不可缺
B search        全片 T_search ≥26%；逐章 ≥26% 或 no_result/concept_exempt；39% 为软目标；无重复/水印/低清
C close_read    3/4 才 keep；keep 必有 matched_sentence_id；人物身份核对
D data          全量数据事实；一事实一卡；无重复
E visual_units  visual_key 无重复；placement 全覆盖
F pre_shot      图片≤5s；i2v≤9s；单人肖像不做 shot_plan i2v；
                Lip-sync 不在此限制内；planned_usage ≥13%
G material      asset_manifest 存在；sha256；无 2/1 分；无跨项目污染
```

## 返回码

```text
E_ENTITY_MISSING    → 7.4.9.1
E_QUERY_MISSING     → 7.4.9.1
E_SEARCH_SHORT      → 搜索
E_BAD_IMAGE         → 细读
E_IDENTITY_WRONG    → 细读
E_PERSON_AI         → 实体清单/搜索
E_MATCH_MISSING     → 细读
E_DATA_MISSING      → data_inventory
E_DATA_DUPLICATE    → data_cards
E_VISUALKEY_DUP     → visual_units
E_UNIT_MISSING      → visual_units
E_USAGE_SHORT       → pre_shot_plan/搜索
E_DURATION_BAD      → pre_shot_plan
E_PERSON_ORDER      → pre_shot_plan
E_ASSET_MISSING     → materialization
E_CONTAMINATION     → materialization
E_BAD_SCORE         → 细读
```

## 循环

```text
attempt = 1
while review != PASS:
  写 EPxx_step25_review.json
  failures / return_to / evidence
  按 return_to 修改
  重新从落盘文件审查
  attempt += 1
  同一 failure 连续 3 次 → BLOCKED_REBRIEF
```

失败不得进入步骤3。  
不允许先做 shot_plan 再补检查。  
不允许关键词预匹配当细读。  
不允许 AI 图替代具名人物第一次出现。  
不允许 READY 代替媒体同步检查。

## 审查记录

```json
{
  "episode": "EP21",
  "attempt": 1,
  "status": "REVISE_SEARCH",
  "checks": {
    "entity": "pass",
    "search": "fail",
    "close_read": "pending",
    "data": "pass",
    "visual_units": "pending",
    "pre_shot": "pending",
    "materialization": "pending"
  },
  "failures": [
    {"code": "E_SEARCH_SHORT", "detail": "chapter 07: 8.1% < 26%", "return_to": "search"}
  ],
  "reviewer_mode": "independent_gate",
  "evidence": ["gate0_structure", "gate1a_writing", "gate1b_writing", "gate2_search", "gate2c_api", "gate2b_asset", "gate3_lipsync"],
  "reviewed_at": "UTC"
}
```
