# 旧项目迁移（仅旧项目）

本文件不进入新项目默认流程。  
只有项目已有 v178 之前生成的 `asset_registry.csv` 时才使用。

## 1. 适用条件

```text
已有旧 asset_registry.csv
registry 的 role 里可能有：
broll / visual / shot / i2v_source
```

新项目不需要本文件。

## 2. 先备份

```text
copy EPxx_asset_registry.csv EPxx_asset_registry.csv.bak
```

## 3. 迁移

```bash
python scripts/migrate_roles.py <project>/EPxx_asset_registry.csv
```

迁移内容：

```text
broll      → concept
visual     → concept
shot       → scene
i2v_source → i2v_frame
person 资产回填 entity_id
```

## 4. 迁移后

```text
gate2b schema 才能通过
```

如果项目没有旧 role：

```text
不需要执行
```
