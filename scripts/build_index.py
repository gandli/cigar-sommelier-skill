#!/usr/bin/env python3
"""资源索引生成器。扫描包内可引用文件，重建 data/resources.json。纯标准库。"""

import argparse
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(PKG, "data", "resources.json")
BASIS_DATE = "2026-10-19"

MAP = [
    ("domains/", "场景域", "选买养护品鉴经营的路由与输出约束"),
    ("references/knowledge/", "知识模块", "雪茄知识事实来源"),
    ("references/methods/", "方法论", "可复核的判断方法"),
    ("references/compliance/", "合规护栏", "法规与发布前红线"),
    ("references/safety/", "安全闸门", "风险分级与处置约束"),
    ("templates/", "输出模板", "结构化交付模板"),
    ("data/", "结构化数据", "可机读的权威数据"),
    ("config/", "配置", "数值与阈值单一来源"),
    ("scripts/", "校验脚本", "本地门禁工具"),
    ("tests/", "测试", "门禁自动化用例"),
    (".github/", "自动化", "持续校验与发布流水线"),
]


def version():
    """Read the published version from SKILL.md, the single source of truth."""
    try:
        with open(os.path.join(PKG, "SKILL.md"), encoding="utf-8") as f:
            for line in f:
                if line.startswith("version:"):
                    return line.split(":", 1)[1].strip().strip('"').strip("'")
    except OSError as exc:
        raise ValueError("SKILL.md 不可读") from exc
    raise ValueError("SKILL.md 缺少 version 字段")


def describe(rel):
    for prefix, layer, purpose in MAP:
        if rel.startswith(prefix):
            return layer, purpose
    if rel == "SKILL.md":
        return "技能入口", "路由、红线与按需读取索引"
    if rel == "README.md":
        return "说明文档", "能力、边界与维护方式"
    if rel in ("LICENSE", "LICENSE.md"):
        return "许可", "使用许可声明"
    if rel == "_meta.json":
        return "元数据", "包元数据"
    if rel == "package.json":
        return "元数据", "包版本与脚本"
    if rel == "_icon.png":
        return "图标", "技能图标"
    return "其他资源", "包内可引用文件"


def collect():
    out = []
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs
                   if d not in (".git", "__pycache__", ".ruff_cache",
                               ".pytest_cache", ".mypy_cache")]
        for name in sorted(files):
            rel = os.path.relpath(os.path.join(root, name), PKG).replace(os.sep, "/")
            if name == ".git" or rel.endswith((".pyc", ".artifact.json")):
                continue
            layer, purpose = describe(rel)
            out.append({"path": rel, "layer": layer, "purpose": purpose})
    return sorted(out, key=lambda x: x["path"])


def build():
    return {
        "version": version(),
        "basisDate": BASIS_DATE,
        "source": "SKILL.md",
        "mirror": "README.md",
        "note": "资源登记表：列出包内全部可引用资源与其入口，供检索与索引校验使用。",
        "items": collect(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    want = build()
    if args.check:
        try:
            with open(INDEX, encoding="utf-8") as f:
                got = json.load(f)
        except (OSError, ValueError, TypeError) as exc:
            print(f"资源索引不可读: {exc}")
            return 1
        if got != want:
            print(f"资源索引漂移: 期望 {len(want['items'])} 条，实际 {len(got.get('items', []))} 条")
            return 1
        print(f"资源索引一致: {len(want['items'])} 条")
        return 0
    try:
        with open(INDEX, "w", encoding="utf-8") as f:
            json.dump(want, f, ensure_ascii=False, separators=(",", ":"))
            f.write("\n")
    except OSError as exc:
        print(f"资源索引写入失败: {exc}")
        return 1
    print(f"资源索引已生成: {len(want['items'])} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
