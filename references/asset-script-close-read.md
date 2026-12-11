# 素材—脚本细读

位置：搜索候选池之后、26%–35% / 13%–26% 覆盖计算之前。

目的：不是“图片看起来相关”，而是**这张图能不能对应到某一句具体文案**。

## 输入

```text
EPxx_asset_pool.csv
EPxx_production_plan.csv
EPxx_sentence_timing.json
contact sheet
```

## 每张候选必须填

```text
asset_id
visible_subject       画面主体
visible_action        可见动作/状态
visible_setting       地点/空间/时代
visible_text          可见文字/logo/UI（只记录，不推断）
matched_P             对应生产 P
matched_sentence_id   对应句子 ID
match_evidence        哪一句的哪个词/关系被画面证明
match_score           4/3/2/1
decision              keep / reject
```

## 评分

```text
4 = 换一句话就不成立
3 = 清楚对应 anchor + evidence
2 = 通用图，换句也能用
1 = 错人物/错品牌/错时代/无关
```

## 硬规则

- 只有 `3/4` 且 `matched_sentence_id` 非空，才算有效素材。
- 2 分：进 `rejected`，不计入 26%–35% / 13%–26%。
- 1 分：直接废弃。
- 同一张图只能对应一个主句；其他句子用裁切/推拉时另记 `secondary_use`。
- 一张图找不到对应句子，不强行分配。
- 人物图必须核对身份；品牌图必须核对品牌/产品。
- 数据图必须核对数字/单位；数字错即 1 分。

## 输出

```text
EPxx_image_script_match.csv
EPxx_image_script_match.meta.json
```

## 覆盖计算

只有 `decision=keep` 且 `match_score>=3` 的素材才进入：

```text
T_search = Σ min(5s, 有效候选可承载时长)
T_used   = Σ 实际进入 shot_plan 的有效素材时长
```
