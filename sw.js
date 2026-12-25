/* 離線備援：
   1. 「打開網頁」：有網路時照常抓最新版，4 秒沒回應或沒訊號才用上次存的版本。只留一份，永遠是最後一次看到的新版。
   2. 地圖元件和提款機資料：第一次打開就存好，沒訊號時清單、比價、地圖標記照樣能用。
   3. 看過的地圖底圖：有網路用新的，沒訊號才用存過的（最多 500 張）。
   4. E-World 官網設施照片（file.eworld.kr）：看過或按過「先存照片」就存在這支手機的瀏覽器快取。照片不放進程式庫。
   開始日期、勾選、記下的標價存在別的地方（localStorage），這裡完全不碰。匯率也不經過這裡。 */
var CACHE = 'krw-page-v1', IMG = 'krw-ewimg-v1', LIB = 'krw-lib-v1', TILE = 'krw-tile-v1', TILE_MAX = 500, tileN = 0;
var OCR = new URL('ocr/', self.location).href, OCRC = 'krw-ocr-v1';
var HOME = new URL('./', self.location).href, ATM = new URL('data/atm.json', self.location).href;
var LEAF = ['https://unpkg.com/leaflet@1.9.4/dist/leaflet.js', 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'];
function keep(name, req, key) {
  return fetch(req).then(function (res) { if (!res || !res.ok) return; return caches.open(name).then(function (c) { return c.put(key, res); }); }).catch(function () {});
}
self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil(Promise.all([keep(CACHE, new Request(HOME, { cache: 'reload' }), HOME), keep(LIB, new Request(ATM, { cache: 'reload' }), ATM)]
    .concat(LEAF.map(function (u) { return keep(LIB, new Request(u, { mode: 'cors', credentials: 'omit' }), u); }))));
});
self.addEventListener('activate', function (e) {
  // 舊版會依網址各存一份，可能留下過期的頁面；只留首頁那一份
  e.waitUntil(caches.open(CACHE).then(function (c) {
    return c.match(HOME).then(function (h) {
      if (!h) return;
      return c.keys().then(function (ks) { return Promise.all(ks.map(function (k) { if (k.url !== HOME) return c.delete(k); })); });
    });
  }).catch(function () {}).then(function () { return self.clients.claim(); }));
});
function fromPage() { return caches.open(CACHE).then(function (c) { return c.match(HOME).then(function (r) { return r || c.match(HOME, { ignoreSearch: true }); }); }); }
// 先抓網路，太久或失敗才用存的
function netFirst(e, req, name, key, back) {
  e.respondWith(new Promise(function (resolve) {
    var settled = false;
    function done(r) { if (!settled) { settled = true; clearTimeout(timer); resolve(r); } }
    var timer = setTimeout(function () { back().then(function (r) { if (r) done(r); }); }, 4000);
    fetch(req).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); e.waitUntil(caches.open(name).then(function (c) { return c.put(key, copy); }).catch(function () {})); done(res); return; }
      back().then(function (r) { done(res && res.status < 500 ? res : r || res); });
    }).catch(function () { back().then(function (r) { done(r || Response.error()); }, function () { done(Response.error()); }); });
  }));
}
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url;
  try { url = new URL(req.url); } catch (x) { return; }
  if (url.hostname === 'file.eworld.kr' && req.destination === 'image') {
    e.respondWith(caches.open(IMG).then(function (c) {
      return c.match(req, { ignoreVary: true }).then(function (hit) {
        if (hit) return hit;
        return fetch(req).then(function (res) {
          if (res && (res.ok || res.type === 'opaque')) c.put(req, res.clone());
          return res;
        });
      });
    }));
    return;
  }
  if (LEAF.indexOf(req.url) >= 0) {
    e.respondWith(caches.open(LIB).then(function (c) {
      return c.match(req.url, { ignoreVary: true }).then(function (hit) {
        return hit || fetch(req).then(function (res) { if (res && res.ok) c.put(req.url, res.clone()); return res; });
      });
    }).catch(function () { return fetch(req); }));
    return;
  }
  if (url.hostname === 'tile.openstreetmap.org') {
    e.respondWith(fetch(req).then(function (res) {
      if (res && (res.ok || res.type === 'opaque')) {
        var copy = res.clone();
        e.waitUntil(caches.open(TILE).then(function (c) {
          return c.put(req.url, copy).then(function () {
            if (++tileN % 40) return;
            return c.keys().then(function (ks) { return Promise.all(ks.slice(0, Math.max(0, ks.length - TILE_MAX)).map(function (k) { return c.delete(k); })); });
          });
        }).catch(function () {}));
      }
      return res;
    }).catch(function () { return caches.open(TILE).then(function (c) { return c.match(req.url, { ignoreVary: true }); }).then(function (r) { return r || Response.error(); }); }));
    return;
  }
  // 掃價格的辨識工具：檔案不會變，存一次就好，沒訊號也能掃
  if (url.origin + url.pathname.replace(/[^\/]*$/, '') === OCR) {
    e.respondWith(caches.open(OCRC).then(function (c) {
      return c.match(req.url).then(function (hit) { return hit || fetch(req).then(function (res) { if (res && res.ok) c.put(req.url, res.clone()); return res; }); });
    }).catch(function () { return fetch(req); }));
    return;
  }
  if (url.origin + url.pathname === ATM) {
    netFirst(e, req, LIB, ATM, function () { return caches.open(LIB).then(function (c) { return c.match(ATM); }); });
    return;
  }
  if (req.mode !== 'navigate') return;
  if (url.origin + url.pathname !== HOME && url.pathname.slice(-11) !== '/index.html') return;
  // 主機允許瀏覽器沿用舊頁 10 分鐘，這裡每次都問有沒有新版
  netFirst(e, new Request(HOME, { cache: 'no-cache' }), CACHE, HOME, fromPage);
});
