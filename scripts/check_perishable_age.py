#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
易腐信息超期检查器（纯标准库）

用法:
  python3 scripts/check_perishable_age.py            # 按当前日期检查
  python3 scripts/check_perishable_age.py --json
  python3 scripts/check_perishable_age.py --date 2026-10-19

规则: 复核周期为季度（90 天）；超期即报错。
"""

import argparse
import datetime as dt
import json
import os
import re
import sys

PKG_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 承载基准日的文件
BASIS_FILES = [
    "config/thresholds.yaml",
    "references/compliance/legal-boundaries.md",
    "references/compliance/advertising-redlines.md",
    "references/compliance/commercial-data-boundaries.md",
    "references/safety/risk-and-gate-policy.md",
    "references/data-sources-p0.md",
    "references/data-sources-p1.md",
    "references/data-sources-p2.md",
    "references/data-sources-p3.md",
    "references/p3-registry.md",
]

REVIEW_CYCLE_DAYS = 90  # 季度

DATE_PAT = re.compile(r"(?P<y>20\d{2})-(?P<m>\d{2})-(?P<d>\d{2})")


def find_dates(text):
    out = []
    for m in DATE_PAT.finditer(text or ""):
        try:
            out.append(dt.date(int(m.group("y")), int(m.group("m")), int(m.group("d"))))
        except ValueError:
            pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--date", default=None, help="以指定日期为今天 (YYYY-MM-DD)")
    args = ap.parse_args()

    today = dt.date.fromisoformat(args.date) if args.date else dt.date.today()

    records = []
    oldest = None
    for rel in BASIS_FILES:
        p = os.path.join(PKG_ROOT, rel)
        if not os.path.isfile(p):
            records.append({"file": rel, "basis_date": None, "age_days": None,
                            "status": "missing", "expired": True})
            continue
        with open(p, "r", encoding="utf-8") as f:
            dates = find_dates(f.read())
        # 取该文件中的最新日期作为基准日
        bd = max(dates) if dates else None
        if bd is None:
            records.append({"file": rel, "basis_date": None, "age_days": None,
                            "status": "no_basis_date", "expired": True})
            continue
        age = (today - bd).days
        expired = age > REVIEW_CYCLE_DAYS
        records.append({
            "file": rel, "basis_date": bd.isoformat(), "age_days": age,
            "status": "expired" if expired else "ok", "expired": expired,
        })
        if oldest is None or bd < oldest:
            oldest = bd

    expired = [r for r in records if r["expired"]]
    out = {
        "today": today.isoformat(),
        "review_cycle_days": REVIEW_CYCLE_DAYS,
        "oldest_basis_date": oldest.isoformat() if oldest else None,
        "expired_count": len(expired),
        "passed": len(expired) == 0,
        "records": records,
    }

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("=" * 60)
        print("易腐信息超期检查（复核周期 %d 天）" % REVIEW_CYCLE_DAYS)
        print("检查日: %s  最旧基准日: %s" % (out["today"], out["oldest_basis_date"]))
        print("=" * 60)
        for r in records:
            if r["status"] == "ok":
                print("✅ %-58s %s (%d 天)" % (r["file"], r["basis_date"], r["age_days"]))
            elif r["status"] == "expired":
                print("❌ %-58s %s (%d 天，已超期)" % (r["file"], r["basis_date"], r["age_days"]))
            else:
                print("❌ %-58s %s" % (r["file"], r["status"]))
        print("-" * 60)
        print("结果: %s" % ("通过" if out["passed"] else "需复核"))

    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
