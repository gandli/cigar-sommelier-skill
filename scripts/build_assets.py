#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资产数据注入器（纯标准库，零依赖）

把 data/*.json 的权威数据注入到 assets/*/index.html 的数据块，
实现「资产读数据源」，消除硬编码导致的双源漂移。

用法:
  python3 scripts/build_assets.py            # 注入并汇报
  python3 scripts/build_assets.py --check    # 只检查一致性，不写入
  python3 scripts/build_assets.py --json

标记约定（HTML 内）:
  // ==BUILD:DATA:START==
  const X = {...};
  // ==BUILD:DATA:END==
"""

import argparse
import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "data")

START = "// ==BUILD:DATA:START=="
END = "// ==BUILD:DATA:END=="

# 资产 → (数据源, 变量声明, 构造函数名)
TARGETS = {
    "assets/flavor-wheel/index.html":       ("flavor-data.json",      "const DATA"),
    "assets/storage-timeline/index.html":   ("thresholds.json",       "const DATA"),
    "assets/diagnosis-tree/index.html":     ("diagnosis-tree.json",   "const DX"),
    "assets/pairing-matrix/index.html":     ("pairing-matrix.json",   "const ITEMS"),
    "assets/collection-path/index.html":    ("thresholds.json",       "const STAGES"),
}


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


def js(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)


# ── 各资产的数据构造 ──────────────────────────────────────

def build_flavor(d):
    sd = d["scaleDefinition"]
    order = ["intensity", "sweetness", "spice", "body", "finish"]
    scales = []
    for k in order:
        if k in sd:
            scales.append({"k": sd[k]["label"], "opts": list(sd[k]["levels"].values())})
    cats = []
    for c in d["categories"].values():
        cats.append({"n": c["label"], "t": [[t["zh"], t["en"]] for t in c["terms"]]})
    return {"scales": scales, "cats": cats}


def build_storage(d):
    out = {}
    rec = d["recovery"]
    steps = [{"t": "第 %s 周" % s["week"], "d": "目标湿度 %s%%" % s["target_humidity"]}
             for s in rec["steps"]]
    steps.append({"t": "第 %s 周" % str(rec.get("total_weeks", "2-4")).split("-")[-1],
                  "d": "稳定观察，总时长 %s 周" % rec.get("total_weeks", "2-4"),
                  "tag": "完成"})
    out["recovery"] = {"title": "过干恢复流程", "warn": "<b>注意：</b>" + rec["note"], "steps": steps}

    fz = d["freezing"]
    fsteps = []
    for s in fz["steps"]:
        hrs = s["duration_hours"]
        if isinstance(hrs, str):
            fsteps.append({"t": s["stage"], "d": "至完全回温后开袋"})
        else:
            fsteps.append({"t": "%s %s 小时" % (s["stage"], hrs),
                           "d": "缓慢升降温，避免温差冲击"})
    out["freezing"] = {"title": "冷冻除虫流程", "warn": "<b>注意：</b>" + fz["note"], "steps": fsteps}

    out["aging"] = {"title": "醇化阶段",
                    "warn": "<b>说明：</b>陈化效果受初始品质与保存条件共同决定，不是必然变好。",
                    "steps": [{"t": s["period"], "d": s["change"] + " —— " + s["advice"]}
                              for s in d["aging"]["stages"]]}

    out["dehumidify"] = {
        "title": "降湿流程",
        "warn": '<b>注意：</b>不要一下子从 75% 降到 60%，雪茄会"感冒"。每天降 2-3%。',
        "steps": [
            {"t": "第 1-2 天", "d": "取出加湿器，盒盖半开（干燥环境，避免直晒太阳与空调）"},
            {"t": "第 3-5 天", "d": "每天降 2-3%，持续观察湿度计", "tag": "每日 2-3%"},
            {"t": "第 6-7 天", "d": "目标降到 68-70% 并稳定"},
            {"t": "稳定后", "d": "加湿器半满；可考虑改用双向调湿包", "tag": "完成"},
        ],
    }
    return out


def build_dx(d):
    burn, storage = [], []
    for it in d["items"]:
        causes = [c["cause"] + ("（最常见）" if c.get("rank") == 1 else "")
                  for c in sorted(it["causes"], key=lambda x: x.get("rank", 99))]
        node = {
            "id": it["id"],
            "n": it["symptom"].split("（")[0],
            "s": it["symptom"],
            "criteria": it["criteria"],
            "causes": causes,
            "fix": it["fixSteps"],
            "prev": it.get("prevention", ""),
            "stop": it["stopLoss"],
        }
        if it.get("category") == "burn":
            burn.append(node)
        else:
            storage.append(node)
    return {"burn": burn, "storage": storage}


def build_pairing(d):
    items = [[i["cigarIntensity"], i["type"], i["pairing"], i["verdict"], i["reason"]]
             for i in d["items"]]
    return {"levels": d["intensityLevels"], "items": items}


def build_collection(d, prev):
    """采集路径为方法论结构，数据侧只提供阈值上下文与阶段说明。"""
    return [
        {"n": 1, "t": "建立味觉基准",
         "d": "先多抽，了解自己喜欢什么方向（偏淡/中等/浓郁，偏好哪些风味）",
         "m": "完成标志：能说清自己的口味偏好"},
        {"n": 2, "t": "配置养护设备",
         "d": "稳定的温湿度条件是收藏的前提——理想区间 %s-%s°C、%s-%s%% RH"
              % (d["temperature"]["range_ideal"][0], d["temperature"]["range_ideal"][1],
                 d["humidity"]["range_ideal"][0], d["humidity"]["range_ideal"][1]),
         "m": "完成标志：温湿度可稳定维持在理想区间"},
        {"n": 3, "t": "从常规款开始",
         "d": "边抽边存，建立对陈化效果的实际认知",
         "m": "完成标志：有 1-2 款可长期存放的常规款"},
        {"n": 4, "t": "学习保存",
         "d": "做温湿度记录，定期检查，建立自己的台账",
         "m": "完成标志：有可追溯的记录"},
        {"n": 5, "t": "按兴趣扩展",
         "d": "按自己的兴趣扩展，不追热度，不追高",
         "m": "完成标志：收藏服务于爱好，而非相反"},
    ]


BUILDERS = {
    "assets/flavor-wheel/index.html":     lambda: build_flavor(load("flavor-data.json")),
    "assets/storage-timeline/index.html": lambda: build_storage(load("thresholds.json")),
    "assets/diagnosis-tree/index.html":   lambda: build_dx(load("diagnosis-tree.json")),
    "assets/pairing-matrix/index.html":   lambda: build_pairing(load("pairing-matrix.json")),
    "assets/collection-path/index.html":  lambda: build_collection(load("thresholds.json"), None),
}


def find_block(text):
    """返回 (start_idx_of_START, end_idx_after_END) 或 (None, None)。"""
    i = text.find(START)
    if i == -1:
        return None, None
    j = text.find(END, i)
    if j == -1:
        return None, None
    return i, j + len(END)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    results = []
    for rel, fn in BUILDERS.items():
        p = os.path.join(PKG, rel)
        if not os.path.isfile(p):
            results.append({"file": rel, "status": "missing", "ok": False})
            continue
        text = open(p, encoding="utf-8").read()
        start, end = find_block(text)
        if start is None:
            results.append({"file": rel, "status": "no-marker", "ok": False})
            continue

        obj = fn()
        decl = TARGETS[rel][1]
        src = TARGETS[rel][0]
        block = "\n".join([
            START,
            "// 本数据块由 scripts/build_assets.py 自动生成，请勿手工编辑。",
            "// 权威源：data/" + src,
            decl + " = " + js(obj) + ";",
            END,
        ])

        cur = text[start:end]
        if cur.strip() == block.strip():
            results.append({"file": rel, "status": "synced", "ok": True, "source": src})
        else:
            if not args.check:
                open(p, "w", encoding="utf-8").write(text[:start] + block + text[end:])
                results.append({"file": rel, "status": "updated", "ok": True, "source": src})
            else:
                results.append({"file": rel, "status": "drift", "ok": False, "source": src})

    errs = [r for r in results if not r["ok"] and r["status"] != "drift"]
    drift = [r for r in results if r["status"] == "drift"]

    if args.json:
        print(json.dumps({"results": results, "drift": len(drift),
                          "errors": len(errs)}, ensure_ascii=False, indent=2))
    else:
        print("=" * 58)
        print("资产数据注入" + ("（检查模式）" if args.check else ""))
        print("=" * 58)
        for r in results:
            icon = {"synced": "✅", "updated": "🔄", "drift": "❌",
                    "missing": "❌", "no-marker": "⚠️ "}.get(r["status"], "?")
            print("  %s %-42s %s" % (icon, r["file"], r["status"]))
        print("-" * 58)
        print("已同步/更新: %d  漂移: %d  异常: %d"
              % (len([r for r in results if r["ok"]]), len(drift), len(errs)))

    return 0 if not (errs or drift) else 1


if __name__ == "__main__":
    sys.exit(main())
