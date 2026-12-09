# 资源总览

> 版本 v3.1.0 ｜ 基准日 2026-10-19
> 用途：一页看清本技能包的全部可用资源与入口
> 数据源：`data/resources.json`

---

## 一、可视化工具（5 个，全部支持导出或打印）

| 工具 | 入口 | 用途 | 适用场景 |
|---|---|---|---|
| **风味轮打标卡** | `assets/flavor-wheel/index.html` | 勾选刻度与风味词，生成品吸记录 | D3 品鉴 |
| **养护时间线** | `assets/storage-timeline/index.html` | 四类流程时间轴（过干恢复/冷冻除虫/降湿/醇化） | D2 养护 |
| **诊断决策树** | `assets/diagnosis-tree/index.html` | 点击现象查看根因、修正与止损线 | D2 诊断 |
| **搭配矩阵** | `assets/pairing-matrix/index.html` | 按强度筛选饮品与食物搭配 | D3 搭配 |
| **收藏路径图** | `assets/collection-path/index.html` | 五阶段路径与风险披露 | D5 收藏 |

**共性**：单文件零依赖、数据来自 `data/*.json`、暖白配色、支持移动端与打印。

---

## 二、输出模板（13 个）

| 模板 | 用途 | 服务场景 |
|---|---|---|
| `templates/recommendation-table.md` | 选茄推荐表（含反推荐） | D1 |
| `templates/diagnostic-card.md` | 问题诊断卡（含止损线） | D2 |
| `templates/storage-plan.md` | 养护方案（含时间线） | D2 |
| `templates/diagnosis-tree.md` | 诊断决策树速查 | D2 |
| `templates/tasting-script.md` | 品鉴脚本三段式 | D3 |
| `templates/tasting-record-card.md` | 品吸记录卡（8 段式） | D3 |
| `templates/pairing-table.md` | 搭配表（含不推荐） | D3 |
| `templates/flavor-wheel.md` | 风味轮打标卡（Markdown 镜像） | D3 |
| `templates/collection-path.md` | 收藏路径（含风险披露） | D5 |
| `templates/brand-cards.md` | **品牌卡片（全量 32 个）** | D1/D4 |
| `templates/vitola-cards.md` | **型号速查卡（15 个尺寸）** | D1 |
| `templates/content-draft.md` | 内容成稿（含合规提示） | D6 |
| `templates/content-outline.md` | 内容纲要（轻量版） | D6 |

---

## 三、结构化数据（7 个）

| 数据文件 | 内容 | 被谁使用 |
|---|---|---|
| `data/brands.json` | 32 个品牌字典 | `templates/brand-cards.md` |
| `data/vitolas.json` | 15 个型号字典 | `templates/vitola-cards.md` |
| `data/thresholds.json` | 数值配置 JSON 镜像 | `assets/storage-timeline`、`assets/collection-path` |
| `data/diagnosis-tree.json` | 11 项诊断决策树 | `assets/diagnosis-tree` |
| `data/pairing-matrix.json` | 30 条搭配矩阵 | `assets/pairing-matrix` |
| `data/flavor-data.json` | 风味轮数据（权威源） | `assets/flavor-wheel` |
| `data/resources.json` | 资源登记表（本表数据源） | 本文件 |

**Schema 规范**：`data/SCHEMA.md`（含字段类型约束与 22 条校验规则）

---

## 四、提示词（7 个）

| 提示词 | 用途 |
|---|---|
| `prompts/_shared-constraints.md` | 公共红线、风格与预算（所有场景） |
| `prompts/d1-select-buy.md` ~ `d6-content-reuse.md` | 六域场景提示词（各含正例与反例） |

**接线状态**：12 个 workflow 全部引用对应提示词。

---

## 五、方法论（13 个）

| 系列 | 内容 | 数量 |
|---|---|---:|
| m0 基础 | 证据分级、选茄前置、缺陷诊断、参数化、品吸方法 | 5 |
| m1 质量 | 跨品类结构、防伪清单、价格口径、评分证据、反推荐 | 5 |
| m3 应用 | 茄标识别、品吸到茄评、茄库台账 | 3 |

---

## 六、合规与安全

| 文件 | 职责 |
|---|---|
| `references/compliance/legal-boundaries.md` | 烟草法规（条款级核验 8 部法规） |
| `references/compliance/advertising-redlines.md` | 互联网烟草广告红线 |
| `references/compliance/commercial-data-boundaries.md` | 商业数据红线 |
| `references/safety/risk-and-gate-policy.md` | R0-R3 风险分级与闸门 |
| `references/data-sources-p0~p3.md` | 四层数据源登记 |
| `references/authoritative-source-map.md` | S/A/B/C/D 来源分级 |

---

## 七、质量与验证

| 资源 | 用途 |
|---|---|
| `tests/test_gates.py` | 51 条自动化断言 |
| `scripts/validate_skill.py` | 结构与引用完整性门禁 |
| `scripts/validate_data.py` | 数据 schema 校验 |
| `scripts/check_ad_redlines.py` | 广告红线扫描 |
| `scripts/check_perishable_age.py` | 时效超期检查 |
| `scripts/build_assets.py` | 资产数据注入 |

---

## 八、使用建议

| 想做什么 | 看哪里 |
|---|---|
| 快速上手 | `README.md` |
| 了解完整能力 | `SKILL.md` |
| 查场景怎么走 | `workflows/_index.md` |
| 找工具 | 本文件第一节 |
