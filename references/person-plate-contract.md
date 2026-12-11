# 人物 plateMeta 交付合同

适用：`koubo-hook-craft` → `video-explainer`

## 1. 定义

人物 plateMeta 不是“句子里提到谁就标谁”。

规则：

```text
具体人名第一次出现
→ 必须有可见人物画面
→ 必须有 plate_person
→ 必须有 source
→ 必须 verified=true

第二次及以后
→ 不强制再次出现人物
→ 但画面有人物时必须正确标
```

剪影、背影、泛化人物：

```text
不能替代特定人物
```

没有人物素材：

```text
不是允许空
是素材缺口
阻断 READY
```

## 2. 三层数据

### 句子层

```text
EPxx_entity_occurrence.csv
```

字段：

```text
sentence_id
P
entity
entity_type
mention_type
matched_alias
required
first_appearance
visual_required
person_plate_status
```

规则：

```text
entity_type=person
first_appearance=true
→ visual_required=true
```

### 资产层

```text
EPxx_asset_registry.csv
```

新增字段：

```text
visible_person
person_verified
person_source
```

规则：

```text
visible_person 只写可识别的人
剪影 / 背影 / 泛化人物 → 空
```

### 镜头层

```text
EPxx_shot_plan.csv
```

字段：

```text
placement_id
P
sentence_id
t_in
plate_time
plate_place
plate_event
plate_person
plate_person_source
plate_person_verified
```

规则：

```text
t_in 是显示起点
不使用 plate_out
空值 = 该 placement 不显示 plateMeta
```

## 3. 下游消费文件

由 shot_plan 派生：

```text
EPxx_plate_meta.csv
```

只保留有 plateMeta 的行：

```csv
placement_id,P,sentence_id,t_in,plate_time,plate_place,plate_event,plate_person,plate_person_source,plate_person_verified
```

规则：

```text
plate_meta 是派生文件
不是人工维护的第二份数据
冲突时以 shot_plan 为准
```

## 4. 门闸

### 写作

```text
first_appearance 人物清单完整
visual_required 完整
```

### 素材

```text
每个 visual_required 人物有可见素材
person_source 非空
person_verified=true
```

### 时间线

```text
每个 first_appearance 人物有 placement
plate_person 匹配
source / verified 完整
```

### READY

```text
validate-entity PASS
plate_meta sha256 写入 READY
```

## 5. 反向检查

```text
plate_person 非空
→ 必须出现在 entity_occurrence

asset.visible_person 非空
→ 必须有对应 plate_person

有明确可见人物
但 plate_person 为空
→ FAIL
```

## 6. 多人同句

```text
同一句多个 first_appearance
→ 每个人有可见 placement
或
→ 使用多人合影，但 plate_person 只标主线人物
```

不能：

```text
写一串人名
让一个 plate_person 承担整组
```

## 7. 下游禁止

```text
从正文推断人物
自己补 plate_person
把空值当合规
把剪影当本人
```

下游只读：

```text
plate_person
plate_person_source
plate_person_verified
t_in
```
