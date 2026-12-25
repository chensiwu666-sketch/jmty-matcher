# -*- coding: utf-8 -*-
"""Stage 2: 用 DeepSeek 抽取关键词/型号（只处理过滤后的求购帖，成本约 0.01 元/条）"""
import os, json, sys, re, urllib.request
from jmty import *

def load_key():
    env = {}
    p = os.path.expanduser("~/AppData/Local/hermes/.env")
    for line in open(p, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env["DEEPSEEK_API_KEY"]

SYS = """你是日本二手交易（ジモティー）助手。用户给你一批「求购帖」，你要为每条抽出可以拿去做站内搜索的信息。
规则：
- item: 最核心的商品名（日语，短，如「冷蔵庫」「ベビーカー」「スタッドレスタイヤ」）。若帖子其实是"免费送东西/出售"而不是求购，item 填 "NOT_WANTED"。
- keywords: 1-3 个最适合直接粘进搜索框的日语关键词，按重要性排序。带型号/规格的优先。
- model: 如果帖子里有明确型号或规格（如 WH-1000XM4、155/65R13、8畳、150L、32インチ），原样填；没有则空字符串。
- confidence: "high" = 有明确型号/规格/唯一品名，能精确匹配；"low" = 只有模糊描述（例：家具全般、日用品、何か良いもの）。
- budget: 帖子若写了希望价格/报酬就填数字（日元），没有写填 null。
- urgent: 若买家表现出急（至急/今日中/明日/今週中/すぐ必要）填 true，否则 false。
只输出 JSON，格式 {"results":[{"id":0,"item":"","keywords":[],"model":"","confidence":"high","budget":null,"urgent":false}]}"""

def ask(batch, key, model="deepseek-flash"):
    payload = {"model": model, "messages": [
        {"role": "system", "content": SYS},
        {"role": "user", "content": json.dumps(batch, ensure_ascii=False)}],
        "response_format": {"type": "json_object"}, "max_tokens": 2200,
        "temperature": 0, "thinking": {"type": "disabled"}}
    req = urllib.request.Request("https://api.deepseek.com/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    txt = d["choices"][0]["message"]["content"]
    return json.loads(txt), d["usage"]

def main(limit=40, batch_size=8):
    wanted = load_json("wanted_raw.json")[:limit]
    key = load_key()
    out, used = [], []
    for i in range(0, len(wanted), batch_size):
        chunk = wanted[i:i + batch_size]
        batch = [{"id": j, "title": w["title"], "detail": (w["detail"] or "")[:260],
                  "price_raw": w["price_raw"]} for j, w in enumerate(chunk)]
        try:
            res, usage = ask(batch, key)
            used.append(usage.get("total_tokens", 0))
        except Exception as e:
            print("API error:", e); res = {"results": []}
        got = {r.get("id"): r for r in res.get("results", [])}
        for j, w in enumerate(chunk):
            r = got.get(j, {})
            w2 = dict(w)
            w2.update({"item": r.get("item", ""), "keywords": r.get("keywords", []),
                       "model": r.get("model", ""), "confidence": r.get("confidence", "low"),
                       "llm_budget": r.get("budget"), "urgent": r.get("urgent", False)})
            if not w2["item"] or w2["item"] == "NOT_WANTED":
                w2["skip"] = True
            out.append(w2)
        print(f"batch {i//batch_size+1}: {len(chunk)} posts, tokens={used[-1] if used else '?'}")
    save_json("wanted_kw.json", out)
    print(f"saved {len(out)} posts; total tokens={sum(used)}")
    for w in out[:10]:
        print(f"  {w['confidence']:4} | {w['item'][:16]:16} | kw={w['keywords']} | model={w['model'][:12]} | {w['title'][:30]}")

if __name__ == "__main__":
    main(limit=int(sys.argv[1]) if len(sys.argv) > 1 else 40)
