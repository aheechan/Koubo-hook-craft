# 实体清单模板（搜索前置）

文件：`EPxx_entity_register.csv`

## 字段

```text
entity_id
entity_type
canonical_name
aliases_zh
aliases_en
first_sentence_id
first_P
role_in_story
required_asset
search_queries
source_classes
search_priority
attempted_sources
candidate_count
verified_asset_ids
status
notes
```

## 示例

```csv
entity_id,entity_type,canonical_name,aliases_zh,aliases_en,first_sentence_id,first_P,role_in_story,required_asset,search_queries,source_classes,search_priority,attempted_sources,candidate_count,verified_asset_ids,status,notes
E001,PERSON,Elon Musk,埃隆·马斯克,Elon Musk / Musk,P05-S02,P05,DeepMind 早期投资人,portrait,"Elon Musk portrait|Elon Musk 2015|Elon Musk DeepMind","wikimedia|openverse|bing",P0,"wikimedia|openverse|bing",3,ep21_musk_001|ep21_musk_002|ep21_musk_003,verified_identity,第一次出现用肖像
E002,PRODUCT,Gemini,双子座,Gemini / Google Gemini,P15-S01,P15,Google 模型产品,product,"Gemini official|Google Gemini launch|Gemini UI","official|wikimedia|google",P0,"official|wikimedia",0,,query_ready,
```

## 禁止

```text
先搜再想文章里有什么
只列章节主角
同一句多人只给一个人找图
具名人物用 AI 图替代
搜索无结果不记录尝试来源
```

## 门闸

```text
实体清单 100% 覆盖
每个实体 ≥3 条 search_queries
每个实体 ≥3 类 source_classes
source_classes 必须包含至少一个网页图搜：
  bing / google / baidu
每个实体有 first_sentence_id / required_asset
每个实体有 search_priority
未到 query_ready 不搜索
```

`search_priority`：

```text
P0  文章明确提及的人物、作品、产品、地标
P1  直接关联物（书封、海报、建筑、档案）
P2  概念、氛围、通用场景
```

搜索顺序：

```text
P0 全部完成
→ P1
→ P2
```

## 搜索完成门闸

一个实体只有满足以下条件，才能从 `query_ready` 进入 `no_result`：

```text
≥3 条 query 实际执行
≥3 类来源实际尝试
其中至少 1 类为 bing / google / baidu
每次失败都有 error / retry 记录
```

否则状态只能是：

```text
search_pending
```

不允许：

```text
只跑 openverse + wikimedia 就写 no_result
只跑一个 API 就写 no_result
搜索失败不记录重试
```

`no_result` 是证据，不是偷懒状态。

## 核心使用（P0）

以下为“核心可认证资产”：

```text
文章明确提及的人物
文章明确提及的作品
文章明确提及的产品
文章明确提及的地标
```

规则：

```text
P0 必须 verified_identity / verified_edition / verified_logo / verified_building / verified_archive
P0 不得用 AI 替代
P0 不得用氛围图替代
P0 未完成 → 不进入 pre_shot_plan
P0 未完成 → 不写 READY
```

P0 的搜索优先于一切概念图、氛围图、通用场景。

