#!/usr/bin/env python3
"""
包级门禁校验器（纯标准库，零依赖）

用法:
  python3 scripts/validate_skill.py              # 全量校验
  python3 scripts/validate_skill.py --json       # JSON 输出

检查项:
  1  结构完整性（必需目录与文件）
  2  frontmatter 字段齐全且可解析
  3  版本号三处一致（SKILL.md / _meta.json / package.json）
  4  author 为 gandli
  5  文件总数 ≤200（SkillHub 上限）
  6  污染文件（.DS_Store / __MACOSX）
  7  绝对路径与用户名泄露
  8  交叉引用真实存在
  9  能力边界声明存在
  10 广告红线声明存在
  11 合规文件齐全
  12 数值配置存在且可解析
"""

import argparse
import json
import os
import re
import sys

PKG_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_DIRS = [
    "references/knowledge", "references/methods", "references/compliance",
    "references/safety", "templates", "domains", "config", "scripts",
    "tests", "data",
]
REQUIRED_FILES = [
    "SKILL.md", "README.md", "LICENSE.md", "_meta.json", "package.json",
    "references/authoritative-source-map.md",
    "references/data-sources-p0.md",
    "references/compliance/legal-boundaries.md",
    "references/compliance/advertising-redlines.md",
    "references/compliance/commercial-data-boundaries.md",
    "references/compliance/platform-compliance.md",
    "references/safety/risk-and-gate-policy.md",
    "config/thresholds.yaml",
]
FM_FIELDS = ["name", "description", "version", "author", "license", "category",
            "entry", "examples_zh", "examples_en"]

AUTHOR = "gandli"
MAX_FILES = 200
PACKAGE_BASIS_DATE = "2026-10-19"


class Result:
    def __init__(self):
        self.items = []

    def add(self, level, code, msg):
        self.items.append({"level": level, "code": code, "message": msg})

    def count(self, level):
        return sum(1 for i in self.items if i["level"] == level)

    @property
    def ok(self):
        return self.count("error") == 0


def read(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def parse_frontmatter(text):
    if not text or not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    lines = text[3:end].split("\n")
    fm = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            items = []
            j = i + 1
            while j < len(lines) and lines[j].startswith(" "):
                item = lines[j].strip()
                if item.startswith("- "):
                    items.append(item[2:].strip())
                j += 1
            if not v and items:
                fm[k] = " | ".join(items)
                i = j
                continue
            fm[k] = v
        i += 1
    return fm


def walk_files():
    out = []
    for root, dirs, files in os.walk(PKG_ROOT):
        dirs[:] = [d for d in dirs
                   if d not in (".git", "__pycache__", ".ruff_cache",
                               ".pytest_cache", ".mypy_cache")]
        for f in files:
            if f == ".git" or f.endswith(".pyc"):
                continue
            out.append(os.path.relpath(os.path.join(root, f), PKG_ROOT))
    return sorted(out)


def check_structure(r):
    for d in REQUIRED_DIRS:
        if not os.path.isdir(os.path.join(PKG_ROOT, d)):
            r.add("error", "S-01", f"缺少必需目录: {d}")
    for f in REQUIRED_FILES:
        if not os.path.isfile(os.path.join(PKG_ROOT, f)):
            r.add("error", "S-02", f"缺少必需文件: {f}")


def check_frontmatter(r):
    text = read(os.path.join(PKG_ROOT, "SKILL.md"))
    if text is None:
        r.add("error", "F-01", "SKILL.md 不可读")
        return {}
    fm = parse_frontmatter(text)
    if not fm:
        r.add("error", "F-02", "SKILL.md frontmatter 无法解析")
        return {}
    for k in FM_FIELDS:
        if k not in fm or not fm[k]:
            r.add("error", "F-03", f"frontmatter 缺字段: {k}")
    return fm


def check_version(r, fm):
    v_skill = fm.get("version", "")
    for path, key in [("_meta.json", "version"), ("package.json", "version")]:
        txt = read(os.path.join(PKG_ROOT, path))
        if txt is None:
            r.add("error", "V-01", f"{path} 不可读")
            continue
        try:
            data = json.loads(txt)
        except json.JSONDecodeError:
            r.add("error", "V-02", f"{path} JSON 解析失败")
            continue
        if data.get(key) != v_skill:
            r.add("error", "V-03", f"{path} 版本({data.get(key)}) 与 SKILL.md({v_skill}) 不一致")


def check_author(r, fm):
    if fm.get("author") != AUTHOR:
        r.add("error", "A-01", "author 应为「{}」，实际为「{}」".format(AUTHOR, fm.get("author", "")))


def check_file_count(r, files):
    if len(files) > MAX_FILES:
        r.add("error", "C-01", f"文件总数 {len(files)} 超过上限 {MAX_FILES}")


def check_pollution(r, files):
    for f in files:
        base = os.path.basename(f)
        if base == ".DS_Store" or "__MACOSX" in f:
            r.add("error", "P-01", f"污染文件: {f}")


def _abs_prefixes():
    """以拼接方式构造前缀，避免本文件自身被扫描命中。"""
    parts = [("", "Users", ""), ("", "home", ""), ("", "Applications", "")]
    out = []
    for a, b, c in parts:
        out.append("/" + b + "/")
    return out


def check_paths(r, files):
    self_rel = "scripts/validate_skill.py"
    prefixes = _abs_prefixes()
    win_pat = re.compile(r"[A-Z]:\\\\")
    for f in files:
        if f == self_rel:
            continue
        if not f.endswith((".md", ".json", ".yaml", ".yml", ".py")):
            continue
        txt = read(os.path.join(PKG_ROOT, f))
        if txt is None:
            continue
        hit = None
        for p in prefixes:
            if p in txt:
                hit = p
                break
        if hit is None:
            m = win_pat.search(txt)
            if m:
                hit = m.group()
        if hit:
            r.add("error", "P-02", f"绝对路径泄露: {f} ({hit})")


def check_cross_refs(r, files):
    text_files = [f for f in files if f.endswith(".md")]
    pat = re.compile(r"`((?:references|domains|templates|config|scripts|tests|data)/[A-Za-z0-9_\-./]+\.(?:md|json|yaml|py|html|yml))`")
    known = set(files)
    for f in text_files:
        txt = read(os.path.join(PKG_ROOT, f))
        if txt is None:
            continue
        for m in pat.finditer(txt):
            ref = m.group(1)
            if ref not in known and not any(k.startswith(ref) for k in known):
                r.add("warn", "X-01", f"交叉引用不存在: {f} -> {ref}")


def check_boundary(r):
    txt = read(os.path.join(PKG_ROOT, "SKILL.md")) or ""
    if "何时不用" not in txt and "不适用" not in txt:
        r.add("error", "B-01", "SKILL.md 缺少能力边界声明")


def check_ad_redlines(r):
    txt = read(os.path.join(PKG_ROOT, "references/compliance/advertising-redlines.md")) or ""
    for kw in ["互联网广告管理办法", "禁止利用互联网发布烟草", "发布前合规提示"]:
        if kw not in txt:
            r.add("error", "AD-01", f"广告红线文件缺少关键内容: {kw}")


def check_compliance(r):
    legal = read(os.path.join(PKG_ROOT, "references/compliance/legal-boundaries.md")) or ""
    for kw in ["烟草专卖法", "第四十条第二款", "未成年人"]:
        if kw not in legal:
            r.add("error", "CP-01", f"法规文件缺少关键内容: {kw}")
    gate = read(os.path.join(PKG_ROOT, "references/safety/risk-and-gate-policy.md")) or ""
    for kw in ["R0", "R1", "R2", "R3"]:
        if kw not in gate:
            r.add("error", "CP-02", f"安全闸门缺少分级: {kw}")


def check_config(r):
    txt = read(os.path.join(PKG_ROOT, "config/thresholds.yaml"))
    if txt is None:
        r.add("error", "CF-01", "config/thresholds.yaml 不可读")
        return
    for kw in ["temperature", "humidity", "range_ideal", "basis_date"]:
        if kw not in txt:
            r.add("error", "CF-02", f"配置缺少字段: {kw}")
    if PACKAGE_BASIS_DATE not in txt:
        r.add("warn", "CF-03", f"配置基准日非当前基准日 {PACKAGE_BASIS_DATE}")


def check_methods(r, files):
    methods = [f for f in files if f.startswith("references/methods/") and f.endswith(".md")]
    if len(methods) < 3:
        r.add("error", "M-01", f"方法论文件数 {len(methods)} 少于预期 3")
    pat = re.compile(r"^references/methods/m[0-3]-\d{2}-[a-z0-9\-]+\.md$")
    for m in methods:
        if not pat.match(m):
            r.add("warn", "M-02", f"方法论命名不符规范: {m}")


def check_domain_wiring(r, files):
    """引用完整性：六个场景域卡片须存在且带加载与不加载约束。"""
    cards = [f for f in files if f.startswith("domains/") and f.endswith(".md")]
    if len(cards) != 6:
        r.add("error", "W-01", f"场景域卡片数 {len(cards)}，应为 6")
    for rel in cards:
        txt = read(os.path.join(PKG_ROOT, rel)) or ""
        if "## 加载清单" not in txt:
            r.add("error", "W-02", f"场景域卡片缺加载清单: {rel}")
        if "不加载" not in txt:
            r.add("error", "W-03", f"场景域卡片缺不加载声明: {rel}")


def check_resource_index(r, files):
    """引用完整性：核心资源须被 SKILL.md 索引。"""
    skill = read("SKILL.md") or ""
    key_res = [
        "domains/select-buy.md", "domains/operator.md",
        "templates/brand-cards.md", "templates/vitola-cards.md",
        "templates/tasting-record-card.md", "templates/diagnosis-tree.md",
        "data/resources.json",
    ]
    miss = [k for k in key_res if k not in skill]
    if miss:
        r.add("warn", "W-04", f"SKILL.md 未索引: {', '.join(miss)}")

    if "domains/" not in skill or "data/" not in skill:
        r.add("warn", "W-05", "SKILL.md 未说明域卡片与结构化数据入口")


def check_index_export(r, files):
    """资源索引须可解析且覆盖足够条目。"""
    txt = read(os.path.join(PKG_ROOT, "data", "resources.json")) or ""
    try:
        data = json.loads(txt)
    except json.JSONDecodeError as exc:
        r.add("error", "W-06", f"资源索引不可解析: {exc}")
        return
    if len(data.get("items", [])) < 50:
        r.add("error", "W-06", f"资源索引条目 {len(data.get('items', []))} 少于 50")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    r = Result()
    files = walk_files()
    check_structure(r)
    fm = check_frontmatter(r)
    check_version(r, fm)
    check_author(r, fm)
    check_file_count(r, files)
    check_pollution(r, files)
    check_paths(r, files)
    check_cross_refs(r, files)
    check_boundary(r)
    check_ad_redlines(r)
    check_compliance(r)
    check_config(r)
    check_methods(r, files)
    check_domain_wiring(r, files)
    check_resource_index(r, files)
    check_index_export(r, files)

    out = {
        "package": "cigar-sommelier",
        "version": fm.get("version", ""),
        "file_count": len(files),
        "errors": r.count("error"),
        "warnings": r.count("warn"),
        "passed": r.ok,
        "items": r.items,
    }

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("=" * 56)
        print(f'包级门禁校验: cigar-sommelier v{out["version"]}')
        print(f"文件总数: {out['file_count']} / {MAX_FILES}")
        print("=" * 56)
        if not r.items:
            print("✅ 全部检查通过")
        for it in r.items:
            icon = "❌" if it["level"] == "error" else "⚠️ "
            print("{} [{}] {}".format(icon, it["code"], it["message"]))
        print("-" * 56)
        print(f'error: {out["errors"]}  warn: {out["warnings"]}')
        print("结果: %s" % ("通过" if r.ok else "未通过"))

    return 0 if r.ok else 1


if __name__ == "__main__":
    sys.exit(main())
