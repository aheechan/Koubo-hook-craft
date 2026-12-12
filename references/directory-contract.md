# Agent_Work 目录合同

参照 EP22 稳定结构。  
新项目必须先 scaffold，不允许在 `Agent_Work` 根目录临时新建分类目录。

## 上下游边界

```text
上游区（本 skill 管）：
  online_search / shot_plan / state

下游区：
  Agent_Work/Manual_Tipz（video-explainer 管，本 skill 不检查）
  <Project>/delivery（镜像根，在项目根，不在 Agent_Work）

check_structure 只查上游区 + policy.extra_top_dirs
```

## 项目根

```text
<Project>/
  VO_render/              TTS
  VO_face render/         Lip-sync 输出 + 角色形象照片
```

i2v 成片命名：

```text
EPxx_I2V_Pxx_kk.mp4
kk 两位零填充（P04_01，不是 P04_1）
```

Lip-sync 角色照片放在：

```text
VO_face render/
```

并在 asset_registry 登记：

```text
role=lip_sync_source
source_type=upload
status=approved
```

## Agent_Work

## 标准结构

```text
Agent_Work/
  online_search/
    image/
      candidates/
      api_gen/
      api_gen_refs/
    video/
    entity/
    visual_units/
      search/
      search_all/
    logs/
  shot_plan/
    footage/
    data_cards/
    i2v/
    i2v_frames/
    EPxx_shot_plan.csv
    asset_manifest.csv
  state/
  _archive_YYYYMMDD/
    image_duplicates/
    old_manifests/
```

## 唯一目录映射

| 内容 | 唯一目录 |
|---|---|
| 搜索候选 | `online_search/image` |
| API 原图 | `online_search/image/api_gen` |
| API 参考图 | `online_search/image/api_gen_refs` |
| 原始视频 | `online_search/video` |
| 实体搜索 JSON | `online_search/entity` |
| visual unit 搜索 | `online_search/visual_units` |
| 搜索日志 | `online_search/logs` |
| 正式静帧 | `shot_plan/footage` |
| 数据卡 | `shot_plan/data_cards` |
| i2v 首帧 | `shot_plan/i2v_frames` |
| 正式 i2v | `shot_plan/i2v` |
| 运行状态/批准 | `state` |
| 旧重复/旧 manifest | `_archive_YYYYMMDD` |

## 禁止

```text
Agent_Work/api_gen/
Agent_Work/api_gen_refs/
Agent_Work/image/
Agent_Work/video/
Agent_Work/entity_search/
Agent_Work/online_search_candidates/
Agent_Work/visual_unit_search/
Agent_Work/visual_unit_search_all/
```

这些名字只能作为历史归档，不能作为当前有效输入。

## 规则

```text
1. 原始候选和正式素材物理分开
2. 数据卡不进 footage
3. i2v 首帧和 i2v 成片分开
4. 旧文件只进 _archive_YYYYMMDD
5. 脚本输出必须写进对应目录
6. 不允许在 Agent_Work 根目录新增临时分类目录
```

## 检查

```text
scripts/check_structure.py <project_dir>
```

失败即停止后续步骤，先整理目录。
