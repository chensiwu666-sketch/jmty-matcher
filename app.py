# -*- coding: utf-8 -*-
"""本地控制面板：浏览器里点「开始搜索」就跑完整流程，跑完直接看报告。
用法：双击 启动面板.bat  （或 py -3 app.py）
"""
import os, sys, json, time, threading, subprocess, webbrowser, logging
from flask import Flask, request, jsonify, send_file, Response
from jmty import setup_logging

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = 8765
PY = sys.executable

app = Flask(__name__)
setup_logging()
STATE = {"running": False, "done": False, "ok": None, "log": [], "stats": None,
         "limit": 36, "mode": "list", "round": 0, "started": None, "finished": None}

# 三种缓存策略：
#   cache = 全部用缓存（几秒跑完，但结果和上次完全一样）
#   list  = 只重抓求购列表页（能拿到这段时间的新帖，出售帖缓存保留）← 按钮默认
#   all   = 清空整个 cache（连出售帖详情页都重抓，最慢最彻底）
MODE_LABEL = {"cache": "直接用缓存", "list": "刷新求购列表（新数据）", "all": "清空全部缓存重新抓"}

PAGE = r"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ジモティー 求購マッチング・面板</title>
<style>
:root{--line:#e5e7eb;--ink:#111827;--muted:#6b7280;--brand:#0f766e}
*{box-sizing:border-box}
body{margin:0;background:#f6f7f9;color:var(--ink);font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:900px;margin:0 auto;padding:32px 20px 60px}
h1{font-size:20px;margin:0 0 6px}
.sub{color:var(--muted);font-size:13px;margin-bottom:22px}
.panel{background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px;margin-bottom:16px}
label{font-size:13px;color:#374151;display:inline-flex;align-items:center;gap:8px;margin-right:18px}
input[type=number]{width:80px;padding:6px 8px;border:1px solid var(--line);border-radius:8px;font:inherit}
select{padding:6px 8px;border:1px solid var(--line);border-radius:8px;font:inherit;background:#fff}
button{font:inherit;border-radius:9px;border:1px solid var(--line);background:#fff;padding:9px 16px;cursor:pointer}
button.primary{background:var(--brand);border-color:var(--brand);color:#fff;font-weight:600;padding:10px 22px}
button:disabled{opacity:.45;cursor:not-allowed}
button.link{background:#ecfdf5;border-color:#a7f3d0;color:#065f46;font-weight:600}
#log{background:#0f172a;color:#cbd5e1;border-radius:10px;padding:14px 16px;height:280px;overflow:auto;
  font:12px/1.6 ui-monospace,Menlo,Consolas,monospace;white-space:pre-wrap}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}
.chip{background:#f3f4f6;border:1px solid var(--line);border-radius:999px;padding:4px 11px;font-size:12px}
.chip b{color:#111}
.badge{display:inline-block;font-size:12px;padding:2px 9px;border-radius:999px;background:#fef3c7;color:#92400e;border:1px solid #fde68a}
.badge.ok{background:#ecfdf5;color:#065f46;border-color:#a7f3d0}
.badge.err{background:#fef2f2;color:#991b1b;border-color:#fecaca}
.row{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
ul.tips{margin:8px 0 0;padding-left:20px;color:#4b5563;font-size:13px}
</style></head>
<body><div class="wrap">
<h1>ジモティー 求購 × 最低価 マッチング</h1>
<div class="sub">点下面的按钮抓取求购帖、匹配站内最低价出售帖，跑完自动生成可交互报告。</div>

<div class="panel">
  <div class="row">
    <label>处理条数 <input id="limit" type="number" value="36" min="5" max="95"></label>
    <label>数据来源
      <select id="mode">
        <option value="list" selected>刷新求购列表（拿新帖，推荐）</option>
        <option value="cache">直接用缓存（最快，结果不变）</option>
        <option value="all">清空全部缓存重新抓（最慢最彻底）</option>
      </select></label>
    <button id="go" class="primary">开始搜索</button>
    <span id="badge" class="badge">待运行</span>
  </div>
  <div style="color:#6b7280;font-size:12px;margin-top:10px">
    「刷新求购列表」只重抓 jmty 的求购列表页，已抓过的出售帖详情继续用缓存 → 每次都有一批新帖，又不会被站点限速。
  </div>
  <div class="chips" id="chips" style="display:none"></div>
</div>

<div class="panel">
  <div style="font-size:13px;color:#6b7280;margin-bottom:8px">运行日志</div>
  <div id="log">准备就绪。</div>
  <div class="row" style="margin-top:14px">
    <button id="open" class="link" disabled>查看结果报告 →</button>
  </div>
</div>

<div class="panel">
  <div style="font-weight:600;margin-bottom:6px">它做了什么</div>
  <ul class="tips">
    <li>抓 jmty.jp「買いたい/ください」，按 config.json 里配置的城市周边筛</li>
    <li>用 DeepSeek 抽商品名 / 搜索词 / 型号 / 是否急件（每次约 0.01 元）</li>
    <li>站内搜最低价，排除「只能自取」，运费计入总价，取最便宜 3 条</li>
    <li>剔除骗局红旗、时间冲突、超出买家预算的条目</li>
    <li>跑完打开报告后，报告页右上角的「立即重新搜索一轮」＝ 不用回面板，按下就再跑一轮，页面自己刷新</li>
  </ul>
</div>

<script>
let timer=null;
const el = id=>document.getElementById(id);
function setBadge(t,cls){ const b=el('badge'); b.textContent=t; b.className='badge '+(cls||''); }
function pushLog(lines){
  const box=el('log');
  if(!lines.length) return;
  box.textContent = lines.join('\n');
  box.scrollTop = box.scrollHeight;
}
async function poll(){
  const r = await fetch('/api/status'); const d = await r.json();
  pushLog(d.log||[]);
  if(d.stats){
    el('chips').style.display='flex';
    const s=d.stats;
    el('chips').innerHTML =
      `<span class="chip">求购帖 <b>${s.total}</b></span>`+
      `<span class="chip">A 明确型号 <b>${s.A}</b></span>`+
      `<span class="chip">B 模糊需求 <b>${s.B}</b></span>`+
      `<span class="chip">已剔除 <b>${s.excluded}</b></span>`+
      `<span class="chip">匹配出售帖 <b>${s.matches}</b></span>`+
      `<span class="chip">写明可邮寄 <b>${s.ship_known}</b></span>`;
  }
  if(d.running){
    const sec = d.started ? Math.round(Date.now()/1000 - d.started) : 0;
    setBadge(`第 ${d.round||1} 轮运行中 ${sec}s`, '');
  }
  else if(d.done){
    clearInterval(timer); timer=null;
    el('go').disabled=false; el('go').textContent='再跑一次';
    if(d.ok){ setBadge(`完成（第 ${d.round||1} 轮）`,'ok'); el('open').disabled=false; }
    else { setBadge('出错，看日志','err'); }
  }
}
el('go').onclick = async ()=>{
  el('go').disabled=true; el('open').disabled=true;
  el('chips').style.display='none'; el('log').textContent='启动中…';
  setBadge('运行中…','');
  const body={limit: parseInt(el('limit').value||'36',10), mode: el('mode').value};
  const r = await fetch('/api/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const d = await r.json();
  if(!d.ok){ setBadge(d.msg||'启动失败','err'); el('go').disabled=false; return; }
  if(timer) clearInterval(timer);
  timer = setInterval(poll, 1200); poll();
};
el('open').onclick = ()=> window.open('/report','_blank');
poll();
</script>
</div></body></html>"""


def run_step(script, arg=None, extra_env=None):
    cmd = [PY, os.path.join(ROOT, script)] + ([str(arg)] if arg is not None else [])
    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    if extra_env: env.update(extra_env)
    p = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         env=env, text=True, encoding="utf-8", errors="replace", bufsize=1)
    for line in p.stdout:
        STATE["log"].append(line.rstrip())
        logging.info(line.rstrip())
        if len(STATE["log"]) > 400: STATE["log"] = STATE["log"][-400:]
    p.wait()
    return p.returncode


def drop_cache(mode):
    """按策略清缓存，返回删掉的文件数。只删该删的，别把出售帖详情页一起丢掉（那是几分钟的抓取）。"""
    c = os.path.join(ROOT, "cache")
    if not os.path.isdir(c):
        return 0
    n = 0
    for fn in os.listdir(c):
        if mode == "all" or (mode == "list" and fn.startswith("buy_")):
            try:
                os.remove(os.path.join(c, fn)); n += 1
            except OSError:
                pass
    return n


def pipeline(limit, mode, rnd=1):
    STATE.update(running=True, done=False, ok=None, log=[], stats=None,
                 limit=limit, mode=mode, round=rnd, started=time.time(), finished=None)
    try:
        if mode != "cache":
            n = drop_cache(mode)
            STATE["log"].append(f"缓存策略：{MODE_LABEL.get(mode, mode)}（清掉 {n} 个缓存文件）")
        else:
            STATE["log"].append("缓存策略：直接用缓存（结果会和上次一模一样）")
        if mode == "list":
            STATE["log"].append("过期规则：求购列表每次重抓；出售帖检索 6 小时；帖子详情 3 天。")
        for st, arg in [("stage1_wanted.py", 3), ("stage2_keywords.py", limit),
                        ("stage3_match.py", limit), ("stage4_html.py", None)]:
            STATE["log"].append(f"\n=== {st} ===")
            rc = run_step(st, arg, {"JMTY_CACHE_MODE": mode})
            if rc != 0:
                STATE["log"].append(f"{st} 失败（exit {rc}）")
                STATE.update(running=False, done=True, ok=False, finished=time.time())
                return
        p = os.path.join(ROOT, "data", "results.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                results = json.load(f)
            STATE["log"].append(f"results.json 共 {len(results)} 条")
            try:
                import db
                rid = db.save_round(results)
                STATE["log"].append(f"历史已入库（run #{rid}）")
            except Exception as e:
                STATE["log"].append(f"历史入库失败（不影响主流程）：{e}")
        STATE["log"].append(f"\n全部完成（耗时 {time.time()-STATE['started']:.0f}s），可以打开报告。")
        STATE.update(running=False, done=True, ok=True, finished=time.time())
        STATE["stats"] = read_stats()
    except Exception as e:
        STATE["log"].append(f"异常：{e}")
        STATE.update(running=False, done=True, ok=False, finished=time.time())


def read_stats():
    p = os.path.join(ROOT, "report.html")
    if not os.path.exists(p):
        return None
    html = open(p, encoding="utf-8").read()
    key = "const DATA = "
    i = html.find(key)
    if i < 0: return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(html[i + len(key):])
        return obj.get("stats")
    except Exception:
        return None


@app.after_request
def add_cors(resp):
    """报告页可能是直接双击 report.html（file://）打开的，跨源读写接口要放行。"""
    if request.path.startswith("/api/"):
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


@app.route("/")
def index():
    return Response(PAGE, mimetype="text/html")


@app.route("/api/start", methods=["POST", "OPTIONS"])
def start():
    if request.method == "OPTIONS":
        return ("", 204)
    if STATE["running"]:
        return jsonify(ok=False, msg="已经在跑了", round=STATE["round"])
    d = request.get_json(silent=True, force=True) or {}
    try:
        limit = int(d.get("limit", 36))
    except (TypeError, ValueError):
        limit = 36
    limit = max(5, min(95, limit))
    # 兼容旧参数 fresh=true
    mode = d.get("mode") or ("all" if d.get("fresh") else "list")
    if mode not in MODE_LABEL:
        mode = "list"
    # 轮次在启动这一刻就定下来，前端马上去读 /api/status 也能看到正确的轮数
    rnd = (STATE.get("round") or 0) + 1
    STATE["round"] = rnd
    threading.Thread(target=pipeline, args=(limit, mode, rnd), daemon=True).start()
    return jsonify(ok=True, limit=limit, mode=mode, round=rnd)


@app.route("/api/status")
def status():
    now = time.time()
    if STATE["running"] and STATE["started"]:
        elapsed = round(now - STATE["started"])
    elif STATE["started"] and STATE["finished"]:
        elapsed = round(STATE["finished"] - STATE["started"])
    else:
        elapsed = 0
    return jsonify(running=STATE["running"], done=STATE["done"], ok=STATE["ok"],
                   log=STATE["log"][-200:], stats=STATE["stats"],
                   round=STATE["round"], mode=STATE["mode"], limit=STATE["limit"],
                   started=STATE["started"], finished=STATE["finished"], elapsed=elapsed)


@app.route("/report")
def report():
    p = os.path.join(ROOT, "report.html")
    if not os.path.exists(p):
        return "还没有报告，先点「开始搜索」。", 404
    return send_file(p)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        PORT = int(sys.argv[1])
    if not os.environ.get("JMTY_NO_BROWSER"):
        threading.Timer(1.2, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}/")).start()
    print(f"控制面板: http://127.0.0.1:{PORT}/   (Ctrl+C 退出)")
    try:
        app.run(host="127.0.0.1", port=PORT, debug=False, use_reloader=False)
    except OSError as e:
        # 端口被占：多半是上一个面板窗口还开着
        print(f"\n启动失败：{PORT} 端口已被占用（{e}）。")
        print("可能已经有一个面板窗口在跑 —— 直接用浏览器打开上面那个地址就行；")
        print("要重开就先把旧的黑窗口关掉，再双击 启动面板.bat。")
        input("按回车退出...")
