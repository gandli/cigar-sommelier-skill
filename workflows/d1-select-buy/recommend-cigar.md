# D1 选茄推荐（决策树）

> 域：D1 选与买 ｜ 版本 v1.0 ｜ 关键词：推荐、选什么、买什么、预算、新手入门

---

## 1. 工作流程

## 加载清单

> 本 workflow 执行时按下表加载；支撑层不可直连，须经本清单声明。

| 类型 | 文件 | 用途 |
|---|---|---|
| 提示词 | `prompts/d1-select-buy.md` | 本域输出约束与正反例 |
| 提示词 | `prompts/_shared-constraints.md` | 公共红线与风格约束 |
| 知识模块 | `references/knowledge/01-fundamentals.md` | — |
| 知识模块 | `references/knowledge/04-brands.md` | — |
| 知识模块 | `references/knowledge/11-buying-guide.md` | — |
| 方法论 | `references/methods/m0-03-selection-pregate.md` | — |
| 方法论 | `references/methods/m1-05-anti-recommendation.md` | — |
| 方法论 | `references/methods/m1-03-price-scope.md` | — |
| 配置 | `config/thresholds.yaml` | — |
| 模板 | `templates/recommendation-table.md` | — |

| 知识模块 | `references/knowledge/13-misconceptions.md` | 选茄误区纠偏 |
| 知识模块 | `references/knowledge/02-regions.md` | 产区风格对照 |

**不加载**：
- references/knowledge/09-collection-investment.md（收藏场景才加载）

---

```
① 过安全闸门 → ② 选茄前置三问（methods/m0-03）→ ③ 强度与场景映射
→ ④ 生成推荐 + 反推荐（methods/m1-05）→ ⑤ 挂时效与渠道提示 → ⑥ 输出
```

## 2. 前置采集（≤1 个追问）

若用户未说明，按优先级追问**一个**最关键的问题：

| 优先 | 采集项 |
|---|---|
| 1 | 经验水平（抽过吗） |
| 2 | 口味偏好（淡/中/浓） |
| 3 | 场景与预算带 |

**纪律**：只问 1 个；其余用合理假设并在输出中标注。

## 3. 强度映射

| 经验 | 建议强度 | 尺寸起点 | 时长 |
|---|---|---|---|
| 首次 | 清淡至中等 | Corona，环径 42-44 | 30-45 分钟 |
| 数次 | 中等 | Robusto，环径 50 | 45 分钟 |
| 常抽 | 中等至浓郁 | Toro / Churchill | 55-75 分钟 |
| 资深 | 按口味 | 不设限 | — |

## 4. 口味方向映射

| 用户偏好 | 方向 | 参考产区/风格 |
|---|---|---|
| 温和奶油、顺滑 | 清淡 | 多米尼加、浅色茄衣 |
| 平衡优雅、经典 | 中等 | 古巴经典风格 |
| 浓郁厚重 | 中至浓 | 尼加拉瓜、古巴浓郁款 |
| 香料胡椒 | 中至浓 | 尼加拉瓜 |
| 甜感 | 中 | 马杜罗茄衣 |
| 短时品吸 | — | Petit Corona / Robusto |

## 5. 输出模板

见 `templates/recommendation-table.md`，必含：

| 区 | 内容 |
|---|---|
| 结论前置 | 1-2 句核心建议 |
| 推荐清单 | 3-5 个方向，每个含型号、参考区间、理由 |
| **反推荐** | 不建议的选择 + 原因 |
| 追问项 | ≤1 个 |
| 时效标注 | 参考区间 + 基准日 + 需自行核验 |
| 渠道提示 | 只提持证渠道 |

## 6. 合规必挂

| 项 | 触发 |
|---|---|
| 健康提示 | 首次对话必挂 |
| 未成年人提示 | 涉新手必挂 |
| 时效标注 | **必挂**（涉价格） |
| 渠道提示 | **必挂**（涉购买） |

## 7. 禁止

| 禁止 |
|---|
| 推荐网络购买渠道 |
| 给单一确定价格 |
| 承诺"这个价能买到" |
| 只给推荐不给反推荐 |
