/* أساسيات أمن المعلومات: عامل الخدمة للعمل دون إنترنت.
   يُولَّد sw.js من هذا القالب عند البناء (tools/build.py)، ويتغيّر اسم الذاكرة المؤقتة مع كل بناء،
   فيُثبَّت الإصدار الجديد في الخلفية عند أول اتصال ويظهر عند الفتح التالي. */
var CACHE = 'isf-1.12.0-eb906682b6';
var ASSETS = [
  './', './index.html', './manifest.webmanifest', './icon.svg',
  './icon-192.png', './icon-512.png', './icon-maskable-512.png', './icon-180.png'
].concat(["./l/01/", "./l/02/", "./l/03/", "./l/04/", "./l/05/", "./l/06/", "./l/07/", "./l/08/", "./l/09/", "./l/10/", "./l/11/", "./l/5.6/", "./l/5.12/", "./l/6.3/", "./l/6.5/", "./l/6.6/", "./l/7.5/", "./l/7.6/", "./l/8.2/", "./l/8.3/", "./l/8.4/"]);

self.addEventListener('install', function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){
    /* cache:'reload' يتجاوز ذاكرة المتصفح حتى لا تُخزَّن نسخة قديمة */
    return c.addAll(ASSETS.map(function(u){ return new Request(u, {cache:'reload'}); }));
  }).then(function(){ return self.skipWaiting(); }));
});

self.addEventListener('activate', function(e){
  /* يحذف ذاكرات هذا التطبيق القديمة فقط (البادئة isf-)، ولا يمسّ تطبيقات أخرى على النطاق نفسه */
  e.waitUntil(caches.keys().then(function(keys){
    return Promise.all(keys.filter(function(k){ return k.indexOf('isf-')===0 && k!==CACHE; })
      .map(function(k){ return caches.delete(k); }));
  }).then(function(){ return self.clients.claim(); }));
});

self.addEventListener('fetch', function(e){
  var req = e.request;
  if(req.method!=='GET') return;
  var url = new URL(req.url);
  if(url.origin!==self.location.origin) return;   /* الطلبات الخارجية تمرّ دون تخزين */
  if(/\/version\.json$/.test(url.pathname)) return;  /* رقم النسخة المنشورة يُقرأ من الشبكة دائماً */
  var nav = req.mode==='navigate';
  if(nav && url.search){
    /* طلب «سحب آخر نسخة» (?v=...): الشبكة أولاً، ثم المخزَّن عند الانقطاع */
    e.respondWith(fetch(req).catch(function(){
      return caches.match(req, {ignoreSearch:true}).then(function(hit){ return hit || caches.match('./index.html'); });
    }));
    return;
  }
  e.respondWith(caches.match(req).then(function(hit){
    return hit || fetch(req).then(function(res){
      if(res && res.ok && !url.search){ var copy=res.clone(); caches.open(CACHE).then(function(c){ c.put(req, copy); }); }
      return res;
    }).catch(function(){ return nav ? caches.match('./index.html') : Response.error(); });
  }));
});
