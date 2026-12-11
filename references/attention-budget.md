# 注意力预算与阶段切换

本文件定义执行时的操作层注意力，不是模型内部 attention 权重。

## 总预算

```text
20%  全局总线
60%  当前阶段门闸
20%  下一阶段依赖与回归风险
```

## 全局总线（始终 20%）

每进入一个阶段，先检查：

```text
1. 当前是不是正确项目
2. P0 是否可认证
3. 是否先搜索后 API
4. asset_registry 是否仍是单一事实源
5. 当前文件是不是当前有效版本
```

## 阶段分配

### 阶段 0：项目建立

```text
主：项目边界、源文件、orig、visual_bible
次：目录、版本、禁止项
禁：素材生成、TTS、API
```

### 阶段 1：写作与时间轴

```text
主：事实、论证、口播化、P 语义完整
次：双语一致、TTS 可读性
禁：视觉风格、海报、人物素材
```

门闸：

```text
无 unverified
P 20–35s
sentence 1.5–9s
TTS / SRT / timing 完整
```

### 阶段 2.5：实体与搜索

```text
主：P0 覆盖、first_sentence_id、required_asset
次：别名、实体类型、优先级
禁：先找图、先写 prompt
```

搜索：

```text
主：3 类来源、Bing/Google/Baidu 是否真的跑过
次：query 质量、retry、候选相关性
禁：has_result 当 usable
```

细读：

```text
主：身份、版本、水印、match_score
次：许可、来源、尺寸
禁：关键词预匹配当细读
```

### 阶段 2.5B：素材落位

```text
主：approved、visual_id 去重、单一 registry
次：footage / image 路径
禁：数据卡、logo、refs 直接进 footage
```

### 阶段 3：Lip-sync

```text
主：TTS 音频 + 已批准 face 资产
次：口型、脸漂移、输出 manifest
禁：visual_bible、P0、书封、海报
```

### 阶段 4：i2v / shot_plan / READY

```text
主：时长、每句覆盖、asset 存在、media_manifest
次：唯一性、无重叠、plate_person
禁：先写 READY、先补总数
```

## 阶段切换五问

```text
1. 当前 P0 是否完整？
2. 当前搜索是否有 3 类来源记录？
3. 当前资产是否在 registry？
4. 当前 shot_plan 是否有时长/资产/覆盖？
5. 当前是否真的可以 READY？
```

任何一项不成立，回到对应阶段，不进入下一步。
