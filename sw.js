/* 離線備援：
   1. 「打開網頁」：有網路時照常抓最新版，4 秒沒回應或沒訊號才用上次存的版本。
   2. E-World 官網設施照片（file.eworld.kr）：看過或按過「先存照片」就存在這支手機的瀏覽器快取，沒訊號也能看。照片不放進程式庫。
   匯率等其他資料不經過這裡。 */
var CACHE = 'krw-page-v1';
var IMG = 'krw-ewimg-v1';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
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
  if (req.mode !== 'navigate') return;
  e.respondWith(new Promise(function (resolve) {
    var settled = false;
    function fromCache() { return caches.open(CACHE).then(function (c) { return c.match(req, { ignoreSearch: true }).then(function (r) { return r || c.match('./', { ignoreSearch: true }); }); }); }
    var timer = setTimeout(function () { fromCache().then(function (r) { if (r && !settled) { settled = true; resolve(r); } }); }, 4000);
    fetch(req).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(CACHE).then(function (c) { c.put(req, copy); }); }
      clearTimeout(timer); if (!settled) { settled = true; resolve(res); }
    }).catch(function () {
      clearTimeout(timer);
      fromCache().then(function (r) { if (!settled) { settled = true; resolve(r || Response.error()); } });
    });
  }));
});
