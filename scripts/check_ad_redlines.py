#!/usr/bin/env python3
"""
广告红线扫描器（纯标准库）

用法:
  python3 scripts/check_ad_redlines.py                 # 扫描包内模板与示例
  python3 scripts/check_ad_redlines.py --text "..."    # 扫描任意文本
  python3 scripts/check_ad_redlines.py --json

依据: 《广告法》《互联网广告管理办法》第六条
      —— 禁止利用互联网发布烟草（含电子烟）广告
"""

import argparse
import json
import os
import re
import sys

PKG_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 成稿类文件（受广告红线约束）
DRAFT_PATHS = [
    "templates/content-draft.md",
    "templates/content-outline.md",
    "domains/operator.md",
]

# 红线规则: (规则ID, 描述, 正则)
RULES = [
    ("AR-01", "疑似购物链接", re.compile(r"https?://[^\s)]*(?:buy|shop|cart|goods|item|detail)[^\s)]*", re.IGNORECASE)),
    ("AR-02", "购买方式表述", re.compile(r"(?:扫码|立即购买|点击购买|私信购买|下单|微店|小店|购物车)")),
    ("AR-03", "团购或优惠入口", re.compile(r"(?:团购链接|优惠券|券码|限时优惠|领券|拼团)")),
    ("AR-04", "商家联系方式", re.compile(r"(?:微信号|加微信|联系电话|经销商电话|客服电话)\s*[:：]")),
    ("AR-05", "导购二维码", re.compile(r"(?:订购二维码|下单二维码|导购二维码)")),
    ("AR-06", "绝对化用语", re.compile(r"(?:全网最低|绝对最好|第一品牌|独家首发|最便宜|必买)")),
]

# 免责白名单：出现这些词视为"禁止示例"或"检查项"上下文
EXEMPT_MARKERS = [
    "禁止", "禁用", "不得", "拒绝", "反例", "✗", "❌", "不许", "剔除",
    "| 无", "无导购", "无购物", "无购买", "无商家", "无团购", "无绝对化",
    "合规过检", "检查项", "☐", "自查",
]


class Scan:
    def __init__(self):
        self.hits = []

    def scan_text(self, name, text):
        lines = text.split("\n")
        for i, line in enumerate(lines, 1):
            # 免责行跳过
            if any(m in line for m in EXEMPT_MARKERS):
                continue
            # 合规检查项表格行跳过：形如 | 项目 | 无/☐ | 的自检清单
            stripped = line.strip()
            if stripped.startswith("|") and stripped.endswith("|"):
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                if len(cells) >= 2 and any(
                    ("无" in c) or ("☐" in c) or ("✅" in c) for c in cells[1:]
                ):
                    continue
            for rid, desc, pat in RULES:
                for m in pat.finditer(line):
                    # 行内豁免：命中词之前若已出现否定词，视为禁止/检查语境
                    head = line[:m.start()]
                    if any(neg in head for neg in ["无", "不含", "剔除", "禁止", "禁用", "不得"]):
                        continue
                    self.hits.append({
                        "file": name, "line": i, "rule": rid,
                        "desc": desc, "match": m.group()[:40],
                        "text": line.strip()[:90],
                    })

    @property
    def ok(self):
        return len(self.hits) == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default=None, help="直接扫描一段文本")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    s = Scan()

    if args.text is not None:
        s.scan_text("<inline>", args.text)
    else:
        for rel in DRAFT_PATHS:
            p = os.path.join(PKG_ROOT, rel)
            if os.path.isfile(p):
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        s.scan_text(rel, f.read())
                except OSError as exc:
                    s.hits.append({"file": rel, "line": 0, "rule": "IO-01",
                                   "desc": "文件不可读", "match": str(exc)[:40],
                                   "text": rel})

    out = {"hits": len(s.hits), "passed": s.ok, "items": s.hits}
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("=" * 56)
        print("广告红线扫描")
        print("=" * 56)
        if s.ok:
            print("✅ 未发现红线命中")
        for h in s.hits:
            print(f'❌ [{h["rule"]}] {h["file"]}:{h["line"]}  {h["desc"]}')
            print(f'   命中: {h["match"]}')
            print(f'   原文: {h["text"]}')
        print("-" * 56)
        status = "通过" if s.ok else "未通过"
        print(f"命中: {len(s.hits)}  结果: {status}")

    return 0 if s.ok else 1


if __name__ == "__main__":
    sys.exit(main())
