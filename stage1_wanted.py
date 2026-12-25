# -*- coding: utf-8 -*-
"""Stage 1: 抓取求购帖（買いたい/ください），按居住地可行性过滤。

地区、城市坐标、距离阈值、页数全部来自 config.json（个人）或 config.example.json（模板），
源码里不含任何真实地址。"""
import sys
from jmty import *

# 明显不是“个人求购”的条目
NOISE = ["高価買取", "買取致します", "買取します", "見積り無料", "見積無料", "無料見積",
         "出張買取", "査定", "業者", "回収", "遺品整理", "不用品回収", "販売実績",
         "加盟店", "代理店", "営業", "ご案内", "キャンペーン"]

def main(pages=None):
    cfg = load_config()
    regions = cfg.get("regions", ["chiba", "tokyo"])
    cities = cfg.get("cities", {})
    near_km = cfg.get("near_km", 8)
    max_age = cfg.get("max_age_days", 14)
    if pages is None:
        pages = int(cfg.get("pages", 3))

    out, seen = [], set()
    for region in regions:
        for pg in range(1, pages + 1):
            url = f"https://jmty.jp/{region}/coop-buy" + (f"?page={pg}" if pg > 1 else "")
            html, cached = fetch(url, kind=f"buy_{region}")
            items = parse_list(html)
            print(f"{region} p{pg}: {len(items)} items (cache={cached})")
            for it in items:
                if it["url"] in seen: continue
                seen.add(it["url"])
                it["region"] = region
                it["group"] = "coop-buy"
                out.append(it)
            if len(items) == 0:
                break
    print(f"raw total: {len(out)}")

    keep, drop_noise, drop_area, drop_old = [], [], [], []
    for it in out:
        blob = it["title"] + " " + it["detail"]
        city = it["city"]
        if any(n in blob for n in NOISE):
            drop_noise.append(it); continue
        if city not in cities:
            drop_area.append(it); continue
        it["km"] = cities[city]
        it["age_days"] = age_days(it["created"])
        if it["age_days"] > max_age:
            drop_old.append(it); continue
        it["budget"] = yen(it["price_raw"].replace("報酬：", ""))
        keep.append(it)

    # 选样顺序：先保证近的帖子，再按"新帖优先"，同一天按距离。
    keep.sort(key=lambda x: (0 if x["km"] <= near_km else 1, x["age_days"], x["km"]))
    print(f"keep={len(keep)} drop_noise={len(drop_noise)} drop_area={len(drop_area)} drop_old={len(drop_old)}")
    from collections import Counter
    print("cities:", Counter(i["city"] for i in keep).most_common())
    print("年龄分布(天):", Counter(i["age_days"] for i in keep).most_common(8))
    save_json("wanted_raw.json", keep)
    save_json("dropped_noise.json", drop_noise)
    print("sample:")
    for it in keep[:8]:
        print(f"  [{it['city']}] {it['title'][:44]} | 报酬={it['price_raw'][:18]} | {it['url']}")

if __name__ == "__main__":
    main(pages=int(sys.argv[1]) if len(sys.argv) > 1 else None)
