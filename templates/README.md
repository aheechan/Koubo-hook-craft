# 新项目模板

`koubo init` 会把这些 CSV 的表头复制到新项目：

```text
<Project>/EPxx_production_plan.csv
<Project>/EPxx_entity_register.csv
...
```

只复制表头，不复制数据。

新项目直接用 v5 `asset_registry`：

```text
lifecycle
entity_id
```

旧项目不要用这些模板覆盖已有文件。
