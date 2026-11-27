const CACHE="okx-quant-v1";
self.addEventListener("install",e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(["/","/static/style.css","/static/app.js","/manifest.webmanifest"]))));
self.addEventListener("fetch",e=>{
  if(e.request.url.includes("/api/")) return;
  e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));
});
