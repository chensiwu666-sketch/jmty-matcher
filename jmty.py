# -*- coding: utf-8 -*-
"""ジモティー求购/出售 抓取与解析基础模块（demo 用，只依赖标准库）"""
import os, re, json, time, gzip, io, random, hashlib, logging, urllib.request, urllib.parse, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, "cache")
DATA = os.path.join(ROOT, "data")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

def _cache_path(url, kind):
    h = hashlib.sha1(url.encode()).hexdigest()[:16]
    return os.path.join(CACHE, f"{kind}_{h}.html")

# 各类页面在 list 模式下的保质期（秒）
BUY_TTL = 0            # 求购列表：每次都要新的
SALE_TTL = 6 * 3600    # 站内检索结果：6 小时（新挂牌 6 小时内能看到）
DETAIL_TTL = 72 * 3600 # 出售帖正文：3 天（正文很少变，全部重抓会慢好几倍）


def _ttl_for(kind):
    """按缓存策略决定"这页多久算过期"。返回 None = 永不过期。
    JMTY_CACHE_MODE=cache（复看）→ 永不过期；list（拿新数据）→ 按上面的保质期；all 会自动清空。"""
    mode = os.environ.get("JMTY_CACHE_MODE", "list")
    if mode != "list":
        return None
    group = "buy" if kind.startswith("buy") else kind
    return {"buy": BUY_TTL, "sale": SALE_TTL}.get(group, DETAIL_TTL)


def fetch(url, kind="page", delay=1.0, force=False, max_age=None):
    """带本地缓存的 GET。返回 (html, from_cache)"""
    p = _cache_path(url, kind)
    if os.path.exists(p) and not force:
        ttl = _ttl_for(kind) if max_age is None else max_age
        if ttl is None or (time.time() - os.path.getmtime(p)) <= ttl:
            with open(p, "rb") as f:
                return f.read().decode("utf-8", "ignore"), True
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ja,en;q=0.8",
    })
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                html = raw.decode("utf-8", "ignore")
            with open(p, "wb") as f:
                f.write(html.encode("utf-8"))
            time.sleep(delay + random.random() * 0.4)
            return html, False
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(8 * (attempt + 1)); continue
            raise
        except Exception:
            if attempt == 2: raise
            time.sleep(3 * (attempt + 1))
    return "", False

def strip_tags(s):
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    import html as _h
    s = _h.unescape(s)
    s = re.sub(r"[ \t\u3000]+", " ", s)
    s = re.sub(r"\n{2,}", "\n", s)
    return s.strip()

# ---------------- 列表页解析 ----------------
LIST_ITEM_SPLIT = re.compile(r"<li class='p-articles-list-item'>")

def parse_list(html):
    items = []
    parts = LIST_ITEM_SPLIT.split(html)[1:]
    for p in parts:
        def g(pat, flags=re.S):
            m = re.search(pat, p, flags)
            return strip_tags(m.group(1)) if m else ""
        url_m = re.search(r"<div class='p-item-title[^']*'>\s*(?:<a[^>]*></a>\s*)?<a href=\"([^\"]+)\">(.*?)</a>", p, re.S)
        if not url_m:
            url_m = re.search(r"<a href=\"(https://jmty\.jp/[^\"]+)\">(.*?)</a>", p, re.S)
        if not url_m:
            continue
        url = url_m.group(1).split("?")[0]
        title = strip_tags(url_m.group(2))
        if "from=pr" in url_m.group(1):
            continue  # 广告位
        price_raw = g(r"<div class='p-item-most-important'>\s*<b>(.*?)</b>")
        pref = g(r"<div class='p-item-secondary-important'>\s*<a[^>]*>(.*?)</a>")
        city_m = re.search(r'/a-\d+-[a-z0-9\-]+">([^<]+)</a>', p)
        city = city_m.group(1).strip() if city_m else ""
        cat_m = re.search(r'/all/sale-[a-z]+/g-\d+">([^<]+)</a>', p)
        cat = cat_m.group(1).strip() if cat_m else ""
        detail = g(r"<div class='p-item-detail'>(.*?)</div>")
        d_m = re.search(r"作成(\d+)月(\d+)日", p)
        created = f"{d_m.group(1)}/{d_m.group(2)}" if d_m else ""
        deleted = "掲載終了" in p or "終了しました" in p
        items.append(dict(url=url, title=title, price_raw=price_raw, pref=pref, city=city,
                          cat=cat, detail=detail, created=created, deleted=deleted))
    return items

def parse_detail(html):
    """返回正文纯文本 + 表格字段"""
    body = ""
    m = re.search(r"<p class=\"sc-[^\"]+\">(.*?)</p>", html, re.S)
    if m:
        body = strip_tags(m.group(1))
    meta = {}
    for k, v in re.findall(r'<td[^>]*>([^<]{1,12})</td><td[^>]*><span[^>]*>(.*?)</span>', html, re.S):
        meta[k.strip()] = strip_tags(v)
    return dict(body=body, meta=meta)

def yen(s):
    """从文本提取日元金额，返回 int 或 None"""
    if not s: return None
    s = s.replace(",", "").replace("，", "")
    if re.search(r"無料|ただ|0円|あげます|差し上げ", s) and not re.search(r"\d", s):
        return 0
    m = re.search(r"(\d{2,7})\s*円", s)
    if m: return int(m.group(1))
    m = re.search(r"^(\d{2,7})$", s.strip())
    if m: return int(m.group(1))
    return None

def load_json(name, default=None):
    p = os.path.join(DATA, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f: return json.load(f)
    return default if default is not None else []


def date_key(created, now=None):
    """'11/9' → datetime.date（列表页不给年份：比当前月份大、或算出来在未来的，都按去年算）"""
    import datetime as _dt
    now = now or _dt.datetime.now()
    try:
        m, d = [int(x) for x in str(created).replace("／", "/").split("/")[:2]]
        if not (1 <= m <= 12 and 1 <= d <= 31): return None
        y = now.year - (1 if m > now.month else 0)
        k = _dt.date(y, m, d)
        if k > now.date():          # 例如今天 11/9，帖子上写着 11/29 → 那是去年的
            k = k.replace(year=k.year - 1)
        return k
    except Exception:
        return None


def age_days(created, now=None):
    """距今天几天；解析不出来给 999（当作很旧）"""
    import datetime as _dt
    now = now or _dt.datetime.now()
    k = date_key(created, now)
    if not k: return 999
    return (now.date() - k).days


# ---- “明确型号/规格” 判定（决定 A / B 分组，以及型号精确匹配）----
MODEL_RES = [
    r"[A-Z]{2,6}-?[0-9]{2,5}[A-Z0-9-]*",        # WH-1000XM4 / DMCG7 / RTX4070
    r"[0-9]{2,3}/[0-9]{2}\s?R[0-9]{2}",         # 165/55R15 轮胎
    r"[0-9]{1,3}\s?(?:kg|KG|ml|mL|GB|TB|W|V)",  # 45L 之类容量/功率写法
    r"[0-9]{1,3}\s?(?:L|l)\b",
    r"[0-9]{1,2}\s?畳", r"[0-9]{2,3}\s?インチ",
    r"[0-9]{2,3}\s?(?:cm|mm)\b",
]

def valid_model(m):
    """是否是可用于精确匹配的型号/规格；年份、范围描述不算"""
    if not m: return False
    s = str(m).strip()
    if len(s) < 3 or len(s) > 32: return False
    if re.search(r"\d\s*[〜~～]\s*\d", s): return False      # 80〜90 这种范围
    if re.search(r"台|程度|くらい|前後|サイズ$|など|系$|前後", s): return False
    if re.fullmatch(r"(19|20)[0-9]{2}", s):     # 纯年份
        return False
    return any(re.search(p, s) for p in MODEL_RES)

def save_json(name, obj):
    p = os.path.join(DATA, name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    return p


_CONFIG_CACHE = None


def load_config():
    """读地区配置：优先 config.json（个人，不进 git），没有则用 config.example.json（模板）。

    源码里不含任何真实地址——地区/城市/距离阈值全来自配置文件。
    结果缓存一次，多次调用只读一遍。"""
    global _CONFIG_CACHE
    if _CONFIG_CACHE is not None:
        return _CONFIG_CACHE
    for name in ("config.json", "config.example.json"):
        p = os.path.join(ROOT, name)
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f:
                    cfg = json.load(f)
                if name == "config.example.json":
                    print("提示：未找到 config.json，正在用示例配置 config.example.json。"
                          "要抓自己的城市，请复制它改名为 config.json 再编辑。")
                _CONFIG_CACHE = _finalize(cfg)
                return _CONFIG_CACHE
            except Exception as e:
                print(f"{name} 读取出错（{e}）")
    raise SystemExit("找不到 config.json / config.example.json，无法确定抓取地区。")


def _finalize(cfg):
    """若配了 center + radius_km，自动用 geo 算周边 cities/regions；否则用手工给的 cities/regions。"""
    cfg = dict(cfg)
    if cfg.get("center") and not cfg.get("cities"):
        import geo
        g = geo.resolve(cfg["center"], cfg.get("radius_km", 10))
        cfg["cities"] = g["cities"]
        cfg["regions"] = g["regions"]
    return cfg


def setup_logging():
    """配置日志：写 logs/YYYY-MM-DD.log + 屏幕（stdout）。幂等，重复调用不重复加 handler。

    屏幕输出（StreamHandler）让面板/命令行照常看到进度；
    文件（FileHandler，每天一个）让定时任务无人值守时事后可查。"""
    root = logging.getLogger()
    if getattr(setup_logging, "_done", False):
        return
    setup_logging._done = True
    root.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%H:%M:%S")
    logdir = os.path.join(ROOT, "logs")
    os.makedirs(logdir, exist_ok=True)
    fh = logging.FileHandler(os.path.join(logdir, time.strftime("%Y-%m-%d") + ".log"),
                             encoding="utf-8")
    fh.setFormatter(fmt)
    root.addHandler(fh)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    root.addHandler(sh)
    return logdir
