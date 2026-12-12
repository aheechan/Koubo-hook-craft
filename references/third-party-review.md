# 第三方审查指南（koubo-hook-craft）

审查对象：当前 skill，不是某个具体项目。

审查模式：

```text
只读
不调用 API
不生成图片/视频
不修改项目
需要执行时只用临时 fixture
```

## 1. 先确认权威顺序

发生冲突时按以下顺序判断：

```text
1. SKILL.md
2. references/confirmed-decisions.md
3. workflow.json / policy/
4. contracts/
5. gates/
6. scripts/
```

报告必须写：

```text
文件
行号
原文
冲突对象
影响
```

不能只写“感觉不一致”。

## 2. 文件清单

检查：

```text
SKILL.md
workflow.json
policy/default.json
contracts/*.json
gates/*.py
scripts/koubo.py
tests/
references/
```

确认：

```text
没有 manual 机制
没有 EP23 / EP22 专属配置
没有旧路径 api_gen / image / video 作为当前目录
```

## 3. 文档 vs 执行层

逐项对照：

| 文档规则 | 执行位置 | 是否一致 |
|---|---|---|
| 目录合同 | `check_structure.py` | |
| 字段合同 | `contracts/*.json` | |
| 步骤顺序 | `workflow.json` | |
| 阈值 | `policy/default.json` | |
| gate 规则 | `gates/*.py` | |
| READY | `koubo.py ready` | |

重点找：

```text
文档写了，但 gate 没查
gate 查了，但文档没写
脚本用了旧路径
policy 阈值和文档不一致
```

## 4. 状态机

检查：

```text
koubo init 是否 scaffold
koubo status 是否只读
koubo next 是否只返回当前允许动作
gate fail 是否阻止 advance
advance 是否只能走 workflow.next
READY 是否只能由 koubo ready 生成
```

## 5. 门闸完整性

逐 gate 问：

```text
它声称检查什么？
实际检查什么？
缺少什么？
能否用假数据 pass？
```

重点：

```text
gate0 目录
gate1a 写作/事实/P
gate1b TTS/timing
gate2 实体/搜索/occurrence/coverage
gate2c API/unit/数量/丰富性/时间
gate2b registry/footage
gate3 Lip-sync/face
gate4 shot_plan/media/plate/step25
```

## 6. 合同与真实数据

用 fixture 或临时项目验证：

```text
required 字段
primary_key 唯一
enum
join key
空值
路径存在
```

不要只看 JSON 文件。

## 7. 搜索与 API 顺序

必须验证：

```text
没有 search_gate 时不能 API
P0 不能 API 替代
API 资产必须绑定 unit
```

尝试构造：

```text
search_gate=false + api log
→ 应 fail
```

## 8. 数量 / 丰富性 / 时间

检查 `gate2c`：

```text
i2v 数 ≤ 独立 unit 数
每 P 4–8
visual_id 唯一
first_frame 唯一
shot_brief 不重复
repeat_of 至少 2 轴
图片 1.5–5s
i2v 3–9s
sentence 覆盖
总时长 = 音频
```

构造负例，确认会 fail。

## 9. READY 与下游

检查：

```text
READY 是否包含 shot_plan / media_manifest / step25 / plate_meta / lipsync
sha256 是否对应当前文件
media_manifest match 是否全部 true
step25 是否 PASS，不只是存在
plate_meta 是否与 shot_plan join
```

## 10. 安全与绕过

检查：

```text
agent 能否手改 state
能否直接写 READY
能否绕过 koubo.py 调 API
能否用旧文件冒充当前文件
approval 是否真的被 gate 检查
```

## 11. 测试

要求：

```text
正向 fixture 通过
负向 fixture 失败
gate 改动能被测试捕获
```

至少检查：

```text
tests/test_a_prime.py
```

## 12. 变更风险

检查：

```text
policy 是否可改阈值
contract 是否有版本
旧项目是否被新 gate 打断
schema 是否只做加法
是否有 migration
```

## 13. 报告格式

每条问题：

```text
ID
严重度：blocker / high / medium / low
位置
现状
为什么违反规则
可复现步骤
建议修复
是否需要改 gate / contract / policy / doc
```

## 14. 不建议的审查方式

```text
只读 SKILL.md
只数文件数量
只挑文案
不构造负例
不跑 gate
不区分“文档问题”和“执行问题”
```

## 15. 审查结论模板

```text
结论：可执行 / 有条件可执行 / 不可执行

blocker:
high:
medium:
low:

已确认的硬规则:
未闭合的硬规则:
建议下一步:
```
