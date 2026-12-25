# -*- coding: utf-8 -*-
"""Stage 4: 生成单文件交互报告 report.html"""
import json, os, datetime, html as H
from jmty import ROOT, load_json, valid_model, load_config

def esc(s):
    return H.escape(str(s) if s is not None else "")

def main():
    res = load_json("results.json", [])
    # 历史对比：上一轮每件求购的最低价（没有上一轮就跳过）
    prev = {}
    try:
        import db
        runs = db.last_two_runs()
        if len(runs) >= 2:
            prev = db.prev_round_mins(runs[1]["id"])
    except Exception:
        pass
    # 分组：有明确型号 → A；否则 → B
    for r in res:
        r["group"] = "A" if valid_model(r.get("model")) else "B"
        b = r.get("budget")
        for m in r.get("matches", []):
            if b is not None and m.get("total") is not None:
                m["diff"] = b - m["total"]
            else:
                m["diff"] = None
        if r.get("matches"):
            ds = [m["diff"] for m in r["matches"] if m.get("diff") is not None]
            r["best_diff"] = max(ds) if ds else None
        else:
            r["best_diff"] = None
        # 历史：本轮最低总价 vs 上一轮
        tots = [m.get("total") for m in r.get("matches", []) if m.get("total") is not None]
        r["cur_min"] = min(tots) if tots else None
        pmin = prev.get(r.get("url"))
        r["prev_min"] = pmin
        if r["cur_min"] is not None and pmin is not None:
            r["hist_diff"] = r["cur_min"] - pmin  # 负 = 跌了，正 = 涨了
        else:
            r["hist_diff"] = None

    ok = [r for r in res if r["status"] == "ok" and r.get("matches")]
    ex = [r for r in res if r["status"] != "ok" or not r.get("matches")]
    A = [r for r in ok if r["group"] == "A"]
    B = [r for r in ok if r["group"] == "B"]
    ship_known = sum(1 for r in ok for m in r["matches"] if m.get("ship_known"))
    all_matches = sum(len(r["matches"]) for r in ok)
    stats = dict(total=len(res), A=len(A), B=len(B), excluded=len(ex),
                 matches=all_matches, ship_known=ship_known,
                 generated=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    cfg = load_config()
    data = dict(A=A, B=B, excluded=ex, stats=stats,
                cities=list(cfg.get("cities", {}).keys()),
                regions=cfg.get("regions", []))
    payload = json.dumps(data, ensure_ascii=False)

    tpl = open(os.path.join(ROOT, "_template.tpl"), encoding="utf-8").read()
    out = tpl.replace("__DATA__", payload).replace("__TITLE__", "ジモティー求購×最低価 マッチング（demo）")
    p = os.path.join(ROOT, "report.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote", p, os.path.getsize(p), "bytes")
    print(json.dumps(stats, ensure_ascii=False))
    return p

if __name__ == "__main__":
    main()
