const topo=require('topojson-client'),d3=require('d3-geo'),fs=require('fs');
const us=require('us-atlas/counties-10m.json');
const AB={"01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT","10":"DE","11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL","18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD","25":"MA","26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE","32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY","37":"NC","38":"ND","39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD","47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA","54":"WV","55":"WI","56":"WY"};
const W=1000,H=610,S=+process.argv[2]||1,out_=process.argv[3]||'geous.json';
const proj=d3.geoAlbersUsa().fitExtent([[8,8],[W-8,H-8]],topo.feature(us,us.objects.nation));
const path=d3.geoPath(proj),q=c=>[+c[0].toFixed(1),+c[1].toFixed(1)];
function enc(f){const g=f.geometry;if(!g)return"";const polys=g.type==="Polygon"?[g.coordinates]:g.coordinates;let s="";
 for(const poly of polys)for(const ring of poly){let pts=ring.map(p=>proj(p)).filter(Boolean).map(p=>[Math.round(p[0]*S),Math.round(p[1]*S)]);
  const o=[];for(const p of pts){const l=o[o.length-1];if(l&&l[0]===p[0]&&l[1]===p[1])continue;
   if(o.length>=2){const a=o[o.length-2];if((l[0]-a[0])*(p[1]-a[1])-(l[1]-a[1])*(p[0]-a[0])===0){o[o.length-1]=p;continue}}o.push(p)}
  if(o.length<3)continue;let [x,y]=o[0];s+="M"+x+" "+y+"l"+o.slice(1).map(p=>{const r=(p[0]-x)+" "+(p[1]-y);x=p[0];y=p[1];return r}).join(" ").replace(/ -/g,"-")+"z"}
 return s}
const out={w:W,h:H,s:S,states:[],counties:[]};
for(const f of topo.feature(us,us.objects.states).features){const a=AB[f.id];if(!a)continue;const d=enc(f);if(!d)continue;out.states.push({a,d,k:2,c:q(path.centroid(f)),b:path.bounds(f).flat().map(v=>Math.round(v))})}
const seen={};
for(const f of topo.feature(us,us.objects.counties).features){const a=AB[f.id.slice(0,2)];if(!a)continue;const d=enc(f);if(!d)continue;let n=f.properties.name;const k=a+"|"+n.toLowerCase();const city=seen[k]&&f.id.slice(2)>"500";seen[k]=1;
 const c=path.centroid(f);if(!isFinite(c[0]))continue;out.counties.push({id:f.id,a,n:city?n+" city":n,d,c:q(c),b:path.bounds(f).flat().map(v=>Math.round(v*10)/10)})}
fs.writeFileSync(out_,JSON.stringify(out));console.log(out.states.length,out.counties.length,JSON.stringify(out).length);
