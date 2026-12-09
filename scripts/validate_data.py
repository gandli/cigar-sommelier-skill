#!/usr/bin/env python3
"""
数据文件校验器（纯标准库，零依赖）

用法:
  python3 scripts/validate_data.py            # 校验全部数据文件
  python3 scripts/validate_data.py --json

实现 data/SCHEMA.md 中的 R-FW / R-BR / R-VT / R-TH / R-DX / R-PM / R-X 系列规则
"""

import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "data")

META_FIELDS = ["version", "basisDate", "source", "mirror"]
BASIS = "2026-10-19"

FORBIDDEN_PROFIT = re.compile(r"升值|翻倍|收益率|保本|稳赚")
FORBIDDEN_ABS = re.compile(r"全网最低|绝对最好|第一品牌|独家首发|最便宜|必买")

issues = []


def err(rule, msg):
    issues.append({"level": "error", "rule": rule, "message": msg})


def warn(rule, msg):
    issues.append({"level": "warn", "rule": rule, "message": msg})


def load(name):
    p = os.path.join(DATA, name)
    if not os.path.isfile(p):
        err("R-X-0", f"文件不存在: {name}")
        return None
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        err("R-X-1", f"{name} JSON 解析失败: {e}")
        return None


def check_meta(name, d):
    if d is None:
        return
    for f in META_FIELDS:
        if f not in d or not d[f]:
            err("R-X-2", f"{name} 缺元字段: {f}")
    if d.get("basisDate") and d["basisDate"] != BASIS:
        warn("R-X-3", f"{name} 基准日非 {BASIS}: {d['basisDate']}")
    for k in ("source", "mirror"):
        v = d.get(k)
        if isinstance(v, str) and "/" in v and not os.path.exists(os.path.join(PKG, v.split(" ")[0])):
            warn("R-X-4", f"{name} 的 {k} 指向文件不存在: {v}")


def check_forbidden(name, d):
    blob = json.dumps(d, ensure_ascii=False)
    profit = FORBIDDEN_PROFIT.search(blob)
    if profit:
        err("R-X-5", f"{name} 含收益类词: {profit.group()}")
    absolute = FORBIDDEN_ABS.search(blob)
    if absolute:
        err("R-X-6", f"{name} 含绝对化用语: {absolute.group()}")


# ── R-FW ──
def check_flavor(d):
    if not d:
        return
    zh_all = []
    for key, cat in d.get("categories", {}).items():
        if not cat.get("label"):
            err("R-FW-2", f"类别 {key} 缺 label")
        terms = cat.get("terms", [])
        if len(terms) < 1:
            err("R-FW-2", f"类别 {key} 词条为空")
        for t in terms:
            if not t.get("zh") or not t.get("en"):
                err("R-FW-1", f"类别 {key} 有词条缺 zh/en")
            zh_all.append(t.get("zh"))
    dup = {x for x in zh_all if zh_all.count(x) > 1}
    if dup:
        err("R-FW-1", f"词条重复: {dup}")

    sd = d.get("scaleDefinition", {})
    for dim, cfg in sd.items():
        lv = set(cfg.get("levels", {}).keys())
        an = set(cfg.get("anchors", {}).keys())
        if lv != an:
            err("R-FW-3", f"刻度 {dim} 的 levels 与 anchors 键集不一致")

    # 双源一致
    md_p = os.path.join(PKG, "templates/flavor-wheel.md")
    if os.path.isfile(md_p):
        try:
            with open(md_p, encoding="utf-8") as f:
                md = f.read()
        except OSError as e:
            warn("R-FW-4", f"flavor-wheel.md 不可读，跳过双源校验: {e}")
        else:
            miss = [t for t in zh_all if t and t not in md]
            if miss:
                err("R-FW-4", f"flavor-wheel.md 缺词条: {miss[:5]}")
    else:
        warn("R-FW-4", "templates/flavor-wheel.md 不存在，跳过双源校验")


# ── R-BR ──
def check_brands(d):
    if not d:
        return
    items = d.get("items", [])
    if len(items) < 28:
        err("R-BR-4", f"品牌数 {len(items)} < 28")
    ids = [i.get("id") for i in items]
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        err("R-BR-1", f"品牌 id 重复: {dup}")
    for i in items:
        if i.get("tier") not in ("cuban", "new-world", "china"):
            err("R-BR-2", f"品牌 {i.get('id')} tier 非法: {i.get('tier')}")
        pb = i.get("priceBand", "")
        if pb and FORBIDDEN_PROFIT.search(pb):
            err("R-BR-3", f"品牌 {i.get('id')} 价格带含收益词")


# ── R-VT ──
def check_vitolas(d):
    if not d:
        return
    items = d.get("items", [])
    if len(items) < 12:
        err("R-VT-0", f"型号数 {len(items)} < 12")
    ids = [i.get("id") for i in items]
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        err("R-VT-1", f"型号 id 重复: {dup}")
    for i in items:
        r1, r2 = i.get("ringMin", 0), i.get("ringMax", 0)
        if r2 < r1:
            err("R-VT-2", f"型号 {i.get('id')} ringMax < ringMin")
        if not (20 <= r1 <= 80) or not (20 <= r2 <= 80):
            err("R-VT-3", f"型号 {i.get('id')} 环径越界 {r1}-{r2}")


# ── R-TH ──
def check_thresholds(d):
    if not d:
        return
    for key in ("temperature", "humidity"):
        seg = d.get(key, {})
        ri = seg.get("range_ideal", [])
        if len(ri) != 2 or ri[0] >= ri[1]:
            err("R-TH-1", f"{key}.range_ideal 非法: {ri}")
    dh = d.get("humidity", {}).get("danger_high")
    ri = d.get("humidity", {}).get("range_ideal", [])
    if dh is not None and len(ri) == 2 and dh <= ri[1]:
        err("R-TH-2", "humidity.danger_high 未大于 range_ideal 上限")


# ── R-DX ──
def check_diagnosis(d):
    if not d:
        return
    items = d.get("items", [])
    if len(items) < 6:
        err("R-DX-0", f"诊断项 {len(items)} < 6")
    ids = [i.get("id") for i in items]
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        err("R-DX-1", f"诊断 id 重复: {dup}")
    for i in items:
        causes = i.get("causes", [])
        ranks = [c.get("rank") for c in causes]
        if ranks != sorted(ranks):
            err("R-DX-2", f"诊断 {i.get('id')} causes 未按 rank 排序")
        if not i.get("stopLoss"):
            err("R-DX-3", f"诊断 {i.get('id')} 缺止损线")


# ── R-PM ──
def check_pairing(d):
    if not d:
        return
    lv = set(d.get("intensityLevels", []))
    items = d.get("items", [])
    for i in items:
        if i.get("cigarIntensity") not in lv:
            err("R-PM-1", f"搭配项 cigarIntensity 非法: {i.get('cigarIntensity')}")
        if i.get("verdict") == "not-recommend" and not i.get("reason"):
            err("R-PM-2", "not-recommend 项缺 reason")
    for level in lv:
        has = any(x.get("cigarIntensity") == level and x.get("verdict") == "recommend" for x in items)
        if not has:
            err("R-PM-3", f"强度档 {level} 无 recommend 项")


def main():
    specs = [
        ("flavor-data.json", check_flavor),
        ("brands.json", check_brands),
        ("vitolas.json", check_vitolas),
        ("thresholds.json", check_thresholds),
        ("diagnosis-tree.json", check_diagnosis),
        ("pairing-matrix.json", check_pairing),
    ]

    for name, fn in specs:
        d = load(name)
        check_meta(name, d)
        check_forbidden(name, d)
        if d:
            fn(d)

    errs = [i for i in issues if i["level"] == "error"]
    warns = [i for i in issues if i["level"] == "warn"]

    if "--json" in sys.argv:
        print(json.dumps({"passed": len(errs) == 0, "errors": len(errs),
                          "warnings": len(warns), "items": issues},
                         ensure_ascii=False, indent=2))
    else:
        print("=" * 58)
        print(f"数据文件校验（{len(specs)} 个文件）")
        print("=" * 58)
        if not issues:
            print("✅ 全部规则通过")
        for i in issues:
            icon = "❌" if i["level"] == "error" else "⚠️ "
            print(f"{icon} [{i['rule']}] {i['message']}")
        print("-" * 58)
        print(f"error: {len(errs)}  warn: {len(warns)}")
        print("结果: %s" % ("通过" if not errs else "未通过"))

    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
