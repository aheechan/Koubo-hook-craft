# 意象化概念与提示词规则

适用于：失败、傲慢、欲望、情感、权力、命运、时代转向等不可直接拍摄的抽象概念。

## 1. 先选“可见代理”

```text
概念 → 真实物/场景/身体姿态 → 一个视觉动作 → 一个镜头
```

示例：

| 概念 | 可见代理 | 载体 |
|---|---|---|
| Quibi 失败 | Quibi 舞台/logo/空会场/关停的 UI | real_asset / img2img |
| 好莱坞傲慢 | Hollywood Sign、片场大门、低机位巨大招牌 | real_asset / img2img |
| 欲望 | 成年女性腿部剪影、红裙、车门、低机位、暗部 | ai_scene / img2img |
| 男女情感 | 两个成年剪影的距离、手势、冷暖光 | ai_scene |
| 时代转向 | 旧机器与新屏幕并置、门/轨道/分界线 | diagram / compare |

## 2. 意象镜头可以放宽

允许：

```text
anchor 是概念词
evidence 是可见代理
不要求数字/事实卡
```

但必须保留：

```text
一个概念
一个代理
一个视觉动词
一个镜头
```

不能变成：

```text
概念 + 概念 + 隐喻 + 第二个故事
```

## 3. 欲望/情感类：边界

允许：

```text
成年女性/男性
腿部、肩线、手、背影、剪影
红裙、车门、丝袜、高跟、暗部
低机位、前景遮挡、景深
非裸露、非性行为、非窥视
```

禁止：

```text
未成年人
裸露
明确性行为
可识别的真实人物未经授权
偷拍/窥视视角
把人物降格为纯性对象
```

提示词必须写：

```text
adult, non-explicit, no nudity, no sexual content,
no identifiable face, no voyeuristic framing
```

## 4. 提示词模板

### Quibi 失败

```text
Cinematic documentary still, empty Quibi launch stage,
large Quibi logo glowing on the back wall,
rows of empty white chairs, cold blue practical light,
wide shot from the back of the room, dust in the air,
restrained business-documentary style, 16:9,
exact logo reference, no extra text, no watermark
```

### 好莱坞傲慢

```text
Cinematic documentary still, low-angle view of the Hollywood Sign at dusk,
dry hills, deep shadow, a tiny human silhouette at the base,
the sign dominating the frame, cold blue sky with warm edge light,
restrained cinematic realism, 16:9,
no text, no logo other than the sign, no watermark
```

### 欲望（非裸露）

```text
Cinematic film-noir still, foreground silhouette of an adult woman's legs
in an elegant red evening dress stepping out of a classic car,
low-angle, deep shadow, no face, no nudity, no explicit content,
background Hollywood studio gate at night, warm amber rim light,
shallow depth of field, restrained cinematic style, 16:9,
adult, non-explicit, no voyeuristic framing, no watermark
```

### 男女情感

```text
Cinematic still, two adult silhouettes standing apart in a dark room,
a narrow beam of warm light between them, one hand almost touching,
no faces, no explicit content, cold blue background, amber edge light,
restrained romantic tension, 16:9, no text, no logo, no watermark
```

## 5. 与 attention_plan 的关系

意象镜头允许：

```text
anchor_type = concept
anchor_span = 概念短语
evidence_object = 可见代理
carrier = ai_scene / img2img / real_asset
```

但必须新增：

```text
proxy_basis       为什么这个代理能代表这个概念
symbolic_level    low / medium / high
adult_non_explicit  true/false
```

`symbolic_level=high` 时，允许放宽 evidence 的具体性，但必须通过盲测：

```text
只看图，问：这张图表达什么情绪/概念？
答案与 anchor 同向 → 通过
答案跑偏 → 退回
```

## 6. 真实素材优先

```text
Quibi 失败 → 先用 ep22_b_016 舞台/logo、ep22_b_002 App
好莱坞傲慢 → 先用 ep22_b_022 Hollywood Sign、真实片场
欲望/情感 → 没有真实授权图时，才用 AI；不得用真实人物换脸
```

生成图必须标 `plate_ai=true`；参考真实图时记录 `reference_asset_id`。

## 7. 通用题材张力字段

不要为每个题材单独写一套提示词。统一加四个字段：

```text
GENRE
TONE
CHARGE
CASTING
```

### GENRE

```text
intimacy
war
politics
crime
disaster
technology
business
health
religion
sport
history
```

### TONE

```text
restrained
charged
high-contrast
documentary
mythic
```

### CHARGE

```text
low
medium
high
```

`high` 只表示构图、距离、视线、权力关系的强度，不表示允许裸露、性行为或暴力奇观。

### 示例：暧昧

```text
GENRE: intimacy
TONE: charged
CHARGE: high
SUBJECT: adult, fictional, fully clothed
ALLOWED: breath distance, almost-touch, control, hesitation, social risk
FORBIDDEN: nudity, explicit sex, voyeurism, identifiable real person
```

### 示例：战争

```text
GENRE: war
TONE: documentary
CHARGE: high
ALLOWED: aftermath, absence, debris, smoke, civilian cost
FORBIDDEN: glorification, identifiable real dead, direct violence against children
```

### 示例：政治

```text
GENRE: politics
TONE: restrained
CHARGE: medium
ALLOWED: institutional space, empty podium, security, crowd, protocol
FORBIDDEN: fake endorsement, fake news screenshot, readable fake document
```

## 8. Casting coherence

Casting 不是全局固定比例，而是由**时代 + 地点 + 叙事**决定。

```text
历史故事发生在英国/法国/美国某地
→ 默认以该时代该地的主要人群为主
→ 不为了“多样性”硬塞无关族裔面孔
```

```text
当代跨国/全球题材
→ 可以混合
→ 但每个人物的出现必须有场景或叙事理由
```

规则：

```text
1. 时代和地点优先
2. 人物族裔必须服务叙事，不是装饰
3. 不允许历史场景出现明显时代错位的人群
4. 混合比例写在项目 visual_bible，不写进全局 skill
5. 任何人物都必须成年、非真实人物或已授权
```

项目不设固定比例。

```text
每个场景按时代、地点、叙事决定
历史场景默认该时代该地主要人群
混合只在场景有明确理由时出现
```

不能出现：

```text
1960s Paris / 1970s London / 1980s New York
场景里大量无叙事理由的华人面孔
```

## 9. 重复母题的主动变化

同一视觉母题在多个 P 出现时，不允许只换光色或微调构图。

每个重复母题至少改变两个轴：

```text
机位
景别
人数
前景
屏幕内容
时间
空间关系
```

示例：放映厅

```text
P06  空影院 / 导演椅 / 从后排看
P07  男女主角并排 / 中景 / 互相注视
P15  从放映机房看 / 大全景 / 满场观众 / 屏幕有内容
```

禁止：

```text
连续出现多个空银幕
连续出现同一个座位角度
只换色调，不换机位
```

规则：

```text
同母题第 2 次出现，必须换 2 个轴
第 3 次出现，必须换空间关系或叙事功能
```

