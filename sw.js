/* 離線備援：只管「打開網頁」這一個請求。有網路時照常抓最新版，4 秒沒回應或沒訊號才用上次存的版本。匯率等其他資料不經過這裡。 */
var CACHE = 'krw-page-v1';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET' || req.mode !== 'navigate') return;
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
