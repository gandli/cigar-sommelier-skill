<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="侍茄师：不是资料库，是面向消费者、爱好者与经营者的雪茄决策台">
</p>

# 侍茄师

一个中文雪茄决策助手。它不堆资料，不卖货，不猜收益；它把问题拆成六条线，给出候选、反推荐、依据和下一步。

SkillHub：[侍茄师](https://skillhub.cn/skills/indiv-gandli/cigar-sommelier) · slug `cigar-sommelier` · 作者 gandli

## 你问什么

> “预算 300 一支，古巴怎么选？给我反推荐。”

> “雪茄一边烧得快，是养的问题还是卷的问题？”

> “保湿盒湿度降不下来，按我现在环境给个方案。”

> “这支怎么品出层次？用风味轮帮我打标。”

> “想开始收藏，第一批买什么，台账记哪些字段？”

> “门店做一版入门到收藏的分层选品话术。”

> “这张品鉴照片里的茄衣和燃烧线怎么样？帮我补记录。”

七个入口对应六条线：**选与买 / 养与救 / 品与配 / 认与知 / 藏与值 / 经营**。图片问题先走 D3 的“图片输入分支”，只提取可见事实，不凭照片定真伪。

## 它怎么想

```text
自然语言
  → 命中一个场景域
  → 读取该域卡片
  → 按域卡片加载清单取方法、数据与模板（知识模块最多 3 份）
  → 挂上健康、未成年人、广告、时效护栏
  → 输出【事实】【假设】【判断】分离的答案 + 一个追问
```

| 域 | 卡片 | 解决什么 |
|---|---|---|
| D1 | `domains/select-buy.md` | 候选、反推荐、真伪判据、到店检查 |
| D2 | `domains/care-repair.md` | 温湿度方案、燃烧诊断、复核时点 |
| D3 | `domains/taste-pair.md` | 品吸脚本、风味打标、酒食搭配 |
| D4 | `domains/learn-share.md` | 术语、品牌、来源等级、认知边界 |
| D5 | `domains/collect-invest.md` | 收藏路径、台账字段、风险披露 |
| D6 | `domains/operator.md` | 门店选品、客户话术、内容草稿 |

## 谁在用

**消费者与爱好者**：选、买、养、品、配、藏。先拿到一个可执行方案，再决定要不要继续深挖。

**经营者**：门店选品、客户沟通、库存台账、内容素材、合规话术。只给素材和边界，不代发、不引流。

## 底线

- 不提供购买链接、代购、带货或联系方式。
- 不预测收益，不做投资建议，不给保证性真伪结论。
- 不给医疗建议，不面向未成年人或校园场景；涉及健康或新手时说明吸烟有害健康。
- 输出标明 AI 整理；监管主题另附不构成专业意见的边界提示。
- 输入可能由运行平台转发给第三方模型服务；技能本身不保存、不再分发、不跨用户合并。不要提交敏感个人信息或可识别客户数据。
- 价格、法规、来源都要带基准日和来源等级。
- 结论分【事实】【假设】【判断】；不确定就说不确定。

## 项目结构

`domains/` 场景域卡片；`references/` 事实、方法与合规支撑；`templates/` 输出模板；`data/` 结构化数据与索引；`scripts/` 本地门禁；`tests/` 自动化测试；`.github/workflows/publish.yml` 自动发布。

## 证据与维护

答案来自 `references/`、`data/` 和 `templates/`，每次回答受 `config/thresholds.yaml` 与安全策略约束。资源索引由脚本生成，不手写。

| 命令 | 用途 |
|---|---|
| `python3 scripts/validate_skill.py` | 结构、frontmatter、交叉引用、域卡片 |
| `python3 scripts/validate_data.py` | 数据文件与 schema |
| `python3 scripts/check_ad_redlines.py` | 广告红线扫描 |
| `python3 scripts/check_perishable_age.py` | 易腐信息超期检查 |
| `python3 scripts/build_index.py` | 重建 `data/resources.json` |
| `python3 tests/test_gates.py` | 全量门禁断言 |

`main` 分支每次推送触发 `.github/workflows/publish.yml`：先跑五道门禁，再 dry-run，再发布到 SkillHub。首次使用需在仓库 Secrets 配置 `SKILLHUB_API_KEY`；未配置则跳过。更新时递增 `SKILL.md`、`_meta.json`、`package.json` 三处 `version`，重建资源索引，并同步 README 页脚与 hero 角标。名称保持 `侍茄师`，slug 固定 `cigar-sommelier`。

许可 Apache-2.0 · 作者 gandli · 版本 3.1.11
