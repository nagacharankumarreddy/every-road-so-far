/* Every Road So Far – offline cache. Page and trips: network first. Bike, music, libraries, photos and map tiles: cache first. */
const V='erf-v1',CORE=['./','index.html','hunter.glb','manifest.webmanifest','icon-192.png',
 'https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js','https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css',
 'https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js','https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js','https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/libs/meshopt_decoder.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(CORE.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>!k.startsWith(V)).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const TILES=/tiles\.openfreemap\.org|arcgisonline\.com|elevation-tiles-prod|fonts\.openfreemap/;
async function trim(name,max){const c=await caches.open(name),ks=await c.keys();for(let i=0;i<ks.length-max;i++)await c.delete(ks[i])}
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(/api\.github\.com|router\.project-osrm|nominatim|goatcounter|script\.google/.test(u.host))return;
  const net1=async(cn)=>{try{const res=await fetch(r);if(res&&(res.ok||res.type==='opaque')){const c=await caches.open(cn);c.put(r,res.clone())}return res}catch(err){const hit=await caches.match(r,{ignoreSearch:true});if(hit)return hit;throw err}};
  const cache1=async(cn,max)=>{const hit=await caches.match(r);if(hit)return hit;const res=await fetch(r);if(res&&(res.ok||res.type==='opaque')){const c=await caches.open(cn);c.put(r,res.clone());if(max)trim(cn,max)}return res};
  if(r.mode==='navigate'||/trips\.json|data\.json$/.test(u.pathname)){e.respondWith(net1(V));return}
  if(TILES.test(u.host)){e.respondWith(cache1(V+'-tiles',2500));return}
  if(/\/pics\/|hunter\.glb|bgm\.mp3|\.png$|unpkg\.com|jsdelivr\.net|fonts\.g/.test(r.url)){e.respondWith(cache1(V+'-assets',600));return}
});
