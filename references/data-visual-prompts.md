# 数据图表化生图提示词

用途：数据比对、价格、用户数、时间、比例、增长/下跌。  
原则：**允许模型写短标签/数字/假 UI，但只能用来源里精确存在的文本；不得自行发明数字、单位、图例。**

## 硬规则

```text
只允许 prompt 中明确给出的 text_tokens
每个 token 必须来自 production_plan / 已验证数据
最多 4–6 个短 token，每个 ≤24 字符
不允许段落、长句、轴标签、图例堆叠
生成后必须 OCR 核对：数字/单位/符号逐字一致
多一个数字、少一个符号、拼写错误 → 重生成
复杂说明仍交给下游叠加
```

## 通用结构

```text
editorial data-visual plate,
[chart type],
[relationship: two values / before-after / timeline / share],
[geometry and placement],
[palette + light],
[cinematic documentary style],
no readable text, no numbers, no labels, no logos, no fake UI, no watermark
```

## 1. 两值对比（承诺 vs 实际）

```text
editorial data-visual plate, two vertical bars on a dark grid,
one tall bar on the left, one very short bar on the right,
large empty gap between them, thin horizontal baseline,
cold blue and muted amber palette, soft studio light,
restrained cinematic documentary style, 16:9,
no readable text, no numbers, no labels, no logos, no fake UI, no watermark
```

## 2. 下跌/断崖

```text
editorial data-visual plate, a single line falling sharply from upper left to lower right,
a clean break in the line, dark background, subtle grid,
cold blue line with a small amber highlight at the break,
minimal cinematic infographic, 16:9,
no readable text, no numbers, no labels, no logos, no fake UI
```

## 3. 价格/订阅对比

```text
editorial data-visual plate, two clean subscription cards floating side by side,
equal size, one slightly higher than the other, no text on cards,
dark charcoal surface, cold rim light, amber accent edge,
premium documentary product style, 16:9,
no readable text, no numbers, no logos, no UI, no watermark
```

## 4. 时间轴

```text
editorial data-visual plate, a thin horizontal timeline rail across a dark surface,
several small milestone nodes, one node isolated at the far end,
cold blue ambient light, amber highlight on the isolated node,
minimal cinematic infographic, 16:9,
no readable text, no dates, no labels, no logos
```

## 5. 占比/份额

```text
editorial data-visual plate, a clean segmented bar,
one large muted segment and one small amber segment,
dark neutral background, precise geometry, soft top light,
restrained data-documentary style, 16:9,
no readable text, no numbers, no labels, no logos
```

## 6. 流程/机制

```text
editorial data-visual plate, three connected rectangular stages in a horizontal pipeline,
thin connecting lines, one stage dimmed, one stage highlighted amber,
dark background, cold blue ambient, minimal cinematic diagram, 16:9,
no readable text, no labels, no logos, no fake UI
```

## 精确文本版（允许模型写数字/UI）

只有数字关系是这句话的核心时，才允许把短标签写进图里。

```text
editorial data-visual plate, 16:9, dark charcoal background, subtle grid,
two vertical bars: left bar tall, right bar very short,
exact text on left: "7.4 million users promised",
exact text on right: "fewer than 500,000 actual",
clean white sans-serif for left label, muted amber for right label,
thin baseline, large empty center gap, cold blue ambient light,
restrained cinematic data-documentary style,
only these two text strings, no other numbers, no legend, no axes, no logo, no watermark
```

生成后必须核对：

```text
7.4 million users promised
fewer than 500,000 actual
```

任何额外数字、错拼、单位变化、图例文字都算失败。

## Negative prompt

```text
no readable text, no numbers, no labels, no legends, no axes text,
no logos, no fake dashboard, no stock-photo people,
no 3D pie chart, no clipart, no infographic clutter,
no watermark, no UI screenshots, no social media interface
```

## 风格匹配

- 与剧集一致：冷色、低饱和、暗背景、单一琥珀强调色。
- 不要彩色 3D 图表，不要扁平商务 PPT。
- 不要生成真实数字；数字一律下游叠加。
- 图表主体占画面 55–70%，留出字幕/角标安全区。
- 同章最多 2 个同类图表；柱状/折线/时间轴交替。
