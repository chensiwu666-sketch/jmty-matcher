# -*- coding: utf-8 -*-
"""Stage 3: 站内搜索出售帖 → 过滤自取/骗局 → 计入运费 → 打分排序 → 取最便宜3条"""
import os, json, re, sys, math, urllib.parse, urllib.error
from jmty import *

# 抓取地区来自配置（config.json / config.example.json），不写死在代码里
REGIONS = load_config().get("regions", ["chiba", "tokyo"])

# ---------- 文本信号 ----------
# 自取/面交（正则，比关键词表更能覆盖“取りに来られる方”这类写法）
SELF_PICKUP_RE = re.compile(
    r"手渡し|受け渡し|受渡し|対面|直接お渡し|引き取り|引取|取りに来|取りに来られる|"
    r"取りに来て|受取のみ|受け取りのみ|店頭受け取り|店頭渡し|現地で|現地引")
SHIPPABLE = ["発送可", "発送します", "発送いたします", "郵送", "ヤマト", "佐川", "ゆうパック", "ゆうパケット",
             "らくらく", "宅配", "配送", "着払い", "送料込み", "送料無料", "発送", "クロネコ", "日本郵便", "ネコポス"]

# 这条其实是“送东西/卖东西”而不是求购
GIVEAWAY_RE = re.compile(r"いただける方|もらってくれる|欲しい方|必要な方|お持ちの方|お譲りします|お譲り致します|"
                         r"差し上げます|差上げます|あげます|進呈|提供します|販売します|売ります|無料配布")
WANT_RE = re.compile(r"探して|探しています|譲ってください|お譲りください|買いたい|求めています|募集|欲しいです|ほしいです|ください")
FREE_SHIP = ["送料込み", "送料無料", "配送料無料", "送料は当方", "送料弊方", "送料当方負担", "配送無料", "送料無料です"]
COD = ["着払い", "送料別", "送料はご負担", "送料ご負担", "送料実費", "元払い"]

SCAM_SALE = ["先払い", "先振込", "先に振込", "前払い", "振込のみ", "銀行振込のみ", "amazonギフト", "アマゾンギフト",
             "ギフトカード", "iTunes", "ビットコイン", "暗号資産", "lineで", "ラインで", "LINE交換",
             "保証金", "手数料のみ", "送料だけ負担", "海外赴任", "海外転勤", "入金確認後"]
SCAM_WANTED = ["先払い", "先に振込", "保証金", "手数料", "口座番号を教え", "身分証の写真", "在留カードの写真"]

SLOW_SHIP = ["来週", "翌週", "来月", "下旬", "入荷待ち", "取り寄せ", "予約販売", "予約商品",
             "◯日以降", "○日以降", "日以降発送", "発送不可", "発送できません", "一時帰国", "入院中"]
URGENT = ["至急", "急ぎ", "急いで", "今日中", "本日中", "明日まで", "今週中", "すぐに", "即日", "早急", "できるだけ早く"]

LARGE_HINT = ["家具", "ソファ", "ベッド", "タンス", "棚", "テーブル", "椅子", "冷蔵庫", "洗濯機", "電子レンジ",
              "エアコン", "自転車", "バイク", "ピアノ", "楽器", "テレビ", "大型"]

def has(text, words):
    t = (text or "").lower()
    return [w for w in words if w.lower() in t]

def ship_estimate(cat, text, price):
    """返回 (mode, 运费估算, 依据) mode: free/cod/unknown/selfpick"""
    blob = (text or "")
    ship_words = ["発送可", "発送します", "発送いたします", "郵送", "ヤマト", "佐川", "宅配", "ゆうパック", "らくらく", "ネコポス"]
    if SELF_PICKUP_RE.search(blob) and not has(blob, ship_words):
        return "selfpick", None, "只能自取/面交"
    if has(blob, FREE_SHIP):
        return "free", 0, "送料込み"
    big = has(blob, LARGE_HINT) or has(cat, LARGE_HINT)
    base = 2500 if big else (800 if has(cat, ["家電", "パソコン", "楽器", "スポーツ"]) else 600)
    if has(blob, COD):
        return "cod", base, f"着払い/送料别（估{base}日元）"
    if has(blob, SHIPPABLE):
        return "cod", base, f"可邮寄（运费估{base}日元）"
    return "unknown", base, f"帖子未写明邮寄（按{base}日元估）"

def bigrams(s):
    s = re.sub(r"[^0-9a-zA-Z\u3040-\u30ff\u4e00-\u9fff]", "", (s or "").lower())
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) > 1 else {s}

def sim(a, b):
    """对称 Dice 系数：2|A∩B|/(|A|+|B|)。
    以前用 |A∩B|/min(...) 是"包含度"，短查询碰巧被长标题包含就 1.0 分，
    一根 3DS 充电线能跟 3DS 本体一样满分。改成对称后，标题越长分越低。"""
    A, B = bigrams(a), bigrams(b)
    if not A or not B: return 0.0
    return 2 * len(A & B) / (len(A) + len(B))

# ---------- 品类过滤：配件 / 故障品 ----------
# 标题"结尾"才是配件本身（充電ケーブル、ケース…）才判为配件；「本体 ケース付き」这种套装不算
ACC_SUFFIX_RE = re.compile(r"(ケーブル|充電器|充電ケーブル|アダプタ|アダプター|ケース|カバー|フィルム|"
                           r"保護ガラス|スタンド|ホルダー|マウント|説明書|取扱説明書|パーツ|部品|"
                           r"イヤホン|ストラップ|ポーチ|シール|ステッカー)$")
ACC_ONLY_RE = re.compile(r"箱のみ|箱だけ|付属品のみ|ソフトのみ|カセットのみ|コードのみ|説明書のみ")
JUNK_RE = re.compile(r"ジャンク|訳あり|不動|動作しない|動作しません|起動しない|起動しません|動作不良|不具合|"
                     r"故障|破損|壊れ|こわれ|要修理|修理前提|部品取り|通電のみ|画面割れ|ヒンジ.{0,4}折れ")
# 正文里的"坏了"说法（标题看不出来，得看正文）
JUNK_BODY_RE = re.compile(r"(壊れています|壊れてます|壊れている|故障しています|故障あり|不具合あり|要修理|"
                          r"修理が必要|動きません|動作しません|起動しません|画面が割れ|画面割れ|ヒンジ.{0,4}折れ|"
                          r"スティック.{0,6}壊れ|ボタン.{0,6}効か)")

# 买家明说要"坏了的/零件用"才放行（注意：求购里常见的"我的坏了，想买新的"
# 不能算作想买故障品，所以这里只认明确的措辞）
WANT_JUNK_RE = re.compile(r"ジャンク(品)?(でも|で可|構わ|構い|希望|求)|部品取り(用|に|目的)|"
                          r"不動(品)?でも|壊れていても|壊れてても|難あり(でも|可)|訳あり(でも|可)")

# 已经卖掉/正在交易的帖子，点进去也没用
SOLD_RE = re.compile(r"取引中|取引中です|売約済|商談中|予約済|お取引中|取引済|sold", re.I)

def is_accessory(title):
    """卖的是配件而不是本体（买家自己就要配件时由调用方放行）"""
    t = (title or "").strip()
    return bool(ACC_SUFFIX_RE.search(t) or ACC_ONLY_RE.search(t))

def is_junk(title):
    return bool(JUNK_RE.search(title or ""))


def search(kw, region, pages=1):
    got = []
    for pg in range(1, pages + 1):
        url = f"https://jmty.jp/{region}/sale?keyword={urllib.parse.quote(kw)}" + (f"&page={pg}" if pg > 1 else "")
        try:
            html, cached = fetch(url, kind="sale")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []  # jmty 搜不到结果时返回 404，是"无结果"不是错误
            print("  search fail", kw, region, e); continue
        except Exception as e:
            print("  search fail", kw, region, e); continue
        items = parse_list(html)
        if not items: break
        got += items
    # 去重
    seen, out = set(), []
    for it in got:
        if it["url"] in seen: continue
        seen.add(it["url"]); it["region"] = region; out.append(it)
    return out

def candidate_pool(w):
    # 搜索词优先级：model → 全部 keywords → item（兜底）。搜不到（404 无结果）就试下一个。
    cands = []
    if w.get("model") and valid_model(w.get("model")):
        cands.append(w["model"])
    cands += [k for k in (w.get("keywords") or []) if k]
    if w.get("item"):
        cands.append(w["item"])
    cands = list(dict.fromkeys(cands))
    pool = {}
    for kw in cands:
        for region in REGIONS:
            for it in search(kw, region):
                it["found_by"] = kw
                pool.setdefault(it["url"], it)
        if len(pool) >= 6: break
    return list(pool.values())

def judge(post):
    """对单条求购帖做匹配，返回结果 dict"""
    res = dict(post_id=post["url"], title=post["title"], url=post["url"], city=post["city"],
               pref=post["pref"], km=post.get("km"), item=post.get("item"), model=post.get("model"),
               confidence=post.get("confidence"), keywords=post.get("keywords"),
               budget=post.get("llm_budget") if post.get("llm_budget") is not None else post.get("budget"),
               urgent=post.get("urgent"), detail=post.get("detail"), created=post.get("created"),
               matches=[], excluded=[], status="ok", notes=[])
    wtext = f'{post["title"]} {post.get("detail","")} {post.get("item","")}'

    if has(wtext, SCAM_WANTED):
        res["status"] = "excluded"; res["notes"].append("求购帖含可疑要素：" + "/".join(has(wtext, SCAM_WANTED)))
        return res

    # 这条其实是“送东西/卖东西”，不是求购
    if GIVEAWAY_RE.search(wtext) and not WANT_RE.search(wtext):
        res["status"] = "excluded"; res["notes"].append("不是求购帖（是赠出/出售）")
        return res

    cands = candidate_pool(post)
    if not cands:
        res["status"] = "excluded"; res["notes"].append("站内搜不到相关出售帖")
        return res

    # 用相似度筛，型号命中优先（只有“真型号/规格”才允许精确放行）
    strict_model = post.get("model") if valid_model(post.get("model")) else ""
    scored = []
    for c in cands:
        item_s = sim(post.get("item", ""), c["title"])
        title_s = sim(post["title"], c["title"])
        s = max(item_s, title_s * 0.9)
        model_hit = False
        if strict_model:
            m = re.sub(r"[^0-9A-Za-z]", "", strict_model).lower()
            t = re.sub(r"[^0-9A-Za-z]", "", c["title"]).lower()
            if m and len(m) >= 4 and m in t:
                model_hit = True
                s = max(s, 0.88)   # 型号命中很强，但不再给满分，好让配件/长标题在排序里掉下去
        # 门槛：型号命中，或者商品名/标题有实质重叠（Dice 下 0.28 ≈ 共享几个实词）
        # 有商品名时以商品名匹配为准（title 含场所/品牌等语境词，容易虚高混入不相关）
        primary = item_s if post.get("item") else title_s
        if not model_hit and primary < 0.28:
            continue
        p = yen(c["price_raw"])
        scored.append((s, p, c))
    # 取候选：一半按字面分高的，一半按"又新又像"的 —— 只按分截断会把
        # 新鲜但标题略长的真机挡在门外（例如 "3DSLL ダークブラウン" 只有 0.5 分）
    def _age_tier(created):
        a = age_days(created)
        return 0 if a <= 14 else (1 if a <= 45 else 2)
    top_score = sorted(scored, key=lambda x: -x[0])[:6]
    top_fresh = sorted(scored, key=lambda x: (_age_tier(x[2]["created"]), -x[0]))[:6]
    short, seen_u = [], set()
    for item in top_score + top_fresh:
        u = item[2]["url"]
        if u in seen_u: continue
        seen_u.add(u); short.append(item)

    for s, p, c in short:
        blob = c["title"] + " " + c["detail"]
        if has(blob, SCAM_SALE):
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p, reason="卖帖含诈骗红旗：" + "/".join(has(blob, SCAM_SALE))[:40]))
            continue
        # 先用标题就能判断的过滤（已成交/配件/标题故障），不用抓详情页，省掉最慢的一步
        if SOLD_RE.search(c["title"]):
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p,
                                        reason="帖子写着取引中/売約済，已经成交"))
            continue
        if is_accessory(c["title"]) and not is_accessory(post["title"]):
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p,
                                        reason="配件/周边（ケーブル・ケース等），不是本体"))
            continue
        if is_junk(c["title"]) and not WANT_JUNK_RE.search(wtext):
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p,
                                        reason="ジャンク/故障品，买家要能用的整机"))
            continue
        # 详情页补全正文（用于判定邮寄方式、正文里的故障）
        body = ""
        try:
            dh, _ = fetch(c["url"], kind="detail")
            body = parse_detail(dh)["body"]
        except Exception:
            pass
        full = blob + " " + body
        if JUNK_BODY_RE.search(body) and not WANT_JUNK_RE.search(wtext):
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p,
                                        reason="ジャンク/故障品，买家要能用的整机"))
            continue
        mode, ship, why = ship_estimate(c["cat"], full, p)
        slow = has(full, SLOW_SHIP)
        if mode == "selfpick":
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p, reason="只能自取/面交"))
            continue
        if slow and post.get("urgent"):
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p, reason="时间冲突：买家急，但卖家" + "/".join(slow)[:30]))
            continue
        price = p if p is not None else None
        total = (price + ship) if price is not None else None
        b = post.get("llm_budget") if post.get("llm_budget") is not None else post.get("budget")
        if b and price is not None and total is not None and total > b * 1.6:
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p,
                                        reason=f"超出买家预算（要{b}円，这条含运费{total}円）"))
            continue
        # 价格远低于预算：多半是配件、仿品或标题党（300円的"3DSLL"其实是根线）
        if b and b >= 3000 and total is not None and total < b * 0.3:
            res["excluded"].append(dict(url=c["url"], title=c["title"], price=p,
                                        reason=f"价格远低于预算（预算{b}円，这条含运费{total}円），多半是配件/标题党"))
            continue
        res["matches"].append(dict(url=c["url"], title=c["title"], price=price, ship=ship, ship_note=why,
                                   ship_known=(mode != "unknown"), total=total, city=c["city"],
                                   pref=c["pref"], cat=c["cat"], created=c["created"],
                                   age_days=age_days(c["created"]),
                                   score=round(s, 2), slow=(slow[0] if slow else "")))
    # 排序：新鲜度档 → 相关度档 → 是否写明可邮寄 → 含运费总价。
    # 先看"还能不能买到"（几个月前的帖子基本已成交），再看"字面对不对"，最后看便宜。
    # 以前只按价格排，最便宜的那条（往往是配件/标题党/旧帖）永远第一。
    def _key(x):
        age = x.get("age_days") or 0
        age_tier = 0 if age <= 14 else (1 if age <= 45 else 2)
        s_tier = 0 if x["score"] >= 0.55 else (1 if x["score"] >= 0.38 else 2)
        return (age_tier, s_tier, not x["ship_known"],
                x["total"] if x["total"] is not None else 9e9)
    res["matches"].sort(key=_key)
    res["matches"] = res["matches"][:3]

    if not res["matches"]:
        res["status"] = "excluded"
        if res["excluded"]:
            res["notes"].append("有搜索结果，但没有可邮寄/可成交的（" + res["excluded"][0]["reason"] + " 等）")
        else:
            res["notes"].append("没有相似度足够的匹配")
    return res

def main(limit=36):
    posts = [p for p in load_json("wanted_kw.json") if not p.get("skip")][:limit]
    print(f"judging {len(posts)} posts")
    out = []
    for i, p in enumerate(posts, 1):
        r = judge(p)
        out.append(r)
        save_json("results.json", out)
        m = len(r["matches"]); e = len(r["excluded"])
        print(f"[{i}/{len(posts)}] {r['title'][:26]:26} -> {r['status']:8} matches={m} excl={e} | {r['item']}")
    print("done", len(out))

if __name__ == "__main__":
    main(limit=int(sys.argv[1]) if len(sys.argv) > 1 else 36)
