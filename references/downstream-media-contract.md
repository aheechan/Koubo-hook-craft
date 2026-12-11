# 下游媒体交接合同

适用：`koubo-hook-craft` → `video-explainer`

## 0. 两个 manifest 不是同一个文件

```text
asset_manifest.csv
  上游单端
  asset_id / file / exists / sha256 / size / used_in

media_manifest.csv
  下游双端
  asset_id / source_file / mirror_file / sha256 / mirror_sha256 / size / match
```

规则：

```text
asset_manifest 用于上游资产盘点
media_manifest 用于下游渲染前校验
READY 必须引用 media_manifest
不能用 asset_manifest 冒充 media_manifest
```

## 1. 必交 media_manifest.csv

```text
asset_id,source_file,mirror_file,sha256,mirror_sha256,size,match
```

规则：

- 每个 shot_plan 引用的 asset 一行。
- `sha256` 是上游 source。
- `mirror_sha256` 是下游 public/assets 副本。
- `match=yes` 必须两侧都存在且哈希一致。
- 缺文件、旧文件、哈希不一致，下游禁止渲染。

## 2. asset_id 命名

唯一主键：

```text
shot_plan.asset_id
```

格式示例：

```text
ep21_033_AI
ep21_jumper_001
ep21_larry_001
```

规则：

```text
不带目录
不带扩展名
_AI 是 ID 的一部分，不能剥
大小写敏感
```

总表 `assets[]` 写完整路径；归一化只允许：

```text
basename → 去扩展名 → 与 asset_id 精确比较
```

禁止：

```text
只匹配 epNN_NNN
去扩展名后再去 _AI
大小写不敏感兜底
```

## 3. READY

`EPxx_READY.json` 必须包含：

```text
files.sentence_timing
files.shot_plan
files.asset_table
files.content_plan
files.media_manifest
media_manifest_sha256
```

`finished_at` 必须晚于所有声明文件 mtime。

## 4. 下游验收顺序

```text
1. 读 READY + media_manifest
2. 逐 asset 比对 sha256
3. 编译 manifest
4. 渲染
5. 成片帧抽查
```

## 5. 下游反馈闭环

下游报“素材不在总表”时，先区分：

```text
上游缺数据
还是下游 asset_id 归一化 bug
```

必须给出：

```text
总表是否包含
上游文件是否存在
哈希是否一致
解析器匹配规则
```

不能直接让上游补图。
