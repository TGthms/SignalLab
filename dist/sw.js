// The generated asset list is also the release identifier. Keep active
// sessions on one complete version until all clients close.
importScripts('./offline-assets.js');
const prefix = 'signal-lab:' + self.registration.scope + ':';
const cacheName = prefix + release;
const urls = new Set(assets.map(path=>new URL(path,self.registration.scope).href));
self.addEventListener('install', event => event.waitUntil((async()=>{
  const cache = await caches.open(cacheName);
  const windows = await self.clients.matchAll({type:'window',includeUncontrolled:true});
  const paths = [...urls];
  try {
    // Keep downloads bounded. Only a complete release can activate.
    for(let i=0;i<paths.length;i+=12){
      const batch=paths.slice(i,i+12);
      await cache.addAll(batch.map(url=>new Request(url,{cache:'reload'})));
      for(const client of windows) {
        if(client.url.startsWith(self.registration.scope))
          client.postMessage({type:'offline-progress',done:i+batch.length,total:paths.length});
      }
    }
  } catch(error) {
    await caches.delete(cacheName);
    throw error;
  }
})()));
self.addEventListener('activate', event => event.waitUntil((async()=>{
  for(const name of await caches.keys()){
    if(name.startsWith(prefix) && name!==cacheName) await caches.delete(name);
  }
  await self.clients.claim();
})()));
self.addEventListener('fetch', event=>{
  if(event.request.method!=='GET')return;
  const url=new URL(event.request.url);
  url.search='';url.hash='';
  if(url.href===self.registration.scope)url.pathname+='index.html';
  if(!urls.has(url.href))return;
  event.respondWith(caches.open(cacheName).then(async cache=>
    await cache.match(url.href) || fetch(event.request)));
});
