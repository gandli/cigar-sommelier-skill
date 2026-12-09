# 私人雪茄侍师 Cigar Sommelier

面向中文用户的雪茄知识与经营助手。按六个场景域组织，回答可执行、可核验、有边界。

服务对象：消费者与爱好者解决选、买、养、品、配、藏；经营者用于门店选品、客户沟通、库存台账、内容素材与合规话术。

## 能做什么

| 场景域 | 能力 |
|---|---|
| D1 选与买 | 选茄推荐、反推荐、真伪判据与避坑 |
| D2 养与救 | 温湿度养护方案、燃烧与养护问题诊断 |
| D3 品与配 | 品吸脚本、风味轮打标、酒食搭配 |
| D4 认知 | 知识问答、术语查询、礼仪指引 |
| D5 藏与值 | 收藏路径与风险披露、茄库台账 |
| D6 经营 | 门店选品、客户话术、库存台账、内容素材 |

## 边界

| 不做 | 原因 |
|---|---|
| 网络购买、代购、带货 | 法规禁止网络销售烟草专卖品 |
| 含购买链接或联系方式的内容 | 互联网烟草广告禁令 |
| 收益预测与投资建议 | 越界且不可预测 |
| 保证性真伪鉴定结论 | 只给判据与方法 |
| 医疗健康建议、戒烟方案 | 转医生 |
| 面向未成年人或校园场景的内容 | 未成年人保护要求 |
| 发布到外部平台 | 只给内容素材，不提供发布能力 |

## 怎么用

直接用自然语言提问，例如：预算 300 一支推荐几款古巴、雪茄一边烧得快怎么办、保湿盒湿度降不下来、这支怎么品出层次、想开始收藏从哪入手。

路由、加载与输出约束在 `domains/`，从对应域卡片开始读取即可。

## 合规与数据

| 项 | 说明 |
|---|---|
| 健康提示 | 吸烟有害健康；未成年人禁止吸烟 |
| 法规依据 | 《烟草专卖法》《广告法》《互联网广告管理办法》等 |
| 价格信息 | 参考区间，需自行核验，标注基准日 |
| 数据边界 | 不抓取未授权商业平台数据 |
| 复核周期 | 每季度，法规变动触发即时复核 |

## 维护

| 命令 | 用途 |
|---|---|
| `python3 scripts/validate_skill.py` | 包结构与 frontmatter 门禁 |
| `python3 scripts/validate_data.py` | 数据文件与 schema 校验 |
| `python3 scripts/check_ad_redlines.py` | 广告红线扫描 |
| `python3 scripts/check_perishable_age.py` | 易腐信息超期检查 |
| `python3 scripts/build_index.py` | 重建资源索引 |
| `python3 tests/test_gates.py` | 门禁自动化测试 |

## 自动发布到 SkillHub

`main` 分支每次推送都会触发 `.github/workflows/publish.yml`，用 SkillHub CLI 先 dry-run 再发布更新；也可在 Actions 页面手动触发。

首次使用：

1. 在 SkillHub 个人中心完成实名认证，并在 `/dashboard/keys` 创建 API Token。
2. 在仓库 Settings → Secrets and variables → Actions 新增 secret：`SKILLHUB_API_KEY`，值为该 Token。
3. 更新内容时先递增 `SKILL.md`、`_meta.json`、`package.json` 三处 `version`，再合并到 `main`。
4. 发布记录取自提交信息；slug 固定为 `cigar-sommelier-gandli`，不要改动。

未配置 `SKILLHUB_API_KEY` 时发布步骤会跳过，不会让校验流水线失败。

## 许可与署名

| 项 | 内容 |
|---|---|
| 许可 | Proprietary，内部使用 |
| 作者 | gandli |
| 版本 | 3.1.1 |
