# -*- coding: utf-8 -*-
"""SQLite 历史库：每轮结果追加入库，支持价格走势 / 新出现 / 跌价查询。

跑一轮后 save_round(results.json 的内容) 把结果追加进去；
同一件求购（url 唯一）跨轮只存一行，matches 每轮都记（带 run_id），
所以能查「这件货的最低总价怎么变」。纯标准库，无新依赖。"""
import os, sqlite3, datetime
from jmty import ROOT

DB_PATH = os.path.join(ROOT, "data", "history.db")


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with _conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            finished_at TEXT,
            total INTEGER, n_matches INTEGER, n_excluded INTEGER
        );
        CREATE TABLE IF NOT EXISTS wanted (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE,
            title TEXT, city TEXT, region TEXT,
            item TEXT, model TEXT, budget REAL,
            first_seen TEXT, last_seen TEXT
        );
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER REFERENCES runs(id),
            wanted_id INTEGER REFERENCES wanted(id),
            url TEXT, title TEXT, price REAL, total REAL,
            score REAL, age_days INTEGER, created TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_matches_wanted ON matches(wanted_id);
        CREATE INDEX IF NOT EXISTS idx_matches_run ON matches(run_id);
        """)
    return DB_PATH


def save_round(results, now=None):
    """把一轮结果（results.json 内容）入库。返回 run_id。"""
    now = now or datetime.datetime.now()
    iso = now.strftime("%Y-%m-%d %H:%M:%S")
    init_db()
    n_matches = n_excluded = 0
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO runs (finished_at, total, n_matches, n_excluded) VALUES (?,?,?,?)",
            (iso, len(results), 0, 0))
        run_id = cur.lastrowid
        for r in results:
            url = r.get("url")
            if not url:
                continue
            budget = r.get("llm_budget") if r.get("llm_budget") is not None else r.get("budget")
            c.execute("""
                INSERT INTO wanted (url, title, city, region, item, model, budget, first_seen, last_seen)
                VALUES (?,?,?,?,?,?,?,?,?)
                ON CONFLICT(url) DO UPDATE SET
                    last_seen=excluded.last_seen, title=excluded.title, city=excluded.city,
                    item=excluded.item, model=excluded.model, budget=excluded.budget
            """, (url, r.get("title"), r.get("city"), r.get("region"),
                  r.get("item"), r.get("model"), budget, iso, iso))
            wid = c.execute("SELECT id FROM wanted WHERE url=?", (url,)).fetchone()[0]
            ms = r.get("matches", [])
            for m in ms:
                c.execute("""
                    INSERT INTO matches (run_id, wanted_id, url, title, price, total, score, age_days, created)
                    VALUES (?,?,?,?,?,?,?,?,?)
                """, (run_id, wid, m.get("url"), m.get("title"), m.get("price"),
                      m.get("total"), m.get("score"), m.get("age_days"), m.get("created")))
                n_matches += 1
            if r.get("status") != "ok" or not ms:
                n_excluded += 1
        c.execute("UPDATE runs SET n_matches=?, n_excluded=? WHERE id=?",
                  (n_matches, n_excluded, run_id))
    return run_id


def last_two_runs():
    """最近两轮的 id + 时间。"""
    with _conn() as c:
        rows = c.execute("SELECT id, finished_at FROM runs ORDER BY id DESC LIMIT 2").fetchall()
    return [dict(x) for x in rows]


def price_history(wanted_url):
    """某件求购的跨轮最低总价走势。[{run_id, finished_at, min_total, n}, ...]"""
    with _conn() as c:
        rows = c.execute("""
            SELECT r.id as run_id, r.finished_at, MIN(m.total) as min_total, COUNT(m.id) as n
            FROM matches m JOIN runs r ON m.run_id = r.id
            WHERE m.wanted_id = (SELECT id FROM wanted WHERE url=?)
            GROUP BY m.run_id ORDER BY r.id
        """, (wanted_url,)).fetchall()
    return [dict(x) for x in rows]


def prev_round_mins(prev_run_id):
    """上一轮每件求购的最低总价。{url: min_total}"""
    with _conn() as c:
        rows = c.execute("""
            SELECT w.url, MIN(m.total) as min_total
            FROM matches m JOIN wanted w ON m.wanted_id = w.id
            WHERE m.run_id = ?
            GROUP BY w.id
        """, (prev_run_id,)).fetchall()
    return {r["url"]: r["min_total"] for r in rows}


def new_matches(run_id):
    """本轮新出现的出售帖（出售帖 url 在之前所有轮次都没见过）。"""
    with _conn() as c:
        rows = c.execute("""
            SELECT w.title as wanted_title, w.url as wanted_url,
                   m.title as sale_title, m.total, m.url as sale_url
            FROM matches m JOIN wanted w ON m.wanted_id = w.id
            WHERE m.run_id = ?
              AND m.url NOT IN (SELECT url FROM matches WHERE run_id < ?)
            ORDER BY m.total
        """, (run_id, run_id)).fetchall()
    return [dict(x) for x in rows]


def price_drops(run_id, prev_run_id):
    """最新一轮里，最低总价比上一轮更低（或上一轮没有、这轮新出现）的求购。"""
    with _conn() as c:
        rows = c.execute("""
            SELECT w.title as wanted_title, w.url as wanted_url,
                   MIN(CASE WHEN m.run_id=? THEN m.total END) as cur_min,
                   MIN(CASE WHEN m.run_id=? THEN m.total END) as prev_min
            FROM matches m JOIN wanted w ON m.wanted_id = w.id
            WHERE m.run_id IN (?, ?)
            GROUP BY w.id
            HAVING cur_min IS NOT NULL AND (prev_min IS NULL OR cur_min < prev_min)
            ORDER BY (prev_min IS NULL) DESC, cur_min
        """, (run_id, prev_run_id, run_id, prev_run_id)).fetchall()
    return [dict(x) for x in rows]
