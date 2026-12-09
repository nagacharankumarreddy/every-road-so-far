import fs from 'fs';
import * as topo from 'topojson-client';
import * as ts from 'topojson-simplify';
import {geoPath, geoTransform, geoEquirectangular} from 'd3-geo';
const src=fs.readFileSync('node_modules/datamaps/dist/datamaps.ind.js','utf8');
const i=src.indexOf('indTopo = ')+10; const j=src.indexOf('\n',i);
let txt=src.slice(i,j).trim().replace(/;$/,'');
let ind=JSON.parse(txt);ind=ts.simplify(ts.presimplify(ind),2e-4);
const key=Object.keys(ind.objects)[0];
const states=topo.feature(ind,ind.objects[key]);
console.error(key, states.features.length, states.features.slice(0,40).map(f=>f.properties.name).join(','));
let land=JSON.parse(fs.readFileSync('node_modules/world-atlas/land-50m.json'));land=ts.simplify(ts.presimplify(land),4e-3);
const landF=topo.feature(land,land.objects.land);
const L0=66,T0=37,K=30,C=Math.cos(22*Math.PI/180);
const P=(lon,lat)=>[(lon-L0)*K*C,(T0-lat)*K];
const proj=geoTransform({point(x,y){const p=P(x,y);this.stream.point(+p[0].toFixed(1),+p[1].toFixed(1));}});
const path=geoPath(proj);
// clip land to bbox by keeping only polygons touching bbox
const inb=()=>true;
const polys=[];
for(const g of landF.features){const cs=g.geometry.type==='Polygon'?[g.geometry.coordinates]:g.geometry.coordinates;for(const c of cs){if(c[0].length>3)polys.push(c)}}
const eq=geoEquirectangular().scale(K*180/Math.PI).translate([-L0*K,T0*K]).clipExtent([[-22*K,-3*K],[46*K,40*K]]).precision(0.5);
const raw=geoPath(eq)({type:'MultiPolygon',coordinates:polys});
const landPath=raw.replace(/(-?[\d.]+),(-?[\d.]+)/g,(m,a,b)=>(+a*C).toFixed(1)+','+(+b).toFixed(1));
const indiaOutline=path(topo.merge(ind,ind.objects[key].geometries));
const stateLines=path(topo.mesh(ind,ind.objects[key],(a,b)=>a!==b));
const labels=states.features.map(f=>({n:f.properties.name,c:path.centroid(f)})).map(o=>({n:o.n,x:+o.c[0].toFixed(0),y:+o.c[1].toFixed(0)}));
fs.writeFileSync('geo.json',JSON.stringify({W:+((99-66)*K*C).toFixed(0),H:(T0-5)*K,land:landPath,india:indiaOutline,lines:stateLines,labels,proj:{L0,T0,K,C:+C.toFixed(6)}}));
console.error('sizes',landPath.length,indiaOutline.length,stateLines.length);
