// Builds towns.json: Indian places from GeoNames (via all-the-cities, CC BY 4.0), tiered by population.
import {createRequire} from 'module';import fs from 'fs';
const require=createRequire(import.meta.url);const c=require('all-the-cities');
const seen=new Set(),out=[];
c.filter(x=>x.country==='IN').sort((a,b)=>b.population-a.population).forEach(x=>{
  const n=x.name.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\s+/g,' ').trim();const k=n.toLowerCase();if(!n||seen.has(k))return;seen.add(k);
  const [lng,lat]=x.loc.coordinates;const p=x.population,t=p>=1e6?1:p>=15e4?2:p>=3e4?3:4;
  out.push([n,+lat.toFixed(3),+lng.toFixed(3),t]);});
fs.writeFileSync(process.argv[2]||'towns.json',JSON.stringify(out));
console.error(out.length,'places',[1,2,3,4].map(t=>out.filter(o=>o[3]===t).length));
