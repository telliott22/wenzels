#!/usr/bin/env python3
"""Generate the time-lapse map (index.html) from the dataset.

Basemap strategy (resilient to blocked tile hosts):
  - an inlined UK/Ireland coastline is ALWAYS drawn underneath (works offline);
  - real street/town tiles are layered on top (OpenStreetMap by default, with an
    automatic fallback to Esri if OSM won't resolve, plus a manual layer switcher).
So you get streets where the network allows, and never a blank map otherwise."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
data = json.load(open(ROOT / "data" / "wenzels_timeline.json"))
outline = json.load(open(ROOT / "data" / "raw" / "uk_outline.json"))
DATA_JS = json.dumps(data, separators=(",", ":"))
OUTLINE_JS = json.dumps(outline, separators=(",", ":"))

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wenzel's — 50 years of expansion</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
  integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<style>
  :root{ --cream:#fbf3e6; --ink:#2a2018; --red:#b8202f; --gold:#e8a126;
         --sea:#dde6e9; --panel:rgba(251,243,230,.95); }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;font-family:"Segoe UI",system-ui,sans-serif;color:var(--ink)}
  #map{position:absolute;inset:0;background:var(--sea)}
  .leaflet-container{background:var(--sea)}
  .leaflet-top{top:46px}
  .topbar{position:fixed;top:0;left:0;right:0;height:46px;z-index:1200;display:flex;align-items:center;
    justify-content:space-between;padding:0 16px;background:rgba(251,243,230,.92);backdrop-filter:blur(4px);
    border-bottom:1px solid #e7d8bb;box-shadow:0 1px 8px rgba(40,25,10,.08)}
  .topbar .brand{font-family:Georgia,serif;font-weight:700;color:var(--red);text-decoration:none;font-size:16px}
  .topbar .brand span{color:#7a6a52;font-weight:400;font-size:12.5px}
  .topbar nav{display:flex;gap:4px}
  .topbar nav a{font-size:13px;color:var(--ink);text-decoration:none;padding:6px 11px;border-radius:8px}
  .topbar nav a:hover{background:#f0e3c8}
  .topbar nav a.active{background:var(--red);color:#fff}
  @media(max-width:560px){.topbar .brand span{display:none}}

  #title{position:absolute;top:60px;left:16px;z-index:1000;max-width:330px;
    background:var(--panel);border:1px solid #e2cfa8;border-radius:14px;padding:16px 18px;
    box-shadow:0 8px 30px rgba(40,25,10,.18);backdrop-filter:blur(3px)}
  #title h1{margin:0;font-family:Georgia,"Times New Roman",serif;font-size:21px;line-height:1.15;color:var(--red)}
  #title p{margin:6px 0 0;font-size:12.5px;color:#6b5b45;line-height:1.45}
  .yearbig{font-family:Georgia,serif;font-size:54px;font-weight:700;line-height:.9;color:var(--ink);letter-spacing:-1px}
  .countrow{display:flex;align-items:baseline;gap:8px;margin-top:6px}
  .countrow b{font-size:30px;color:var(--red)}.countrow span{font-size:13px;color:#6b5b45}
  .split{margin-top:12px;font-size:12px}
  .bar{height:10px;border-radius:6px;overflow:hidden;display:flex;margin-top:4px;background:#eadfc8}
  .bar i{display:block;height:100%}.bar .gl{background:var(--red)}.bar .rest{background:var(--gold)}
  .keyrow{display:flex;gap:14px;margin-top:7px;font-size:11.5px;color:#6b5b45;flex-wrap:wrap}
  .dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:middle;border:1px solid rgba(0,0,0,.15)}
  .dot.gl{background:var(--red)}.dot.rest{background:var(--gold)}

  #controls{position:absolute;left:50%;transform:translateX(-50%);bottom:20px;z-index:1000;
    width:min(760px,92vw);background:var(--panel);border:1px solid #e2cfa8;border-radius:14px;
    padding:12px 18px 14px;box-shadow:0 8px 30px rgba(40,25,10,.18);backdrop-filter:blur(3px)}
  .ctrow{display:flex;align-items:center;gap:14px}
  #play{flex:none;width:44px;height:44px;border-radius:50%;border:none;cursor:pointer;background:var(--red);color:#fff;
    font-size:17px;display:grid;place-items:center;box-shadow:0 3px 10px rgba(184,32,47,.4);transition:transform .12s}
  #play:hover{transform:scale(1.06)}#play:active{transform:scale(.96)}
  #slider{flex:1;-webkit-appearance:none;appearance:none;height:6px;border-radius:4px;
    background:linear-gradient(90deg,var(--red),var(--gold));outline:none}
  #slider::-webkit-slider-thumb{-webkit-appearance:none;width:22px;height:22px;border-radius:50%;background:#fff;
    border:3px solid var(--red);cursor:pointer;box-shadow:0 2px 6px rgba(0,0,0,.25)}
  #slider::-moz-range-thumb{width:22px;height:22px;border-radius:50%;background:#fff;border:3px solid var(--red);cursor:pointer}
  .ticks{display:flex;justify-content:space-between;margin-top:8px;font-size:11px;color:#9a8a70}
  .ticks span{cursor:pointer;padding:1px 3px;border-radius:4px}
  .ticks span.on{color:var(--red);font-weight:700;background:#f3e7cf}
  .note{margin-top:9px;font-size:11.5px;color:#7a6a52;text-align:center;min-height:15px;font-style:italic}

  .pulse{border-radius:50%;background:rgba(232,161,38,.55);animation:pulse 1.1s ease-out forwards;pointer-events:none}
  @keyframes pulse{0%{transform:scale(.3);opacity:.9}100%{transform:scale(3.4);opacity:0}}
  .leaflet-popup-content-wrapper{border-radius:10px}.pop b{color:var(--red)}.pop small{color:#6b5b45}
  .leaflet-control-layers{border-radius:10px!important;font-size:12px}
  @media(max-width:560px){#title{max-width:210px;padding:12px}.yearbig{font-size:40px}#title h1{font-size:17px}}
</style>
</head>
<body>
<header class="topbar">
  <a class="brand" href="index.html">Wenzel&rsquo;s <span>&middot; 50 years of expansion</span></a>
  <nav>
    <a href="index.html" class="active">Map</a>
    <a href="data.html">Data</a>
    <a href="https://github.com/telliott22/wenzels" target="_blank" rel="noopener">GitHub</a>
  </nav>
</header>
<div id="map"></div>

<div id="title">
  <h1>Everyone Loves a&nbsp;Wenzel's</h1>
  <p>From one shop in Sudbury Hill (1975) to a chain spreading across southern England. Drag the timeline or press play; zoom in to see the streets.</p>
  <div class="yearbig" id="yearLabel">2009</div>
  <div class="countrow"><b id="totalCount">13</b><span>shops open</span></div>
  <div class="split">
    <div class="bar"><i class="gl" id="barGL"></i><i class="rest" id="barRest"></i></div>
    <div class="keyrow">
      <span><i class="dot gl"></i><b id="glCount">10</b>&nbsp;Greater London</span>
      <span><i class="dot rest"></i><b id="restCount">3</b>&nbsp;rest of England</span>
    </div>
  </div>
  <a href="data.html" style="display:inline-block;margin-top:12px;font-size:12.5px;font-weight:600;color:var(--red);text-decoration:none;border-top:1px solid #e2cfa8;padding-top:10px">&#128202; Explore &amp; download the data &rarr;</a>
</div>

<div id="controls">
  <div class="ctrow"><button id="play" title="Play / pause">&#9654;</button>
    <input id="slider" type="range" min="0" max="0" value="0" step="1"></div>
  <div class="ticks" id="ticks"></div>
  <div class="note" id="note"></div>
</div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
  integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>
const DATA = __DATA__;
const OUTLINE = __OUTLINE__;
const YEARS = DATA.snapshot_years;
const B = DATA.branches;
const FIRST = "sudbury-hill";

const map = L.map('map',{zoomControl:true,scrollWheelZoom:true,minZoom:6,maxZoom:16});

// 1) inlined coastline — always present, sits BELOW the tiles as a neutral fallback
map.createPane('land'); map.getPane('land').style.zIndex=150;
L.geoJSON(OUTLINE,{pane:'land',interactive:false,
  style:{color:'#d2d2d2',weight:1,fillColor:'#ededed',fillOpacity:1}}).addTo(map);

// 2) basemaps — clean light-grey by default, full streets (OSM) as an option
const grey = L.layerGroup([
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    {maxZoom:16,attribution:'Tiles &copy; Esri'}),
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}',
    {maxZoom:16,attribution:''})
]);
const osm = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
  {maxZoom:19,maxNativeZoom:19,attribution:'&copy; OpenStreetMap contributors'});
grey.addTo(map);
L.control.layers({'Minimal (grey)':grey,'Detailed (OpenStreetMap)':osm},null,
  {position:'topright',collapsed:false}).addTo(map);
// auto-fallback: if the grey tiles never resolve, drop to OSM
let greyOk=false,greyErr=0;
grey.eachLayer(l=>{ l.on('tileload',()=>{greyOk=true;});
  l.on('tileerror',()=>{ if(!greyOk && ++greyErr===6){ map.removeLayer(grey); osm.addTo(map); } }); });
map.attributionControl.addAttribution('Branches: web.archive.org + wenzels.co.uk');

// 3) dots above everything
map.createPane('dots'); map.getPane('dots').style.zIndex=650;

const pts = B.filter(b=>b.lat).map(b=>[b.lat,b.lng]);
map.fitBounds(pts,{padding:[55,55]});

const isGL = b => (b.county==='Greater London');
const markers = {};
const key = b => (b.slug||'')+'|'+(b.postcode||'');
const styleFor = b => ({radius:6,weight:1.5,color:'#fff',pane:'dots',
  fillColor:isGL(b)?'#b8202f':'#e8a126',fillOpacity:.95});
const popupFor = b => `<div class="pop"><b>${b.name}</b><br><small>${b.county||''} &middot; ${b.postcode||''}<br>`
  +`first seen ${b.first_seen}${b.open?'':' &middot; <i>closed by '+b.last_seen+'</i>'}`
  +`${b.slug===FIRST?'<br>&#9733; the original 1975 shop':''}</small></div>`;
function pulse(latlng){
  const ic=L.divIcon({className:'',html:'<div class="pulse" style="width:26px;height:26px"></div>',iconSize:[26,26]});
  const m=L.marker(latlng,{icon:ic,interactive:false,keyboard:false}).addTo(map);
  setTimeout(()=>map.removeLayer(m),1150);
}

function render(yi,animate){
  const Y=YEARS[yi]; let gl=0,rest=0; const present=new Set();
  B.forEach(b=>{
    if(!b.lat) return;
    if(b.years.includes(Y)){
      const k=key(b); present.add(k); isGL(b)?gl++:rest++;
      if(!markers[k]){
        const mk=L.circleMarker([b.lat,b.lng],styleFor(b)).bindPopup(popupFor(b)).addTo(map);
        if(b.slug===FIRST) mk.bindTooltip('&#9733; first shop, 1975',{direction:'top'});
        markers[k]=mk;
        if(animate && b.first_seen===Y) pulse([b.lat,b.lng]);
      }
    }
  });
  Object.keys(markers).forEach(k=>{if(!present.has(k)){map.removeLayer(markers[k]);delete markers[k];}});
  const tot=gl+rest;
  yearLabel.textContent=Y; totalCount.textContent=tot; glCount.textContent=gl; restCount.textContent=rest;
  barGL.style.width=(gl/109*100)+'%'; barRest.style.width=(rest/109*100)+'%';
  const notes={2009:'A Harrow secret: every shop sits in north-west London.',
    2016:'Pushing out into Hertfordshire, Bucks & Essex.',
    2021:'Approaching 80 shops — still London-heavy.',
    2023:'Tipping point: shops outside London (56) overtake London (52).',
    2026:'106 shops across 11 counties — and a first franchise in Guildford.'};
  note.textContent=notes[Y]||''; slider.value=yi;
  [...ticks.children].forEach((t,i)=>t.classList.toggle('on',i===yi));
}

slider.max=YEARS.length-1;
YEARS.forEach((y,i)=>{const s=document.createElement('span');s.textContent=y;s.onclick=()=>{stop();render(i,true)};ticks.appendChild(s);});
slider.addEventListener('input',()=>render(+slider.value,true));

let timer=null;
function step(){let i=(+slider.value+1)%YEARS.length;render(i,true);
  timer=setTimeout(step,i===YEARS.length-1?2600:1300);}
const play_=document.getElementById('play');
function play(){play_.textContent='❚❚';if(+slider.value===YEARS.length-1)render(0,true);timer=setTimeout(step,400);}
function stop(){clearTimeout(timer);timer=null;play_.textContent='▶';}
play_.onclick=()=>{timer?stop():play();};

render(0,false);
</script>
<!-- Vercel Web Analytics + Speed Insights (activate once enabled in the Vercel project dashboard) -->
<script defer src="/_vercel/insights/script.js"></script>
<script defer src="/_vercel/speed-insights/script.js"></script>
</body>
</html>"""

out = HTML.replace("__DATA__", DATA_JS).replace("__OUTLINE__", OUTLINE_JS)
(ROOT / "index.html").write_text(out)
print(f"wrote {ROOT/'index.html'}  ({len(out):,} bytes)")
