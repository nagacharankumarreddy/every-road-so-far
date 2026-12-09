import fs from 'fs';import * as ts from 'topojson-simplify';import {topology} from 'topojson-server';import * as tc from 'topojson-client';import {geoPath,geoTransform} from 'd3-geo';
const gj=JSON.parse(fs.readFileSync('ne_10m_admin_0_countries_ind.geojson'));
const ind=gj.features.find(f=>f.properties.ADM0_A3==='IND'||f.properties.ISO_A3==='IND');
console.error('found',!!ind,ind&&ind.properties.NAME);
let t=topology({i:ind});t=ts.simplify(ts.presimplify(t),2e-4);const f=tc.feature(t,t.objects.i);
const g=JSON.parse(fs.readFileSync('geo.json'));const {L0,T0,K,C}=g.proj;
const proj=geoTransform({point(x,y){this.stream.point(+((x-L0)*K*C).toFixed(1),+((T0-y)*K).toFixed(1))}});
g.india=geoPath(proj)(f);fs.writeFileSync('geo.json',JSON.stringify(g));console.error('india path',g.india.length);
