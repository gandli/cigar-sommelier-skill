# 数据文件 Schema 规范

> 版本 v1.0 ｜ 基准日 2026-10-19
> 用途：定义 `data/` 下全部数据文件的**字段类型约束**与**校验规则**
> 校验器：`scripts/validate_data.py`

---

## 1. 通用约定

| 项 | 约定 |
|---|---|
| 编码 | UTF-8 |
| 格式 | JSON（不带注释） |
| 必填元字段 | 每个文件顶层须含 `version`、`basisDate`、`source`、`mirror` |
| 命名 | 小写短横线，与对应 md 同名 |
| 权威性 | JSON 为程序读取源；md 为人读源；**两者须一致** |

### 1.1 顶层元字段

| 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `version` | string | 语义化版本，必填 | 数据版本 |
| `basisDate` | string | `YYYY-MM-DD`，必填 | 基准日 |
| `source` | string | 必填 | 对应 md 路径 |
| `mirror` | string | 必填 | 人读镜像路径 |
| `items` | array/object | 必填 | 数据主体 |

---

## 2. 各文件字段约束

### 2.1 `flavor-data.json`

**层级**：`categories` → 类别 → `terms` → 词条

| 字段 | 类型 | 约束 |
|---|---|---|
| `categories` | object | key 为英文类别名，必填 |
| `categories.*.label` | string | 中文类别名，非空 |
| `categories.*.terms` | array | 长度 ≥1 |
| `terms[].zh` | string | 中文词，非空，唯一 |
| `terms[].en` | string | 英文词，非空 |
| `terms[].note` | string | 说明，可空 |
| `scaleDefinition` | object | 刻度定义，key 为维度名 |
| `scaleDefinition.*.levels` | object | 档位 → 标签，长度 ≥3 |
| `scaleDefinition.*.anchors` | object | 锚点，与 levels 同键 |

**校验规则**：
- R-FW-1：`terms[].zh` 全局唯一
- R-FW-2：每个类别 `terms` ≥1
- R-FW-3：`scaleDefinition` 每维度 `levels` 与 `anchors` 键集一致
- R-FW-4：全部 `zh` 须出现在 `templates/flavor-wheel.md`（双源一致）

### 2.2 `brands.json`

| 字段 | 类型 | 约束 |
|---|---|---|
| `items` | array | 长度 ≥28 |
| `items[].id` | string | 英文 slug，唯一 |
| `items[].name` | string | 品牌名，非空 |
| `items[].origin` | string | 产地，非空 |
| `items[].tier` | enum | `cuban` / `new-world` / `china` |
| `items[].style` | string | 风格定位 |
| `items[].series` | array[string] | 代表系列，可空数组 |
| `items[].priceBand` | string | 参考区间文本，**须含"参考"字样** |
| `items[].sourceLevel` | enum | `S` / `A` / `B` |

**校验规则**：
- R-BR-1：`id` 唯一
- R-BR-2：`tier` 取值合法
- R-BR-3：`priceBand` 不得含收益类词（升值/翻倍/收益率）
- R-BR-4：品牌数 ≥28

### 2.3 `vitolas.json`

| 字段 | 类型 | 约束 |
|---|---|---|
| `items` | array | 长度 ≥12 |
| `items[].id` | string | slug，唯一 |
| `items[].name` | string | 型号名，非空 |
| `items[].type` | enum | `parejo` / `figurado` |
| `items[].lengthIn` | number | > 0 |
| `items[].ringMin` | integer | 20-80 |
| `items[].ringMax` | integer | ≥ ringMin |
| `items[].smokeMinutes` | integer | > 0 |
| `items[].suitableFor` | array[string] | 适用场景 |

**校验规则**：
- R-VT-1：`id` 唯一
- R-VT-2：`ringMax` ≥ `ringMin`
- R-VT-3：`ringMin`/`ringMax` 在 20-80 区间
- R-VT-4：与 `config/thresholds.yaml` 的 `sizes` 段一致

### 2.4 `thresholds.json`

| 字段 | 类型 | 约束 |
|---|---|---|
| `temperature` | object | 含 `range_ideal`(array[2])、`center`、`danger_high` 等 |
| `humidity` | object | 同上 |
| `aging.stages` | array | 每项含 `period`、`change`、`advice` |
| `recovery.steps` | array | 每项含 `week`、`target_humidity` |

**校验规则**：
- R-TH-1：`range_ideal` 长度为 2 且 min < max
- R-TH-2：湿度 `danger_high` > `range_ideal[1]`
- R-TH-3：与 `config/thresholds.yaml` 数值一致（双源）

### 2.5 `diagnosis-tree.json`

| 字段 | 类型 | 约束 |
|---|---|---|
| `items` | array | 长度 ≥6 |
| `items[].id` | string | slug，唯一 |
| `items[].symptom` | string | 现象 |
| `items[].criteria` | array[string] | 判据，≥1 |
| `items[].causes` | array | 按概率排序，≥1 |
| `items[].causes[].cause` | string | 原因 |
| `items[].causes[].rank` | integer | 从 1 递增 |
| `items[].fixSteps` | array[string] | 修正步骤，≥1 |
| `items[].stopLoss` | string | **止损线，非空** |

**校验规则**：
- R-DX-1：`id` 唯一
- R-DX-2：`causes` 按 `rank` 升序
- R-DX-3：`stopLoss` 非空

### 2.6 `pairing-matrix.json`

| 字段 | 类型 | 约束 |
|---|---|---|
| `intensityLevels` | array[string] | 强度档位，长度 ≥4 |
| `items` | array | 搭配项 |
| `items[].cigarIntensity` | enum | 须在 `intensityLevels` 内 |
| `items[].pairing` | string | 搭配对象 |
| `items[].type` | enum | `drink` / `food` |
| `items[].verdict` | enum | `recommend` / `not-recommend` |
| `items[].reason` | string | 理由，非空 |

**校验规则**：
- R-PM-1：`cigarIntensity` 取值合法
- R-PM-2：`verdict=not-recommend` 时 `reason` 非空
- R-PM-3：每个强度档至少 1 条 `recommend`

---

## 3. 跨文件通用校验

| 编号 | 规则 |
|---|---|
| R-X-1 | 全部 JSON 可解析 |
| R-X-2 | 全部文件含 4 个元字段 |
| R-X-3 | `basisDate` 均为 2026-10-19（或标注超期） |
| R-X-4 | `source` / `mirror` 指向的文件真实存在 |
| R-X-5 | 无收益类词（升值/翻倍/收益率/保本） |
| R-X-6 | 无绝对化用语（最佳/第一/独家/全网最低） |

---

## 4. 维护要求

| 项 | 规则 |
|---|---|
| 新增数据文件 | 须先在本 schema 登记字段约束 |
| 修改结构 | 须同步更新本文件与校验器 |
| 复核周期 | 每季度（与基准日同步） |
| 校验时机 | 每次发版前 + CI 定时 |
