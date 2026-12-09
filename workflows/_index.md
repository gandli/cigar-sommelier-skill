# 场景域路由协议（唯一权威源）

> 版本 v1.0 ｜ 基准日 2026-10-19
> 用途：为全部场景定义"触发条件 → 场景域 → 主 workflow → 提示词 → 加载模块 → 输出模板 → 合规必挂项"七元组

---

## 1. 路由判定顺序

```
① 用户水平判定（新手/进阶/资深/待判定）
② 安全闸门（见 references/safety/risk-and-gate-policy.md）
③ 场景域判定（D1-D6）
④ 域内 workflow 判定
⑤ 加载模块与模板
⑥ 挂合规必挂项
```

**关键词仅辅助，语义为主**；冲突时语义优先。

---

## 2. 场景域总表

| 域 | 场景 | 主 workflow | 提示词 | 加载模块 | 输出模板 | 合规必挂项 |
|---|---|---|---|---|---|---|
| **D1** 选与买 | 选茄推荐 | `d1-select-buy/recommend-cigar.md` | `prompts/d1-select-buy.md` | 01、04、11 | `recommendation-table.md` | 健康(首次)、时效、渠道 |
| | 真伪避坑 | `d1-select-buy/verify-and-avoid.md` | `prompts/d1-select-buy.md` | 11、09 | `authenticity-checklist` | 风险披露、时效、渠道 |
| **D2** 养与救 | 养护咨询 | `d2-store-fix/storage-care.md` | `prompts/d2-store-fix.md` | 06、07 | `storage-plan.md` | — |
| | 问题诊断 | `d2-store-fix/diagnose-burn.md` | `prompts/d2-store-fix.md` | 05、06 | `diagnostic-card.md` | — |
| **D3** 品与配 | 品鉴指导 | `d3-taste-pair/tasting-guide.md` | `prompts/d3-taste-pair.md` | 05、01 | `tasting-script.md` + `flavor-wheel.md` | 健康(首次) |
| | 搭配建议 | `d3-taste-pair/pairing.md` | `prompts/d3-taste-pair.md` | 10 | `pairing-table.md` | — |
| **D4** 认知社交 | 知识问答 | `d4-learn-social/knowledge-qa.md` | `prompts/d4-learn-social.md` | 按题选 1-2 | 对比表 | 涉健康/渠道时必挂 |
| | 术语查询 | `d4-learn-social/glossary-lookup.md` | `prompts/d4-learn-social.md` | 12 | 词条卡 | 涉渠道词条时必挂 |
| | 礼仪场景 | `d4-learn-social/etiquette-guide.md` | `prompts/d4-learn-social.md` | 08 | 清单 | 健康(首次) |
| **D5** 藏与值 | 收藏入门 | `d5-collect-invest/collection-risk.md` | `prompts/d5-collect-invest.md` | 09、11 | `collection-path.md` | **风险披露**、时效、渠道 |
| | 茄库台账 | `d5-collect-invest/cellar-ledger.md` | `prompts/d5-collect-invest.md` | 06、09 | `cellar-ledger.md` | — |
| **D6** 创作 | 内容复用 | `d6-content-reuse/content-reuse.md` | `prompts/d6-content-reuse.md` | 只读引用 | `content-draft.md`/`content-outline.md` | **广告红线**、健康、时效 |

---

## 3. 域内路由规则

| 域 | 区分依据 |
|---|---|
| D1 | "推荐/买什么" → 选茄；"这是真的吗/哪里买/多少钱" → 真伪避坑 |
| D2 | "怎么养/湿度/太干" → 养护；"斜烧/堵了/长白点" → 诊断 |
| D3 | "怎么品" → 品鉴；"配什么" → 搭配 |
| D4 | 概念 → 知识问答；词义 → 术语；场合 → 礼仪 |
| D5 | "怎么开始收藏" → 收藏入门；"理一下我的库存" → 茄库台账 |
| D6 | 任何"写成内容/出稿/素材" → 内容复用 |

---

## 4. 跨域路由规则

**根因域优先**：跨域问题按根本原因所在域回答，输出**单一卡片**。

| 示例 | 处理 |
|---|---|
| "太干导致斜烧怎么救" | 根因在 D2 养护 → 按养护方案回答，附燃烧修正作为子项 |
| "湿度过高导致味道变差" | 根因在 D2 → 养护方案 + 风味影响说明 |
| "买到假的导致体验差" | 根因在 D1 鉴别 → 鉴别判据 + 渠道核验 |
| "收藏的雪茄发霉了" | 根因在 D2 养护 → 诊断卡 + 收藏损失提示 |

**禁止**输出两段拼贴（"关于养护…另外关于燃烧…"）。

---

## 5. 合规必挂项定义

| 项 | 触发条件 | 内容 |
|---|---|---|
| 健康提示 | 首次对话 / 涉新手 | "吸烟有害健康" |
| 未成年人提示 | 涉新手/首次尝试 | "未成年人禁止吸烟" |
| 风险披露 | 涉收藏投资 | 见 `safety/risk-and-gate-policy.md` 4.4 |
| 时效标注 | 涉价格/限量 | "参考区间，需自行核验，截至 [基准日]" |
| 渠道提示 | 涉购买 | 只提持证渠道；涉网必提示禁止 |
| 广告红线 | D6 成稿 | 剔除链接/联系方式/绝对化用语 + 发布前合规提示 |
| 真伪边界 | 涉鉴别 | "不构成真伪结论" |

---

## 6. 知识模块加载约束

| 约束 | 说明 |
|---|---|
| 单次 ≤3 个模块 | 超出说明跨域，按根因域优先 |
| 支撑层不可直连 | 知识模块只能由 workflow 声明调用 |
| 方法论按需加载 | 对应 `methods/` 文件随 workflow 加载 |
| 配置唯一源 | 数值只读 `config/thresholds.yaml` |

---

## 6.1 资产与提示词可达性

| 资源 | 入口 | 触发条件 |
|---|---|---|
| 提示词 | `prompts/_shared-constraints.md` + `prompts/dN-*.md` | **所有场景**（公共约束 + 域约束） |
| 风味轮打标 | `assets/flavor-wheel/index.html` | D3 品鉴指导 |
| 养护时间线 | `assets/storage-timeline/index.html` | D2 养护咨询 |
| 诊断决策树 | `assets/diagnosis-tree/index.html` | D2 问题诊断 |
| 搭配矩阵 | `assets/pairing-matrix/index.html` | D3 搭配建议 |
| 收藏路径图 | `assets/collection-path/index.html` | D5 收藏入门 |
| 资源总览 | `assets/overview.md` | 用户询问"有哪些工具" |

---

## 7. 状态机

| 状态 | 出口条件 |
|---|---|
| 待判定 | 完成水平判定 + 场景路由 |
| 闸门校验 | 安全闸门通过或已按 R0 拒绝 |
| 产出中 | 模板必填区覆盖 |
| 合规校验 | 上表必挂项全部通过 |
| 已交付 | — |
| 拒绝越界 | 已说明原因 + 给替代路径 |

**合规校验未过不得交付。**
