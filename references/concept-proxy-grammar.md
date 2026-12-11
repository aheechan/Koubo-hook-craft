# 概念 → 视觉代理语法

适用：失败、傲慢、欲望、恐惧、腐败、剥削、希望、孤独、创新、命运等不可直接拍摄的词。

## 1. 不要存“词 → 固定图”

错误：

```text
Quibi 失败 → Quibi 舞台
好莱坞傲慢 → Hollywood Sign
```

这只能用于某个具体选题，换题材就失效。

正确：

```text
概念类 → 关系结构 → 代理类 → 当前题材的真实物/场景
```

---

## 2. 概念拆成四元组

```text
主体 Agent
关系 Relation
方向 Direction
结果 Consequence
```

例：

```text
Quibi 失败
主体：Quibi
关系：高投入 + 高承诺
方向：向下
结果：落空/关停

好莱坞傲慢
主体：好莱坞
关系：权力高位
方向：俯视/排除
结果：他人被挡在门外

欲望
主体：成年人物
关系：吸引 + 距离
方向：靠近/遮挡
结果：未完成
```

---

## 3. 代理类

```text
artifact    产品/logo/文件/机器/衣物
space       舞台/大门/空房/走廊/高台
body        姿态/剪影/手/腿/背影/距离
material    金/锈/玻璃/红布/灰尘/水
motion      坠落/上升/断裂/打开/关闭
social      人群/空场/两人/一人
time        黎明/黄昏/废墟/新建筑
institution 法院/议会/片场/实验室/医院
```

---

## 4. 宽泛映射

| 概念 | 关系结构 | 代理方向 | 例子 |
|---|---|---|---|
| 失败 | 高投入 → 结果落空 | 空、残留、断裂、关闭 | 空舞台、停摆产线、黑屏、断线 |
| 傲慢 | 权力高位 → 他人被排除 | 高、大、低机位、隔离 | 巨幅招牌、高台、空会议室、背影对人群 |
| 欲望 | 吸引 + 距离 | 近、遮、露、红、暗 | 红裙、腿部剪影、车门、低机位、暗部 |
| 恐惧 | 威胁 + 不可见 | 阴影、遮挡、窄空间 | 半开的门、走廊、背后空椅 |
| 腐败 | 制度 + 隐秘交换 | 信封、合同、现金、密室 | 密封文件、酒杯、空椅 |
| 剥削 | 劳动 + 抽取 | 手、机器、时钟、拥挤 | 纺织机、打卡钟、密集工位 |
| 希望 | 封闭 → 打开 | 光、地平线、门、上升 | 日出、开门、手伸出 |
| 孤独 | 尺度 + 分离 | 小人物 + 大空间 | 空旷车站、单人餐桌 |
| 创新 | 旧结构 → 新事物 | 穿透、打开、光 | 旧墙中的新屏幕、原型机 |
| 命运 | 不可逆 + 分岔 | 轨道、门、十字路 | 铁轨分叉、两扇门 |

这不是固定图库，是**关系语法**。

---

## 5. 选择顺序

```text
1. 这个题材有没有真实主体？
   有 → 真实 logo/地标/产品/档案优先
   没有 → 进入代理类
2. 这个概念属于哪一类关系？
3. 选一个代理类，不选三个
4. 选一个视觉动词
5. 写一个镜头
```

例：

```text
另一个科技产品失败
→ 真实主体：该公司
→ 关系：高承诺 → 落空
→ 代理：空发布会舞台 + 仍亮着的 logo
→ 真实资产优先；没有才 img2img
```

```text
另一个行业的傲慢
→ 真实主体：该机构
→ 关系：权力高位 → 排除
→ 代理：低机位巨大门头 + 门外小人
→ 真实建筑/招牌优先
```

```text
不指涉真实人物的欲望
→ 关系：吸引 + 距离
→ 代理：成年女性腿部剪影 + 车门 + 红裙
→ carrier=ai_scene
→ adult/non-explicit
```

---

## 6. attention_plan 字段

```text
anchor_type       concept
anchor_span       概念短语
concept_class     failure / arrogance / desire / fear / corruption / exploitation / hope / loneliness / innovation / fate
relation          主体 + 关系 + 方向 + 结果
proxy_class       artifact / space / body / material / motion / social / time / institution
proxy_object      具体可见物
proxy_basis       为什么这个代理能表达这个概念
symbolic_level    low / medium / high
adult_non_explicit true/false
carrier           real_asset / img2img / ai_scene / diagram
```

校验：

```text
concept_class 必须在枚举内
proxy_class 必须与 concept_class 兼容
proxy_object 必须可见
proxy_basis 不能为空
一个镜头只能一个 concept_class
```

---

## 7. 盲测

```text
只看图，不看文案
问：这张图在表达什么关系？
答案与 concept_class 同向 → 通过
只看出“好看” → 失败
```

---

## 8. 真实素材优先

```text
真实主体存在 → 真实 logo/地标/产品/档案
真实主体不存在 → 代理类
代理也不成立 → 不拍这个概念，换句子
```

不是所有概念都必须配图；拍不出来就承认，不要用万能空镜。
