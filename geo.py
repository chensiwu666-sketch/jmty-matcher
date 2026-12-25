# -*- coding: utf-8 -*-
"""地理模块：根据中心城市名 + 半径，自动算出周边市区町村和所属都道府县（jmty region）。

坐标数据源：国土地理院（code4fukui/localgovjp 整理），内置在 geo/areas.json。
距离用 Haversine 球面公式，纯标准库，无需联网 API。"""
import os, json, math

ROOT = os.path.dirname(os.path.abspath(__file__))
AREAS_PATH = os.path.join(ROOT, "geo", "areas.json")

# 都道府县日文名 → jmty region 名（jmty.jp/{region}/ 的路径段，罗马字小写）
PREF_TO_REGION = {
    "北海道": "hokkaido", "青森県": "aomori", "岩手県": "iwate", "宮城県": "miyagi",
    "秋田県": "akita", "山形県": "yamagata", "福島県": "fukushima", "茨城県": "ibaraki",
    "栃木県": "tochigi", "群馬県": "gunma", "埼玉県": "saitama", "千葉県": "chiba",
    "東京都": "tokyo", "神奈川県": "kanagawa", "新潟県": "niigata", "富山県": "toyama",
    "石川県": "ishikawa", "福井県": "fukui", "山梨県": "yamanashi", "長野県": "nagano",
    "岐阜県": "gifu", "静岡県": "shizuoka", "愛知県": "aichi", "三重県": "mie",
    "滋賀県": "shiga", "京都府": "kyoto", "大阪府": "osaka", "兵庫県": "hyogo",
    "奈良県": "nara", "和歌山県": "wakayama", "鳥取県": "tottori", "島根県": "shimane",
    "岡山県": "okayama", "広島県": "hiroshima", "山口県": "yamaguchi", "徳島県": "tokushima",
    "香川県": "kagawa", "愛媛県": "ehime", "高知県": "kochi", "福岡県": "fukuoka",
    "佐賀県": "saga", "長崎県": "nagasaki", "熊本県": "kumamoto", "大分県": "oita",
    "宮崎県": "miyazaki", "鹿児島県": "kagoshima", "沖縄県": "okinawa",
}

_AREAS = None


def _load_areas():
    global _AREAS
    if _AREAS is None:
        with open(AREAS_PATH, encoding="utf-8") as f:
            _AREAS = json.load(f)
    return _AREAS


def haversine(lat1, lng1, lat2, lng2):
    """球面距离（公里）。Haversine 公式。"""
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def find_city(name):
    """按城市名模糊匹配，返回 (city, pref, lat, lng) 或 None。
    优先精确匹配，其次去空格匹配，最后包含匹配。"""
    areas = _load_areas()
    name = (name or "").strip()
    if not name:
        return None
    for a in areas:
        if a["city"] == name:
            return a["city"], a["pref"], a["lat"], a["lng"]
    n = name.replace(" ", "")
    for a in areas:
        if a["city"].replace(" ", "") == n:
            return a["city"], a["pref"], a["lat"], a["lng"]
    for a in areas:
        if name in a["city"] or a["city"] in name:
            return a["city"], a["pref"], a["lat"], a["lng"]
    return None


def resolve(center_city, radius_km):
    """给定中心城市名 + 半径（公里），返回 {center, pref, cities, regions}。

    cities: {城市名: 距离km}，按距离升序（含中心自己，km=0）。
    regions: 周边城市所属的都道府县 → jmty region 名（去重，保持顺序）。
    政令市的「市 区」拆分条目（city 含空格）跳过，只保留市级和独立区。"""
    hit = find_city(center_city)
    if not hit:
        raise SystemExit(f"找不到城市「{center_city}」，请检查 config.json 的 center 字段（例：船橋市）。")
    cname, cpref, clat, clng = hit
    areas = _load_areas()
    picked = []
    for a in areas:
        if " " in a["city"]:
            continue  # 跳过「大阪市 都島区」这类政令市拆分条目
        d = haversine(clat, clng, a["lat"], a["lng"])
        if d <= radius_km:
            picked.append((a["city"], a["pref"], d))
    picked.sort(key=lambda x: x[2])
    cities = {c: round(d, 1) for c, p, d in picked}
    seen, regions = set(), []
    for c, p, d in picked:
        r = PREF_TO_REGION.get(p)
        if r and r not in seen:
            seen.add(r)
            regions.append(r)
    return {"center": cname, "pref": cpref, "cities": cities, "regions": regions}
