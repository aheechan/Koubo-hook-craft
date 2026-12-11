# 专名发音表（TTS text 用）

TTS 接口只传 `text`，所以专名用独立的重拼文本，不直接改字幕。

## 规则

```text
display_text = 字幕 / 稿子 / SRT
tts_text     = 实际送给 TTS 的发音文本
```

两者：

```text
不能互相覆盖
不能把 tts_text 写进 SRT
不能把 display_text 直接当发音
```

## 英文轨

| 专名 | display_text | tts_text |
|---|---|---|
| Bourdieu | Pierre Bourdieu | Pierre Bor-dyuh |
| Arcand | Bernard Arcand | Bernard Ar-kahn |
| BnF | Bibliothèque nationale de France | Bay-en-ef |

## 中文轨

| 专名 | display_text | tts_text |
|---|---|---|
| Bourdieu | 皮埃尔·布迪厄 | 皮埃尔·布迪厄 |
| Arcand | 贝尔纳·阿尔坎 | 贝尔纳·阿尔康 |
| BnF | 法国国家图书馆 | 法国国家图书馆 |

中文按中文字符直接发音；英文重拼只用于英文 TTS。

## 扩展

新专名先查官方译名/发音；没有则：

```text
英文：按音节重拼
中文：用通行译名
```

并记录到本表。
