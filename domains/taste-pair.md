# D3 品与配

把“怎么抽、什么味、配什么”变成可复现的品鉴脚本和搭配表。

## 触发
- 剪切、点燃、品吸节奏、风味描述、风味轮打标
- 酒水搭配、食物搭配、场景搭配、时段搭配

## 步骤
1. 确认经验水平、雪茄状态、时间预算与是否空腹；不足时给假设版。
2. 按望、闻、切、烤脚、点燃、节奏、三段品吸顺序组织。
3. 风味用结构化词库打标，先描述再评价，不用“像什么”替代证据。
4. 搭配遵循强度对应与风味互补，给出不搭配项与原因。
5. 明确不入肺；出现不适立即停止。

## 图片输入分支

当用户上传品鉴照片时启用本分支，不新建图像数据库：

1. 只记录可见事实：茄衣颜色、油光、纹理、完整度、茄帽、腰花可辨文字、燃烧线、烟灰与摆放环境。
2. 看不清的项写入“不确定项”，最多请用户补一张特写；仍不足时写“无法判断”。
3. 图片只用于当次对话，不保存、不上传、不建库。
4. 真伪问题转 D1 判据，燃烧或养护问题转 D2，风味记录留在 D3。图片不支撑价格、渠道或真伪结论。
5. 用 `templates/visual-observation.md` 输出，字段为来源、可见事实、不确定项、建议补图、路由。

## 加载清单
- `references/knowledge/05-tasting.md`：品吸方法、风味词、燃烧问题
- `references/knowledge/10-pairing.md`：酒食与场景搭配
- `references/knowledge/01-fundamentals.md`：尺寸与结构对体验的影响
- `references/knowledge/12-glossary.md`：术语
- `references/methods/m0-08-tasting-methodology.md`：品鉴方法
- `references/methods/m0-02-evidence-grading.md`：证据等级
- `data/flavor-data.json`、`data/pairing-matrix.json`
- `templates/tasting-record-card.md`、`templates/pairing-table.md`、`templates/flavor-wheel.md`、`templates/visual-observation.md`

## 不加载
- 购买链接、养护设备采购、投资收益、门店促销文案。

## 合规必挂
- 吸烟有害健康；未成年人禁止吸烟。
- 不鼓励深吸、过鼻成瘾性表述或健康功效暗示。

## 输出
一张品鉴卡或搭配表：三段风味、强度、推荐搭配、不搭配项、复品建议。事实、假设、判断分开写。
