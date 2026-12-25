<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{
  --bg:#f6f7f9; --card:#fff; --ink:#1c1f23; --muted:#6b7280; --line:#e5e7eb;
  --a:#0f766e; --b:#7c3aed; --warn:#b45309; --bad:#b91c1c; --good:#047857;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Hiragino Sans","Noto Sans JP","Microsoft YaHei",sans-serif;
  font-size:14px;line-height:1.55}
header{background:#fff;border-bottom:1px solid var(--line);padding:20px 24px 14px;
  box-shadow:inset 0 3px 0 var(--a)}
h1{font-size:20px;margin:0 0 6px;font-weight:700;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:12px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.chip{background:#fff;border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:12px;color:#374151;
  box-shadow:0 1px 1px rgba(16,24,40,.03)}
.chip b{font-weight:700;color:#111}
.rerun{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:12px}
.rbtn{font:inherit;font-size:13px;font-weight:650;color:#fff;background:var(--a);border:1px solid var(--a);
  border-radius:8px;padding:8px 14px;cursor:pointer;display:inline-flex;align-items:center;gap:7px}
.rbtn:hover{background:#0d5f59}
.rbtn:disabled{opacity:.55;cursor:progress}
.rbtn .spin{width:12px;height:12px;border-radius:50%;border:2px solid rgba(255,255,255,.45);
  border-top-color:#fff;display:none;animation:sp .8s linear infinite}
.rbtn.busy .spin{display:inline-block}
@keyframes sp{to{transform:rotate(360deg)}}
.rstat{font-size:12px;color:var(--muted)}
.rstat.err{color:var(--bad)}
.rstat.ok{color:var(--good)}
.rstat a{color:#2563eb;text-decoration:none}
nav{display:flex;gap:4px;padding:0 24px;background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
nav button{background:none;border:0;border-bottom:2px solid transparent;padding:12px 14px;font-size:14px;
  color:var(--muted);cursor:pointer;font-family:inherit}
nav button.on{color:#111;border-bottom-color:#111;font-weight:650}
.toolbar{display:flex;flex-wrap:wrap;gap:14px;align-items:center;padding:14px 24px}
.toolbar input[type=search]{flex:1 1 240px;max-width:340px;padding:7px 11px;border:1px solid var(--line);
  border-radius:8px;font-size:13px;font-family:inherit;background:#fff}
.toolbar select{padding:7px 9px;border:1px solid var(--line);border-radius:8px;background:#fff;font-size:13px;font-family:inherit}
.toolbar label{font-size:13px;color:#374151;display:flex;align-items:center;gap:6px;cursor:pointer}
main{padding:0 24px 60px;max-width:1180px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;margin-bottom:14px;overflow:hidden;
  border-left:4px solid var(--a);box-shadow:0 1px 2px rgba(16,24,40,.04);transition:box-shadow .18s ease}
.card.gB{border-left-color:var(--b)}
.card:hover{box-shadow:0 8px 22px rgba(16,24,40,.10)}
.chead{padding:14px 16px 10px;display:flex;gap:10px;align-items:flex-start;flex-wrap:wrap}
.idx{font-size:12px;color:var(--muted);background:#f3f4f6;border-radius:6px;padding:2px 7px;flex:0 0 auto}
.ctitle{font-size:15px;font-weight:650;flex:1 1 420px;min-width:0}
.ctitle a{color:inherit;text-decoration:none}
.ctitle a:hover{text-decoration:underline}
.tag{font-size:11px;padding:2px 8px;border-radius:999px;border:1px solid;white-space:nowrap}
.tA{color:var(--a);border-color:#99f6e4;background:#f0fdfa}
.tB{color:var(--b);border-color:#ddd6fe;background:#f5f3ff}
.tUrg{color:var(--bad);border-color:#fecaca;background:#fef2f2}
.tModel{color:#334155;border-color:#cbd5e1;background:#f1f5f9;font-family:ui-monospace,Menlo,monospace}
.tShip{color:var(--good);border-color:#a7f3d0;background:#ecfdf5}
.tUnk{color:var(--warn);border-color:#fde68a;background:#fffbeb}
.tNew{color:#7c3aed;border-color:#ddd6fe;background:#f5f3ff}
.tDown{color:var(--good);border-color:#a7f3d0;background:#ecfdf5}
.tUp{color:var(--bad);border-color:#fecaca;background:#fef2f2}
.tFlat{color:#64748b;border-color:#e2e8f0;background:#f8fafc}
.cmeta{padding:0 16px 12px;color:var(--muted);font-size:12px;display:flex;flex-wrap:wrap;gap:14px}
.cmeta b{color:#111;font-weight:600}
.mrow{display:grid;grid-template-columns:26px minmax(0,1fr) 132px 82px;gap:12px;align-items:center;
  padding:10px 16px;border-top:1px solid #f1f2f4}
.mrow:hover{background:#fafafa}
.rank{font-size:11px;color:#fff;background:#94a3b8;border-radius:50%;width:20px;height:20px;
  display:flex;align-items:center;justify-content:center;font-weight:700}
.rank.r1{background:#0f766e}
.mtitle{font-size:13px;min-width:0;overflow-wrap:anywhere}
.mtitle a{color:#111;text-decoration:none}
.mtitle a:hover{text-decoration:underline}
.mtitle .ext{color:#2563eb;font-size:12px;margin-left:6px;text-decoration:none}
.mtitle .note{display:block;color:var(--muted);font-size:11px;margin-top:2px}
.price{text-align:right;font-variant-numeric:tabular-nums}
.price .p{font-weight:700;font-size:14px;white-space:nowrap}
.price .s{color:var(--muted);font-size:11px;white-space:nowrap}
.diff{text-align:right;font-variant-numeric:tabular-nums;font-weight:700;font-size:13px;white-space:nowrap}
.diff.pos{color:var(--good)} .diff.neg{color:var(--bad)} .diff.na{color:#9ca3af;font-weight:400}
.wantlink{font-size:12px}
.wantlink a{color:#2563eb;text-decoration:none}
.snippet{margin:2px 16px 12px;color:#6b7280;font-size:12px;background:#fafafa;border-radius:8px;padding:8px 10px;
  white-space:pre-wrap;max-height:92px;overflow:auto}
.exrow{border-top:1px solid #f1f2f4;padding:12px 16px;display:flex;gap:12px;flex-wrap:wrap;align-items:baseline}
.exrow .why{color:var(--bad);font-size:12px}
.exrow .sub2{color:var(--muted);font-size:12px}
details{margin-left:auto}
details summary{cursor:pointer;color:#2563eb;font-size:12px;list-style:none}
details summary::-webkit-details-marker{display:none}
details ul{margin:8px 0 0;padding-left:18px;color:#4b5563;font-size:12px}
details li{margin:4px 0}
details a{color:#2563eb;text-decoration:none}
.empty{padding:40px;text-align:center;color:var(--muted)}
.doc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:20px 24px;max-width:860px}
.doc h2{font-size:15px;margin:18px 0 8px}
.doc h2:first-child{margin-top:0}
.doc ul{padding-left:20px;margin:6px 0}
.doc li{margin:5px 0}
.doc code{background:#f3f4f6;border-radius:4px;padding:1px 5px;font-size:12px}
.doc .warn{background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:10px 12px;margin:10px 0;font-size:13px}
@media (max-width:760px){
  .mrow{grid-template-columns:22px minmax(0,1fr) 120px;grid-auto-rows:auto}
  .diff{grid-column:2/4;text-align:left}
  main{padding:0 12px 40px} header,nav,.toolbar{padding-left:12px;padding-right:12px}
}
</style>
</head>
<body>
<header>
  <h1>ジモティー 求購 × 最低価マッチング <span style="font-weight:400;color:#6b7280;font-size:13px">demo・可一键重跑</span></h1>
  <div class="sub" id="subline"></div>
  <div class="chips" id="chips"></div>
  <div class="rerun">
    <button id="rerun" class="rbtn"><span class="spin"></span><span id="rlabel">↻ 立即重新搜索一轮</span></button>
    <span id="rstat" class="rstat">按下 = 立刻重抓求购列表、重跑匹配，跑完本页自动刷新（出售帖详情沿用缓存，几秒到几分钟）。</span>
  </div>
</header>
<nav>
  <button data-tab="A" class="on">A 明确型号</button>
  <button data-tab="B">B 模糊需求</button>
  <button data-tab="X">已剔除</button>
  <button data-tab="D">说明与方法</button>
</nav>
<div class="toolbar" id="toolbar">
  <input type="search" id="q" placeholder="搜索：品名 / 型号 / 城市">
  <select id="sort">
    <option value="diff">按价差排序</option>
    <option value="total">按最低总价</option>
    <option value="time">按发布时间</option>
  </select>
  <label><input type="checkbox" id="onlyShip"> 只看已写明可邮寄</label>
  <label><input type="checkbox" id="onlyProfit"> 只看有正价差</label>
</div>
<main id="list"></main>

<script>
const DATA = __DATA__;
// 记住上次看的标签页（重新搜索会自动刷新这一页，刷完还停在原标签）
let savedTab = null;
try { savedTab = localStorage.getItem('jmty_tab'); } catch(e) {}
const S = {tab: (savedTab && ['A','B','X'].includes(savedTab)) ? savedTab : 'A',
           q:'', sort:'diff', onlyShip:false, onlyProfit:false};

function fmtYen(v){ return v==null ? '—' : v.toLocaleString('ja-JP')+'円'; }
function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
function fmtT(created){
  if(!created) return '—';
  const [m,d] = created.split('/').map(Number);
  const now = new Date();
  let y = now.getFullYear();
  if(m > now.getMonth()+1) y -= 1;
  return `${y}/${m}/${d}`;
}

function statChips(){
  const s = DATA.stats;
  const items = [
    ['求购帖', s.total], ['A 明确型号', s.A], ['B 模糊需求', s.B],
    ['已剔除', s.excluded], ['匹配出售帖', s.matches], ['其中写明可邮寄', s.ship_known]
  ];
  document.getElementById('chips').innerHTML = items.map(([k,v])=>`<span class="chip">${k} <b>${v}</b></span>`).join('');
  document.getElementById('subline').textContent =
    `生成时间 ${s.generated} · 范围：${(DATA.cities||[]).slice(0,4).join('・')}等 ${(DATA.cities||[]).length} 城 · 数据源 jmty.jp`;
}

function matchRow(m, i){
  const diffCls = m.diff==null ? 'na' : (m.diff>=0?'pos':'neg');
  const diffTxt = m.diff==null ? '无预算' : (m.diff>=0?'+':'')+fmtYen(m.diff);
  const shipTag = m.ship_known
      ? `<span class="tag tShip">${esc(m.ship_note)}</span>`
      : `<span class="tag tUnk">需确认邮寄</span>`;
  return `<div class="mrow">
    <div class="rank ${i===0?'r1':''}">${i+1}</div>
    <div class="mtitle">
      <a href="${esc(m.url)}" target="_blank" rel="noopener">${esc(m.title)}</a><a class="ext" href="${esc(m.url)}" target="_blank" rel="noopener">原帖↗</a>
      <span class="note">${esc(m.city)}${m.created?' ・ '+fmtT(m.created):''} ・ 相似度 ${m.score}${
        (m.age_days!=null && m.age_days>45)?' ・ <span style="color:#b45309">发布已 '+m.age_days+' 天，可能已成交</span>':''}</span>
      <span class="note">${shipTag}</span>
    </div>
    <div class="price"><div class="p">${fmtYen(m.total)}</div>
      <div class="s">商品 ${fmtYen(m.price)} + 运费 ${fmtYen(m.ship)}</div></div>
    <div class="diff ${diffCls}">${diffTxt}</div>
  </div>`;
}

function histTag(r){
  if (r.prev_min == null) return '<span class="tag tNew">新</span>';
  if (r.hist_diff == null) return '';
  if (r.hist_diff < 0) return '<span class="tag tDown">↘ 跌 ' + fmtYen(-r.hist_diff) + '</span>';
  if (r.hist_diff > 0) return '<span class="tag tUp">↗ 涨 ' + fmtYen(r.hist_diff) + '</span>';
  return '<span class="tag tFlat">持平</span>';
}

function card(r, idx){
  const g = r.group==='A' ? 'A' : 'B';
  const budget = r.budget==null ? '买家未标价' : (r.budget===0?'希望無料':fmtYen(r.budget));
  return `<div class="card gB" style="${g==='A'?'border-left-color:var(--a)':'border-left-color:var(--b)'}">
    <div class="chead">
      <span class="idx">${idx}</span>
      <div class="ctitle"><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.title)}</a></div>
      <span class="tag ${g==='A'?'tA':'tB'}">${g==='A'?'明确型号':'模糊需求'}</span>
      ${r.urgent?'<span class="tag tUrg">买家急</span>':''}
      ${r.model?`<span class="tag tModel">${esc(r.model)}</span>`:''}
      ${histTag(r)}
    </div>
    <div class="cmeta">
      <span>商品：<b>${esc(r.item||'—')}</b></span>
      <span>城市：<b>${esc(r.city)}</b></span>
      <span>发布：<b>${fmtT(r.created)}</b></span>
      <span>买家预算：<b>${budget}</b></span>
      <span>搜索词：${esc((r.keywords||[]).join(' / '))}</span>
      <span class="wantlink"><a href="${esc(r.url)}" target="_blank" rel="noopener">求购原帖 ↗</a></span>
    </div>
    ${r.detail?`<div class="snippet">${esc(r.detail.slice(0,260))}</div>`:''}
    ${r.matches.map(matchRow).join('')}
  </div>`;
}

function exRow(r, idx){
  const ex = (r.excluded||[]).slice(0,6);
  return `<div class="card" style="border-left-color:#cbd5e1">
    <div class="exrow">
      <span class="idx">${idx}</span>
      <div style="flex:1 1 360px;min-width:0">
        <a href="${esc(r.url)}" target="_blank" rel="noopener" style="color:#111;text-decoration:none;font-weight:600">${esc(r.title)}</a>
        <div class="sub2">${esc(r.city)} ・ ${esc(r.item||'')} ${r.budget!=null?'・ 预算 '+fmtYen(r.budget):''}</div>
      </div>
      <div class="why">${esc((r.notes||[]).join('；') || '无可用匹配')}</div>
      ${ex.length?`<details><summary>查看被排除的 ${ex.length} 条</summary><ul>
        ${ex.map(e=>`<li><a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.title).slice(0,58)}</a> ・ ${e.price!=null?fmtYen(e.price):'—'} ・ <span style="color:#b91c1c">${esc(e.reason)}</span></li>`).join('')}
      </ul></details>`:''}
    </div>
  </div>`;
}

function docPage(){
  const s = DATA.stats;
  return `<div class="doc">
    <h2>这次跑了什么</h2>
    <ul>
      <li>抓取 jmty.jp ${(DATA.regions||[]).join('・')}「買いたい/ください」，按配置的 ${(DATA.cities||[]).length} 个城市周边筛出 <b>${s.total}</b> 条进入评估。</li>
      <li>剔除「高価買取・見積無料」等業者帖，以及“送东西”而不是“求购”的帖子。</li>
      <li>用 DeepSeek 抽取商品名 / 搜索词 / 型号 / 是否急件，再回站内搜出售帖。</li>
      <li>按相似度、是否只能自取、运费、时间冲突逐条判定，在命中的候选里取<b>含运费总价最低的 3 条</b>。</li>
      <li><b>选样只取 14 天内</b>的求购帖（更老的帖子基本已被满足），并按「8km 内优先 → 新帖优先 → 距离」排序，所以每天重跑，报告头部会换一批新帖。</li>
    </ul>
    <h2>判定规则</h2>
    <ul>
      <li><b>A 明确型号</b>：求购帖里出现型号或具体规格（WH-1000XM4、165/55R15、8畳、45L…），可以精确匹配。</li>
      <li><b>B 模糊需求</b>：「家具全般」「日用品」这类只有自然语言描述，只能近似匹配，必须人工确认。</li>
      <li><b>自取/面交</b>：只要帖子里写明手渡し・引取のみ，一律排除，不进结果。</li>
      <li><b>运费</b>：送料込み=0；写着可邮寄/着払い的，按品类估 600〜2500 日元并计入总价；<b>没写邮寄方式的</b>，保留但标黄色「需确认邮寄」，可用上面的勾选框过滤掉。</li>
      <li><b>时间冲突</b>：买家写「至急/今日中」而卖家写「来週発送/入荷待ち」→ 直接剔除。</li>
      <li><b>骗局红旗</b>：先払い・振込のみ・ギフトカード・LINE誘導・海外赴任 等出现在卖帖或求购帖 → 剔除。</li>
      <li><b>配件不算命中</b>：卖的是ケーブル・ケース・フィルム・説明書・ポーチ这类周边（而买家自己没说要配件）→ 剔除。曾经出现过「求购 3DSLL」匹配到「300 円充电线」，就是这条在兜。</li>
      <li><b>故障品不凑数</b>：标题或正文写着ジャンク・壊れてます・要修理，而买家没有明确说「ジャンク可／部品取り用」→ 剔除。（买家说“我的坏了想买新的”只算动机，不算想买坏的）</li>
      <li><b>价格远低于预算</b>（低于预算 30%，且预算 ≥3000 円）→ 剔除，多半是配件、仿品或标题党（300 円的“3DSLL”其实是根线）。</li>
      <li><b>排序</b>：发布新鲜度（14 天内 / 45 天内 / 更早）→ 相关度档 → 是否写明可邮寄 → 含运费总价。以前只按价格排，最便宜的那条（常常是配件或旧帖）永远第一。</li>
      <li><b>已成交的不要</b>：标题写着取引中・売約済・商談中 → 剔除。超过 45 天的帖子会标黄「发布已 N 天，可能已成交」，但仍然保留（说不定还在）。</li>
      <li><b>数据新鲜度</b>：求购列表每次重新抓；站内检索结果 6 小时内复用缓存；出售帖正文 3 天内复用。所以「最低价」最多是 6 小时前的快照，不是实时的。</li>
    </ul>
    <h2>已知局限（别当成结论用）</h2>
    <div class="warn">
      <b>1. ジモティー 的出售帖大多不写邮寄方式</b>，默认文化是当面手渡し。按「自取一律不考虑」这条规则，能真正落地的匹配会掉一大半——这不是程序没找到，而是这个平台本身几乎没有“可邮寄”的供给。<br>
      <b>2. 买家预算大多缺失</b>，所以“价差”多数算不出来，只能看“最低可买价”。<br>
      <b>3. 相似度是字符级的</b>：现在用对称 Dice 系数（2|A∩B|/(|A|+|B|)，0〜1），只看字面重合，不懂意思——型号一致很准，模糊需求仍会误配，B 区请当“候选线索”看（页面上显示的那个 0.x 就是它）。<br>
      <b>4. 没有做实时性校验</b>：帖子可能已经成交，点开链接才能确认。
    </div>
    <h2>页面右上角「↻ 立即重新搜索一轮」</h2>
    <ul>
      <li>按下 = 立刻开新一轮：重抓求购列表 → 重新抽关键词 → 重新匹配 → 重写这一页，跑完本页自动刷新到新结果。</li>
      <li>它只重抓「求购列表」和新的站内检索，已经抓过的出售帖详情页留在缓存里 → 比全量重抓快很多，也不会被 jmty 当成爬虫限速。</li>
      <li>要多跑几轮就多点几次；按钮变灰 + 转圈表示这一轮还在跑，跑完按钮恢复。</li>
      <li>前提：控制面板（双击 <code>启动面板.bat</code>）开着。面板没开会提示「连不上面板」，报告本身照样能离线看。</li>
      <li>想连出售帖详情一起丢掉重抓，用面板里的「清空全部缓存重新抓」；只想复看上次结果，用「直接用缓存」。</li>
    </ul>
    <h2>下一步可以加</h2>
    <ul>
      <li>把「可邮寄」换成主力数据源：メルカリ / Yahoo!フリマ（那边默认就是邮寄，才配得上你“不自取”的规则）。</li>
      <li>用駿河屋・ブックオフ的買取価格做保底价，自动算真实利润率。</li>
      <li>每天定时跑一次，只推新增的、且价差为正的条目。</li>
    </ul>
  </div>`;
}

function render(){
  const list = document.getElementById('list');
  const tb = document.getElementById('toolbar');
  if(S.tab==='D'){ tb.style.display='none'; list.innerHTML = docPage(); return; }
  tb.style.display='flex';

  if(S.tab==='X'){
    let rows = DATA.excluded.slice();
    if(S.q) rows = rows.filter(r=>((r.title||'')+(r.item||'')+(r.city||'')).toLowerCase().includes(S.q));
    list.innerHTML = rows.length ? rows.map((r,i)=>exRow(r,i+1)).join('') : '<div class="empty">没有符合条件的条目</div>';
    return;
  }

  let rows = (S.tab==='A'?DATA.A:DATA.B).slice();
  const q = S.q;
  if(q) rows = rows.filter(r=>((r.title||'')+(r.item||'')+(r.model||'')+(r.city||'')+((r.keywords||[]).join(' '))).toLowerCase().includes(q));
  if(S.onlyShip) rows = rows.map(r=>({...r, matches:r.matches.filter(m=>m.ship_known)})).filter(r=>r.matches.length);
  if(S.onlyProfit) rows = rows.filter(r=>(r.best_diff||0)>0);

  if(S.sort==='diff') rows.sort((a,b)=>(b.best_diff??-1e9)-(a.best_diff??-1e9));
  if(S.sort==='total'){
    const mt = r=>Math.min(...r.matches.map(m=>m.total??9e9));
    rows.sort((a,b)=>mt(a)-mt(b));
  }
  if(S.sort==='time') rows.sort((a,b)=>String(b.created||'').localeCompare(String(a.created||''),undefined,{numeric:true}));

  list.innerHTML = rows.length ? rows.map((r,i)=>card(r,i+1)).join('') : '<div class="empty">没有符合条件的条目</div>';
}

document.querySelectorAll('nav button').forEach(b=>{
  b.classList.toggle('on', b.dataset.tab === S.tab);
  b.onclick = ()=>{
    document.querySelectorAll('nav button').forEach(x=>x.classList.remove('on'));
    b.classList.add('on'); S.tab = b.dataset.tab;
    try { localStorage.setItem('jmty_tab', S.tab); } catch(e) {}
    render();
  };
});
document.getElementById('q').oninput = e=>{ S.q = e.target.value.trim().toLowerCase(); render(); };
document.getElementById('sort').onchange = e=>{ S.sort = e.target.value; render(); };
document.getElementById('onlyShip').onchange = e=>{ S.onlyShip = e.target.checked; render(); };
document.getElementById('onlyProfit').onchange = e=>{ S.onlyProfit = e.target.checked; render(); };

/* ---------------- 立即重新搜索一轮 ----------------
   报告页可能是双击打开（file://），也可能由面板 /report 提供。前者要打绝对地址；
   面板已经给 /api/* 加了 CORS 头，所以两种打开方式都能驱动同一轮搜索。 */
const API = (location.protocol === 'file:') ? 'http://127.0.0.1:8765' : '';
const RUN = {busy:false, timer:null};

function rShow(msg, cls, plain){
  const s = document.getElementById('rstat');
  if(plain) s.textContent = msg; else s.innerHTML = msg;
  s.className = 'rstat' + (cls ? ' ' + cls : '');
}
function rBusy(on){
  const b = document.getElementById('rerun');
  b.disabled = on;
  b.classList.toggle('busy', on);
  document.getElementById('rlabel').textContent = on ? '正在搜索…' : '↻ 立即重新搜索一轮';
}

async function rerunPoll(){
  let d;
  try {
    d = await (await fetch(API + '/api/status', {cache:'no-store'})).json();
  } catch(e){
    clearInterval(RUN.timer); RUN.timer = null; RUN.busy = false; rBusy(false);
    rShow('面板断开了（可能被关掉了），这一页保持原样。', 'err', true);
    return;
  }
  const log = (d.log || []).filter(x => x && x.trim());
  const last = (log.length ? log[log.length-1] : '').replace(/^=+|\s*=+$/g, '').trim();
  if(d.running){
    rShow(`第 ${d.round} 轮进行中 · ${d.elapsed||0}s · ${last.slice(0,70)}`, '', true);
    return;
  }
  clearInterval(RUN.timer); RUN.timer = null;
  if(d.done && d.ok){
    rShow(`第 ${d.round} 轮完成（${d.elapsed||0}s），正在刷新页面…`, 'ok', true);
    setTimeout(()=>location.reload(), 700);
    return;
  }
  RUN.busy = false; rBusy(false);
  if(d.done){
    rShow('这一轮出错了：' + (last.slice(0,80) || '看控制面板日志'), 'err', true);
  } else {
    rShow('面板里没有在跑的任务（可能刚重启过），再点一次按钮即可。', '', true);
  }
}

document.getElementById('rerun').onclick = async ()=>{
  if(RUN.busy) return;
  RUN.busy = true; rBusy(true); rShow('正在启动…', '', true);
  const limit = Math.min(95, Math.max(5, (DATA.stats && DATA.stats.total) || 36));
  try {
    const r = await fetch(API + '/api/start', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({limit, mode:'list'})
    });
    const d = await r.json();
    if(!d.ok && !/已经在跑/.test(d.msg || '')) throw new Error(d.msg || '启动失败');
    rShow(d.ok
      ? `已启动第 ${d.round} 轮（处理 ${d.limit} 条），正在重抓求购列表…`
      : '已有一轮在跑，等它结束再刷新…', '', true);
  } catch(e){
    RUN.busy = false; rBusy(false);
    rShow('连不上面板：先双击 <code>启动面板.bat</code> 打开面板，再点这个按钮。<br>' +
          '<a href="http://127.0.0.1:8765/" target="_blank">试着打开面板 →</a>', 'err');
    return;
  }
  if(RUN.timer) clearInterval(RUN.timer);
  RUN.timer = setInterval(rerunPoll, 1500);
  rerunPoll();
};

statChips(); render();
</script>
</body>
</html>
