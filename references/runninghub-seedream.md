# RunningHub API v2：文生图 / 图生图

用于口播稿补写实图、场景图、概念图。  
默认全部走 RunningHub 新 AI App。

## 1. 凭据

API key 不写进 skill 正文，也不写进项目文件。

本地位置：

```text
C:\Users\liang\.dsh\secrets\runninghub.env
```

格式：

```text
RUNNINGHUB_API_KEY=...
RUNNINGHUB_APP_ID=2130919237806985218
```

脚本自动读取：

```text
1. RUNNINGHUB_API_KEY 环境变量
2. ~/.dsh/secrets/runninghub.env
```

不要截图、日志或回复里打印 key。

## 2. 统一 App 与节点

```text
App ID: 2130919237806985218
文本节点: 14 / fieldName=text
参考图节点: 15, 16, 18, 19, 20, 22（最多 6 张）
```

文生图只提交节点 14。  
图生图提交节点 14 + 参考图节点。

## 3. 文生图

```powershell
python .dsh\skills\koubo-hook-craft\scripts\runninghub_seedream.py `
  "A cinematic wide shot of a 19th-century English cotton mill at night, gas lamps, dark blue and amber, realistic, no text, no logos" `
  "<PROJECT_ROOT>\Agent_Work\image\01_Rawfolds_Mill_AI.png"
```

脚本流程：

```text
POST /openapi/v2/run/ai-app/2130919237806985218
→ 轮询 POST /openapi/v2/query
→ 下载结果 URL
```

## 4. 图生图

先上传参考图：

```powershell
curl --location --request POST 'https://www.runninghub.ai/openapi/v2/media/upload/binary' `
  --header 'Authorization: Bearer <API_KEY>' `
  --form 'file=@.\tmp\ref.png'
```

返回：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "type": "image",
    "download_url": "xxxx.png",
    "fileName": "openapi/xxxx.png",
    "size": "3490"
  }
}
```

脚本会自动上传：

```powershell
python .dsh\skills\koubo-hook-craft\scripts\runninghub_multiref.py `
  "Cinematic editorial reconstruction of two founders shaking hands in a Beijing cafe, 2023, natural window light, no text, no logos" `
  "<PROJECT_ROOT>\Agent_Work\image\AI_two_founders_cafe.png" `
  --ref .\tmp\ref_a.jpg --ref .\tmp\ref_b.jpg
```

## 5. 直接调用 API

### 提交文生图

```bash
curl --location --request POST \
  'https://www.runninghub.ai/openapi/v2/run/ai-app/2130919237806985218' \
  --header "Content-Type: application/json" \
  --header "Authorization: Bearer $RUNNINGHUB_API_KEY" \
  --data-raw '{
    "nodeInfoList": [
      {"nodeId": "14", "fieldName": "text", "fieldValue": "PROMPT", "description": null}
    ],
    "instanceType": "default",
    "usePersonalQueue": "false"
  }'
```

### 提交图生图

```bash
curl --location --request POST \
  'https://www.runninghub.ai/openapi/v2/run/ai-app/2130919237806985218' \
  --header "Content-Type: application/json" \
  --header "Authorization: Bearer $RUNNINGHUB_API_KEY" \
  --data-raw '{
    "nodeInfoList": [
      {"nodeId": "14", "fieldName": "text", "fieldValue": "PROMPT", "description": null},
      {"nodeId": "15", "fieldName": "image", "fieldValue": "openapi/ref.png", "description": null}
    ],
    "instanceType": "default",
    "usePersonalQueue": "false"
  }'
```

### 查询

```bash
curl --location --request POST \
  'https://www.runninghub.ai/openapi/v2/query' \
  --header "Content-Type: application/json" \
  --header "Authorization: Bearer $RUNNINGHUB_API_KEY" \
  --data-raw '{"taskId":"TASK_ID"}'
```

## 6. 请求参数

| 参数 | 必填 | 说明 |
|---|---|---|
| `nodeInfoList` | 是 | 节点参数 |
| `instanceType` | 否 | `default` / `plus` / `ultra` |
| `usePersonalQueue` | 否 | 是否个人独占队列 |
| `retainSeconds` | 否 | 仅企业共享 Key；10–180 秒 |
| `webhookUrl` | 否 | 完成回调 |

## 7. 响应与下载

任务状态：

```text
QUEUED
RUNNING
SUCCESS
FAILED
```

结果：

```json
{
  "taskId": "...",
  "status": "SUCCESS",
  "results": [
    {
      "url": "https://.../output.png",
      "nodeId": "5",
      "outputType": "png"
    }
  ]
}
```

重要：

```text
结果 URL 有效期约 24 小时
必须立即下载
```

## 8. 提示词写法

```text
Era and place first.
Camera and light second.
Texture third.
```

示例：

```text
1812, Lancashire, England. A cramped damp cellar with a wooden handloom.
Late-night oil lamp, cold blue shadows, warm amber highlights, dust in the air.
Photoreal, 35mm, shallow depth of field, no text, no logos, no identifiable real person.
```

避免：

- 不用真实人物姓名伪造“新闻照片/现场照”。
- 不生成官方文件、新闻截图、真实品牌海报。
- 画面里不出现可读文字；文字后期加。
- 不用“documentary photo of [real event]”这类会被误认为档案的措辞。

## 9. 生成后处理

```text
下载到 Agent_Work/image/
文件名带 _AI
原尺寸保存
不缩到 1920×1080
不裁剪
不重新编码
素材清单标 synthetic
```

生成图不能冒充历史照片。

## 10. 失败处理

```text
QUEUED / RUNNING → 继续查询，不重复提交
FAILED → 保留 taskId 和失败原因，改 prompt 再重试
URL 超过 24h → 重新生成
鉴权/余额失败 → 停止，不换 key，不绕过
```

## 11. 测试记录

```text
t2i：taskId 2130920733052071938，SUCCESS
i2i：taskId 2130921078763376641，SUCCESS
```

测试输出：

```text
tmp/rh_t2i_test.png
tmp/rh_i2i_test.png
```
