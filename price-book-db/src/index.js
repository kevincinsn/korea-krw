// 共用比價本：三支手機共用的資料庫。讀寫都要密碼，其他人一律拒絕。
const SITE = 'https://kevincinsn.github.io', PAGE = SITE + '/korea-krw/';
const MAX_BODY = 200000, MAX_ITEMS = 200, MAX_ROWS = 20000, PAGE_ROWS = 400;
// 每種資料准許的欄位；其他欄位（照片、位置…）一律丟掉
const S = (n) => (v) => typeof v === 'string' && v.length <= n;
const N = (lo, hi) => (v) => typeof v === 'number' && isFinite(v) && v >= lo && v <= hi;
const RATE = (v) => v && typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length <= 4 && Object.keys(v).every((k) => 'vmxb'.includes(k) && k.length === 1 && Array.isArray(v[k]) && v[k].length === 2 && N(0.001, 1)(v[k][0]) && S(20)(v[k][1]));
const FIELDS = {
  p: { ko: S(80), zh: S(80), v: N(0, 100000), u: S(4), n: N(0, 500), cat: S(12), bc: (v) => typeof v === 'string' && /^\d{0,14}$/.test(v), del: N(0, 1) },
  s: { p: (v) => typeof v === 'string' && /^p_\w{1,60}$/.test(v), w: N(1, 1e8), sh: S(60), by: S(12), t: N(0, 1e14), r: RATE, dn: N(0, 100), dw: N(0, 1e8), del: N(0, 1) },
};
const head = (o) => ({ 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', ...o });
const cors = { 'Access-Control-Allow-Origin': SITE, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: head({ 'Content-Type': 'application/json; charset=utf-8', ...cors }) });
const sha = async (t) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map((b) => b.toString(16).padStart(2, '0')).join('');

let ready;
const init = (db) => (ready ||= db.batch([
  db.prepare('CREATE TABLE IF NOT EXISTS fam (one INTEGER PRIMARY KEY CHECK (one = 1), h TEXT NOT NULL, at INTEGER NOT NULL)'),
  db.prepare('CREATE TABLE IF NOT EXISTS seq (one INTEGER PRIMARY KEY CHECK (one = 1), n INTEGER NOT NULL)'),
  db.prepare('INSERT OR IGNORE INTO seq (one, n) VALUES (1, 0)'),
  db.prepare('CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, k TEXT NOT NULL, f TEXT NOT NULL, seq INTEGER NOT NULL)'),
  db.prepare('CREATE INDEX IF NOT EXISTS items_seq ON items (seq)'),
]).catch((e) => { ready = undefined; throw e; }));

// 只留准許的欄位；時間不准寫到未來，免得蓋掉別人之後的修改
function clean(x, now) {
  if (!x || typeof x.id !== 'string' || !/^[ps]_\w{1,60}$/.test(x.id) || (x.k !== 'p' && x.k !== 's') || x.id[0] !== x.k || !x.f || typeof x.f !== 'object') return null;
  const f = {};
  for (const n of Object.keys(FIELDS[x.k])) { const a = x.f[n]; if (Array.isArray(a) && a.length === 2 && N(0, 1e14)(a[1]) && FIELDS[x.k][n](a[0])) f[n] = [a[0], Math.min(a[1], now)]; }
  return Object.keys(f).length ? { id: x.id, k: x.k, f } : null;
}
// 每個欄位各自以較晚的為準，和手機端同一套規則
function merge(a, b) {
  let ch = false; const o = { ...a };
  for (const n of Object.keys(b)) { const x = b[n], c = o[n]; if (!c || x[1] > c[1] || (x[1] === c[1] && JSON.stringify(x[0]) > JSON.stringify(c[0]))) { o[n] = x; ch = true; } }
  return [o, ch];
}
async function put(db, x) {
  for (let i = 0; i < 6; i++) {                            // 有人同時寫同一筆就重讀再合併，不會互相蓋掉
    const old = await db.prepare('SELECT f, seq FROM items WHERE id = ?').bind(x.id).first();
    const bump = db.prepare('UPDATE seq SET n = n + 1 WHERE one = 1');
    if (!old) { const r = await db.batch([bump, db.prepare('INSERT OR IGNORE INTO items (id, k, f, seq) SELECT ?, ?, ?, n FROM seq WHERE one = 1').bind(x.id, x.k, JSON.stringify(x.f))]); if (r[1].meta.changes) return; continue; }
    const [f, ch] = merge(JSON.parse(old.f), x.f); if (!ch) return;
    const r = await db.batch([bump, db.prepare('UPDATE items SET f = ?, seq = (SELECT n FROM seq WHERE one = 1) WHERE id = ? AND seq = ?').bind(JSON.stringify(f), x.id, old.seq)]);
    if (r[1].meta.changes) return;
  }
  throw new Error('busy');
}
async function sync(req, db) {
  const m = /^Bearer ([A-Za-z0-9_-]{32,64})$/.exec(req.headers.get('Authorization') || '');
  if (!m) return json({ error: 'no' }, 401);
  await init(db);
  const fam = await db.prepare('SELECT h FROM fam WHERE one = 1').first();
  if (!fam || fam.h !== await sha(m[1])) return json({ error: 'no' }, 401);
  if (+(req.headers.get('Content-Length') || 0) > MAX_BODY) return json({ error: 'big' }, 413);
  const t = await req.text(); if (t.length > MAX_BODY) return json({ error: 'big' }, 413);
  let b; try { b = JSON.parse(t); } catch { return json({ error: 'bad' }, 400); }
  const since = N(0, 1e12)(b.since) ? Math.floor(b.since) : 0, items = Array.isArray(b.items) ? b.items.slice(0, MAX_ITEMS) : [], now = Date.now() + 60000;
  if (items.length) { const c = await db.prepare('SELECT COUNT(*) AS c FROM items').first(); if (c.c + items.length > MAX_ROWS) return json({ error: 'full' }, 507); }
  for (const x of items) { const y = clean(x, now); if (y) await put(db, y); }
  const { results } = await db.prepare('SELECT id, k, f, seq FROM items WHERE seq > ? ORDER BY seq LIMIT ?').bind(since, PAGE_ROWS + 1).all();
  const more = results.length > PAGE_ROWS, out = results.slice(0, PAGE_ROWS);
  return json({ items: out.map((r) => ({ id: r.id, k: r.k, f: JSON.parse(r.f) })), seq: out.length ? out[out.length - 1].seq : since, more });
}
const page = (body, status = 200) => new Response('<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>共用比價本</title><style>body{font:17px/1.7 -apple-system,sans-serif;max-width:480px;margin:0 auto;padding:32px 18px;color:#14213d}button{width:100%;min-height:58px;border:0;border-radius:14px;background:#c62f2f;color:#fff;font:800 19px -apple-system,sans-serif}</style>' + body + '</html>', { status, headers: head({ 'Content-Type': 'text/html; charset=utf-8', 'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self' " + SITE + "; frame-ancestors 'none'; base-uri 'none'", 'X-Frame-Options': 'DENY' }) });

async function claim(req, db) {                           // 只有第一個人能領密碼，領過就關
  if (req.headers.get('Origin') !== new URL(req.url).origin) return page('<h2>不能這樣開</h2>', 403);
  await init(db); const a = crypto.getRandomValues(new Uint8Array(32)), key = btoa(String.fromCharCode(...a)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  const r = await db.prepare('INSERT OR IGNORE INTO fam (one, h, at) VALUES (1, ?, ?)').bind(await sha(key), Date.now()).run();
  if (!r.meta.changes) return page('<h2>已經有人領過密碼</h2><p>請用收到的邀請連結加入。如果領的人不是你，請先不要用。</p>', 409);
  return new Response(null, { status: 303, headers: head({ Location: PAGE + '#join=' + key + '@' + new URL(req.url).host }) });
}
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    try {
      if (u.pathname === '/sync' && req.method === 'OPTIONS') return new Response(null, { status: 204, headers: head(cors) });
      if (u.pathname === '/sync' && req.method === 'POST') return await sync(req, env.DB);
      if (u.pathname === '/claim' && req.method === 'POST') return await claim(req, env.DB);
      if (u.pathname === '/' && req.method === 'GET') { await init(env.DB); const f = await env.DB.prepare('SELECT 1 AS x FROM fam WHERE one = 1').first(); return f ? page('<h2>共用比價本</h2><p>已經設定好了。請用收到的邀請連結加入。</p>') : page('<h2>共用比價本</h2><p>按下面的按鈕，產生共用密碼，並回到掃價格的網頁。只能按一次。</p><form method="post" action="/claim"><button>產生共用密碼</button></form>'); }
      return new Response('Not found', { status: 404, headers: head({}) });
    } catch (e) { return u.pathname === '/sync' ? json({ error: 'busy' }, 503) : page('<h2>暫時打不開</h2><p>等一下再試。</p>', 503); }
  },
};
