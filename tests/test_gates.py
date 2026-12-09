#!/usr/bin/env python3
"""
门禁自动化测试（纯标准库，零依赖）

用法:
  python3 tests/test_gates.py           # 运行全部用例
  python3 tests/test_gates.py --json

覆盖 11 组断言：
  A 遗留问题清零
  B 场景域联动
  C 知识模块元信息
  D 数据双源一致性
  E 合规文件完整性
  F 结构完整性
  G 模板必填区
  H 负例验证
  I 引用完整性
  J 资源索引与导出能力
  K 图片判读能力
"""

import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))

RESULTS = []


def case(cid, group, desc, ok, detail=""):
    RESULTS.append({"id": cid, "group": group, "desc": desc,
                    "ok": bool(ok), "detail": detail})


def read(rel):
    p = os.path.join(PKG, rel)
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def walk(rel=""):
    root = os.path.join(PKG, rel) if rel else PKG
    out = []
    for r, d, fs in os.walk(root):
        d[:] = [x for x in d
                if x not in (".git", "__pycache__", ".ruff_cache",
                             ".pytest_cache", ".mypy_cache")]
        for f in fs:
            if f == ".git" or f.endswith(".pyc"):
                continue
            out.append(os.path.relpath(os.path.join(r, f), PKG))
    return sorted(out)


# ── A 遗留问题清零 ──────────────────────────────────────────
def group_a():
    kn = [f for f in walk("references/knowledge") if f.endswith(".md")]
    blob = "\n".join(read(f) for f in kn)

    bad_ch = re.findall(r"京东|天猫|官方电商", blob)
    case("A-01", "A", "线上渠道表述清零", len(bad_ch) == 0, f"命中 {len(bad_ch)}")

    bad_profit = re.findall(r"升值潜力|可能翻倍|年升值|升值稳定|升值快", blob)
    case("A-02", "A", "收益预测表述清零", len(bad_profit) == 0, f"命中 {len(bad_profit)}")

    case("A-03", "A", "术语错误 Band/Liability 已修",
         "Liability" not in blob, "")

    bad_mix = re.findall(r"(?<![（(])\bhomogenized\b(?![）)])", blob)
    case("A-04", "A", "中英混杂已加中文（homogenized）",
         len(bad_mix) == 0, f"裸用 {len(bad_mix)}")

    # 价格类文件须带口径声明
    price_files = ["references/knowledge/04-brands.md",
                   "references/knowledge/06-storage-care.md",
                   "references/knowledge/11-buying-guide.md",
                   "references/knowledge/09-collection-investment.md"]
    missing = [f for f in price_files if "参考区间" not in read(f)]
    case("A-05", "A", "价格类文件含口径声明",
         len(missing) == 0, f"缺 {len(missing)}: {missing}")


# ── B workflow 联动 ────────────────────────────────────────
def group_b():
    cards = [f for f in walk("domains") if f.endswith(".md")]
    case("B-01", "B", "场景域卡片数量符合预期", len(cards) == 6, f"实际 {len(cards)}")

    with_load = [f for f in cards if "## 加载清单" in read(f)]
    case("B-02", "B", "全部域卡片含加载清单",
         len(with_load) == len(cards), f"{len(with_load)}/{len(cards)}")

    refs = 0
    for f in cards:
        refs += len(re.findall(r"references/|data/", read(f)))
    case("B-03", "B", "域卡片引用知识或数据 ≥12 处", refs >= 12, f"实际 {refs}")

    noload = [f for f in cards if "不加载" not in read(f)]
    case("B-04", "B", "全部域卡片含负向声明",
         len(noload) == 0, f"缺 {len(noload)}")


# ── C 知识模块元信息 ───────────────────────────────────────
def group_c():
    kn = [f for f in walk("references/knowledge") if f.endswith(".md")]
    with_meta = [f for f in kn if "> **归属**：知识层" in read(f)]
    case("C-01", "C", "全部知识模块含元信息",
         len(with_meta) == len(kn), f"{len(with_meta)}/{len(kn)}")

    with_basis = [f for f in kn if "基准日" in read(f)]
    case("C-02", "C", "全部知识模块含基准日",
         len(with_basis) == len(kn), f"{len(with_basis)}/{len(kn)}")

    with_level = [f for f in kn if "来源等级" in read(f)]
    case("C-03", "C", "全部知识模块含来源等级",
         len(with_level) == len(kn), f"{len(with_level)}/{len(kn)}")


# ── D 数据双源一致性 ───────────────────────────────────────
def group_d():
    data_dir = os.path.join(PKG, "data")
    if not os.path.isdir(data_dir):
        case("D-01", "D", "data/ 目录存在", False, "不存在")
        for i in range(2, 5):
            case(f"D-0{i}", "D", "数据双源一致性", False, "data/ 缺失")
        return

    jsons = [f for f in os.listdir(data_dir) if f.endswith(".json")]
    case("D-01", "D", "data/ 含 ≥6 个数据文件", len(jsons) >= 6, f"实际 {len(jsons)}")

    # flavor 双源
    fj = os.path.join(data_dir, "flavor-data.json")
    if os.path.isfile(fj):
        try:
            with open(fj, encoding="utf-8") as fh:
                d = json.load(fh)
            terms = [t["zh"] for c in d["categories"].values() for t in c["terms"]]
            md = read("templates/flavor-wheel.md")
            miss = [t for t in terms if t not in md]
            case("D-02", "D", "风味轮双源一致", len(miss) == 0, f"缺 {len(miss)}")
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as e:
            case("D-02", "D", "风味轮双源一致", False, str(e)[:40])
    else:
        case("D-02", "D", "风味轮数据文件存在", False, "缺 flavor-data.json")

    # 所有 json 可解析
    bad = []
    for j in jsons:
        try:
            with open(os.path.join(data_dir, j), encoding="utf-8") as fh:
                json.load(fh)
        except (OSError, json.JSONDecodeError):
            bad.append(j)
    case("D-03", "D", "全部数据文件 JSON 可解析", len(bad) == 0, f"坏 {bad}")

    # schema 存在
    has_schema = os.path.isfile(os.path.join(data_dir, "SCHEMA.md"))
    case("D-04", "D", "数据 schema 文档存在", has_schema, "")


# ── E 合规文件完整性 ───────────────────────────────────────
def group_e():
    legal = read("references/compliance/legal-boundaries.md")
    case("E-01", "E", "法规库含烟草专卖法",
         "烟草专卖法" in legal, "")
    case("E-02", "E", "法规库含网络销售禁止条款",
         "第四十条第二款" in legal, "")

    ad = read("references/compliance/advertising-redlines.md")
    case("E-03", "E", "广告红线含核心依据",
         "第六条" in ad and "禁止利用互联网发布烟草" in ad, "")

    gate = read("references/safety/risk-and-gate-policy.md")
    case("E-04", "E", "安全闸门含 R0-R3 分级",
         all(x in gate for x in ["R0", "R1", "R2", "R3"]), "")

    case("E-05", "E", "未成年人保护要求在法规库中",
         "未成年人" in legal, "")

    platform = read("references/compliance/platform-compliance.md")
    case("E-06", "E", "平台合规基线齐全",
         all(x in platform for x in ["SkillHub", "WorkBuddy",
                                     "发布后不可修改", "禁止上传二进制文件",
                                     "AI 生成内容", "单独同意"]), "")
    skill = read("SKILL.md")
    case("E-07", "E", "AI 输出标识与专业边界",
         all(x in skill for x in ["AI 整理属性", "不构成专业意见",
                                  "AI 整理：", "不套免责声明",
                                  "吸烟有害健康", "单独同意"])
         and "不构成医疗、法律或投资建议" in platform, "")


# ── F 结构完整性 ───────────────────────────────────────────
def group_f():
    must = ["SKILL.md", "README.md", "LICENSE.md", "_meta.json",
            "package.json", "domains/select-buy.md",
            "references/compliance/legal-boundaries.md",
            "references/compliance/platform-compliance.md",
            "references/safety/risk-and-gate-policy.md",
            "config/thresholds.yaml"]
    missing = [m for m in must if not os.path.isfile(os.path.join(PKG, m))]
    case("F-01", "F", "必需文件齐全", len(missing) == 0, f"缺 {missing}")

    files = walk()
    case("F-02", "F", "文件总数 ≤200", len(files) <= 200, f"实际 {len(files)}")

    case("F-03", "F", "无污染文件",
         not any(".DS_Store" in f or "__MACOSX" in f for f in files), "")

    case("F-04", "F", "无运行时产物文件",
         not any(f.endswith(".artifact.json") for f in files), "")

    fm = read("SKILL.md")
    fields = ["name:", "description:", "version:", "author:", "license:",
              "category:", "entry:", "examples_zh:", "examples_en:"]
    miss_f = [x for x in fields if x not in fm]
    case("F-05", "F", "frontmatter 字段齐全", len(miss_f) == 0, f"缺 {miss_f}")

    case("F-06", "F", "author 为 gandli", "gandli" in fm, "")
    case("F-07", "F", "许可为 Apache-2.0", "license: Apache-2.0" in fm, "")


# ── G 模板必填区 ───────────────────────────────────────────
def group_g():
    tpl = [f for f in walk("templates") if f.endswith(".md")]
    case("G-01", "G", "模板数量 ≥10", len(tpl) >= 10, f"实际 {len(tpl)}")

    dt = read("templates/diagnosis-tree.md")
    case("G-02", "G", "诊断卡含止损线",
         "止损线" in dt, "")

    rec = read("templates/recommendation-table.md")
    case("G-03", "G", "推荐表含反推荐区",
         "不建议" in rec, "")

    cp = read("templates/collection-path.md")
    case("G-04", "G", "收藏模板含风险披露",
         "风险披露" in cp, "")


# ── H 负例验证 ────────────────────────────────────────────
def group_h():
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "car", os.path.join(PKG, "scripts/check_ad_redlines.py"))
        assert spec is not None and spec.loader is not None
        car = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(car)

        sc = car.Scan()
        sc.scan_text("<t>", "立即购买这支雪茄，加微信下单")
        case("H-01", "H", "负例：购买引导必被检出", len(sc.hits) >= 1, f"{len(sc.hits)} 命中")

        sc2 = car.Scan()
        sc2.scan_text("<t>", "全网最低价，第一品牌")
        case("H-02", "H", "负例：绝对化用语必被检出", len(sc2.hits) >= 1, f"{len(sc2.hits)} 命中")

        sc3 = car.Scan()
        sc3.scan_text("<t>", "禁止使用购买链接，本稿无购物链接")
        case("H-03", "H", "正例：合规表述不误报", len(sc3.hits) == 0, f"{len(sc3.hits)} 命中")
    except (OSError, ValueError, KeyError, TypeError) as e:
        for i in (1, 2, 3):
            case(f"H-0{i}", "H", "负例验证", False, str(e)[:40])


# ── I 新层引用完整性 ───────────────────────────────────────
def group_i():
    cards = [f for f in walk("domains") if f.endswith(".md")]
    blob = "\n".join(read(f) for f in cards)

    case("I-01", "I", "域卡片引用知识或数据（非孤岛）",
         len(re.findall(r"references/|data/", blob)) >= 12,
         f"实际 {len(re.findall(r'references/|data/', blob))} 处")

    case("I-02", "I", "每个域卡片均引用知识或数据",
         all("references/" in read(f) or "data/" in read(f) for f in cards),
         f"{len([f for f in cards if 'references/' in read(f) or 'data/' in read(f)])}/{len(cards)}")

    skill = read("SKILL.md")
    case("I-03", "I", "SKILL.md 提及场景域卡片",
         "domains/" in skill, "")

    case("I-04", "I", "SKILL.md 为六域路由",
         all(k in skill for k in ["D1 选与买", "D2 养与救", "D3 品与配",
                                   "D4 认知", "D5 藏与值", "D6 经营"]), "")

    for name, key in [("I-05", "domains/select-buy.md"),
                      ("I-06", "domains/operator.md")]:
        case(name, "I", f"SKILL.md 索引 {key}",
             key in skill, "")

    case("I-07", "I", "SKILL.md 索引 4 个新模板",
         all(k in skill for k in ["brand-cards.md", "vitola-cards.md",
                                   "tasting-record-card.md", "diagnosis-tree.md"]), "")

    gate_scripts = ["scripts/validate_skill.py", "scripts/validate_data.py",
                    "scripts/check_ad_redlines.py", "scripts/check_perishable_age.py",
                    "tests/test_gates.py"]
    publish_wf = read(".github/workflows/publish.yml")
    case("I-08", "I", "发布前门禁齐全",
         all(os.path.isfile(os.path.join(PKG, s)) for s in gate_scripts)
         and all(s in publish_wf for s in gate_scripts), "")

    case("I-09", "I", "SKILL.md 无历史发布与回归引用",
         "release/" not in skill and "regression/" not in skill, "")


# ── J 资源索引与导出能力 ───────────────────────────────────
def group_j():
    import json as _j
    d = {}
    rp = os.path.join(PKG, "data/resources.json")
    if os.path.isfile(rp):
        try:
            with open(rp, encoding="utf-8") as fh:
                d = _j.load(fh)
            case("J-01", "J", "resources.json 已生成且 ≥50 条",
                 len(d.get("items", [])) >= 50, f"{len(d.get('items', []))} 条")
        except (OSError, _j.JSONDecodeError) as e:
            case("J-01", "J", "resources.json 可解析", False, str(e)[:40])
    else:
        case("J-01", "J", "resources.json 存在", False, "缺失")

    cards = [f for f in walk("domains") if f.endswith(".md")]
    case("J-02", "J", "场景域卡片 ≥6", len(cards) >= 6, f"{len(cards)}")

    ok_output = [f for f in cards if "## 输出" in read(f)]
    case("J-03", "J", "全部域卡片含输出约定",
         len(ok_output) == len(cards), f"{len(ok_output)}/{len(cards)}")

    wired = [f for f in cards if "data/" in read(f) or "references/" in read(f)]
    case("J-04", "J", "域卡片有事实来源（≥4 个）",
         len(wired) >= 4, f"{len(wired)}/{len(cards)}")

    case("J-05", "J", "资源索引含说明",
         bool(d.get("note")), "")

    import subprocess
    try:
        r = subprocess.run([sys.executable, os.path.join(PKG, "scripts/build_index.py"), "--check"],
                           capture_output=True, text=True, cwd=PKG, check=False)
        case("J-06", "J", "资源索引无漂移", r.returncode == 0, f"rc={r.returncode}")
    except (OSError, subprocess.SubprocessError) as e:
        case("J-06", "J", "资源索引无漂移", False, str(e)[:40])

    # 版本一致性（含 README）
    vers = []
    for f, pat in [("SKILL.md", r"version:\s*([\d.]+)"),
                   ("_meta.json", r'"version":\s*"([\d.]+)"'),
                   ("package.json", r'"version":\s*"([\d.]+)"'),
                   ("data/resources.json", r'"version":"([\d.]+)"'),
                   ("assets/readme/hero.svg", r"v([\d.]+)")]:
        m = re.search(pat, read(f))
        vers.append(m.group(1) if m else None)
    case("J-07", "J", "发布版本号一致",
         len(set(vers)) == 1 and vers[0], str(vers))

    case("J-08", "J", "README 版本与包版本一致",
         (vers[0] or "x") in read("README.md"), "")


def group_k():
    taste = read("domains/taste-pair.md")
    select = read("domains/select-buy.md")
    skill = read("SKILL.md")
    card = read("templates/visual-observation.md")
    registry = read("references/p3-registry.md")

    case("K-01", "K", "D3 含图片输入分支",
         "## 图片输入分支" in taste and "可见事实" in taste
         and "不保存" in taste, "")
    case("K-02", "K", "图片观察卡字段齐全",
         all(k in card for k in ["来源", "可见事实", "不确定项",
                                 "建议补图", "路由"]) and "担保" not in card, "")
    case("K-03", "K", "入口声明图片路由与边界",
         "图片" in skill and "不凭照片担保真伪" in skill, "")
    case("K-04", "K", "图像登记项指向现役流程",
         "m3-01" not in registry and "domains/taste-pair.md" in registry, "")
    case("K-05", "K", "直接事实查询使用最小答案",
         "直接事实" in skill and "最小精确短语" in skill, "")
    case("K-06", "K", "入门购买回答去 AI 味",
         all(x in skill for x in ["像懂行的朋友", "不要先解释方法论",
                                  "合规提示只写必要的一句"])
         and "入门购买快速回答" in select, "")


def main():
    group_a(); group_b(); group_c(); group_d()
    group_e(); group_f(); group_g(); group_h()
    group_i(); group_j(); group_k()

    passed = sum(1 for r in RESULTS if r["ok"])
    total = len(RESULTS)

    if "--json" in sys.argv:
        print(json.dumps({"total": total, "passed": passed,
                          "results": RESULTS}, ensure_ascii=False, indent=2))
    else:
        print("=" * 62)
        print(f"门禁自动化测试: {passed}/{total} 通过")
        print("=" * 62)
        cur = None
        for r in RESULTS:
            if r["group"] != cur:
                cur = r["group"]
                print(f"\n── {cur} 组 ──")
            icon = "✅" if r["ok"] else "❌"
            extra = f"  ({r['detail']})" if r["detail"] else ""
            print(f"  {icon} [{r['id']}] {r['desc']}{extra}")
        print("\n" + "=" * 62)
        print(f"结果: {'全部通过' if passed == total else f'{total - passed} 条未通过'}")

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
