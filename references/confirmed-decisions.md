# 已确认决策与通行标准

本文件只记录用户明确确认过的规则。  
未确认内容不得当作 skill 强制规则。

## 通行标准

```text
CONFIRMED  用户明确同意，可强制执行
REJECTED   用户明确否定，不得再使用
PENDING    尚未确认，只能作为候选
```

## CONFIRMED

### 3. 角色头像

```text
上传角色头像只与 Lip-sync 有关
固定来源：VO_face render/character_ref.png
不是 visual_bible
不是 P0
不是真实人物 plate
不是书封/海报
```

### 3b. Lip-sync P 选择

```text
首 P
+ 尾 P
+ 所有 vo_sec < 25s 的 P
vo_sec 是该 P 实际口播音频时长
不是 en_sec，不是 plan 估算值
```

### 4. 核心可认证资产

```text
P0 = 文章中明确提及的人物、作品、产品、地标
P0 必须 verified_identity / verified_edition / verified_logo /
verified_building / verified_archive / verified_reference
P0 不得用 AI、氛围图、概念图、相似图、卡通角色替代
P0 未完成不得进入 pre_shot_plan / READY
```

### 5. 搜索来源

```text
每个实体 ≥3 query
每个实体 ≥3 类来源
至少 1 类为 bing / google / baidu
只有 3 类都实际尝试并记录 retry/error，才能写 no_result
否则 search_pending
```

### 6. 覆盖率

```text
搜索覆盖：硬门槛 ≥26%，目标上限 39%
实际使用：硬门槛 ≥13%，目标上限 26%
预排使用：硬门槛 ≥13%，目标上限 26%
上限是软目标：符合脚本语义时可以超过
P0 优先占用覆盖率与素材预算

搜索优先级：
人物 > 作品 > 产品 > 公司/机构 > 地址/地标
> 直接关联物 > 概念/氛围

搜索覆盖不足时按上述顺序补候选。
搜索覆盖 <26%：禁止 API / READY。
搜索覆盖 >39%：软提示，不拒绝。
```

### 7. Casting

```text
不设全局固定 70/30
由时代、地点、叙事决定
历史场景以该时代该地主要人群为主
mixed 必须有叙事理由
```

### 8. 重复母题

```text
第 2 次：至少换 2 个轴
第 3 次：必须换空间关系或叙事功能
轴：机位 / 景别 / 人数 / 前景 / 屏幕内容 / 时间
```

## REJECTED

```text
固定 Western 70% / mixed 30%
把 3D 卡通角色当 P0、真实人物或视觉风格
把 VO_face render 当成 TTS
把 i2i 写成 i2v
用 AI 替代 P0
只跑 Openverse + Wikimedia 就写 no_result
先 API 后补搜索
```

## PENDING

```text
3D 卡通角色是否作为固定主持人
```

PENDING 内容不得自行升级为 skill 强制规则。
