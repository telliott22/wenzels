#!/usr/bin/env python3
"""Generate data.html — a page to browse & download the dataset (JSON/CSV/GeoJSON).
Data is inlined so downloads work offline and on a static host alike."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
data = json.load(open(ROOT / "data" / "wenzels_timeline.json"))
DATA_JS = json.dumps(data, separators=(",", ":"))

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wenzel's expansion — the data</title>
<style>
  :root{ --cream:#fbf3e6; --paper:#fffdf8; --ink:#2a2018; --red:#b8202f; --gold:#e8a126; --mut:#7a6a52; --line:#e7d8bb; }
  *{box-sizing:border-box}
  body{margin:0;background:var(--cream);color:var(--ink);font-family:"Segoe UI",system-ui,sans-serif;line-height:1.55}
  .wrap{max-width:980px;margin:0 auto;padding:28px 20px 80px}
  a{color:var(--red)}
  .wrap header{display:flex;justify-content:space-between;align-items:baseline;gap:16px;flex-wrap:wrap;border-bottom:2px solid var(--line);padding-bottom:14px}
  .topbar{position:sticky;top:0;z-index:50;height:46px;display:flex;align-items:center;justify-content:space-between;
    padding:0 18px;background:rgba(251,243,230,.95);backdrop-filter:blur(4px);border-bottom:1px solid var(--line);
    box-shadow:0 1px 8px rgba(40,25,10,.08)}
  .topbar .brand{font-family:Georgia,serif;font-weight:700;color:var(--red);text-decoration:none;font-size:16px}
  .topbar .brand span{color:var(--mut);font-weight:400;font-size:12.5px}
  .topbar nav{display:flex;gap:4px}
  .topbar nav a{font-size:13px;color:var(--ink);text-decoration:none;padding:6px 11px;border-radius:8px}
  .topbar nav a:hover{background:#f0e3c8}
  .topbar nav a.active{background:var(--red);color:#fff}
  @media(max-width:560px){.topbar .brand span{display:none}}
  h1{font-family:Georgia,serif;color:var(--red);margin:0;font-size:27px}
  h2{font-family:Georgia,serif;color:var(--ink);font-size:20px;margin:34px 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}
  .back{font-size:14px;white-space:nowrap}
  p{margin:10px 0}
  .lead{font-size:15.5px;color:#4a3d2c}
  .muted{color:var(--mut);font-size:13px}
  /* downloads */
  .dl{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0 4px}
  .dl button{cursor:pointer;border:none;border-radius:10px;padding:14px 20px;font-size:14.5px;font-weight:600;
    background:var(--red);color:#fff;box-shadow:0 3px 10px rgba(184,32,47,.28);transition:transform .1s}
  .dl button:hover{transform:translateY(-1px)} .dl button:active{transform:translateY(0)}
  .dl button.alt{background:#fff;color:var(--red);border:1.5px solid var(--red);box-shadow:none}
  .dl small{display:block;font-weight:400;opacity:.85;font-size:11.5px;margin-top:2px}
  /* stat cards */
  .stats{display:flex;gap:14px;flex-wrap:wrap;margin:14px 0}
  .stat{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:12px 18px;min-width:120px}
  .stat b{display:block;font-family:Georgia,serif;font-size:30px;color:var(--red);line-height:1}
  .stat span{font-size:12.5px;color:var(--mut)}
  /* tables */
  table{border-collapse:collapse;width:100%;font-size:13px;background:var(--paper)}
  .tablewrap{overflow:auto;max-height:560px;border:1px solid var(--line);border-radius:12px}
  th,td{padding:7px 10px;text-align:left;border-bottom:1px solid #f0e7d4;white-space:nowrap}
  th{position:sticky;top:0;background:#f3e7cf;color:#5a4a30;font-weight:700;cursor:pointer;z-index:1}
  tr:hover td{background:#fffaf0}
  .pill{font-size:11px;padding:1px 8px;border-radius:10px;font-weight:600}
  .open{background:#e8f3e8;color:#2e7d32}.closed{background:#f6e3e0;color:#b8202f}
  .mtable td,.mtable th{white-space:normal}
  input#q{width:min(320px,90%);padding:9px 12px;border:1px solid var(--line);border-radius:9px;font-size:14px;margin:6px 0}
  ul{margin:8px 0;padding-left:20px} li{margin:4px 0}
</style>
</head>
<body>
<header class="topbar">
  <a class="brand" href="index.html">Wenzel&rsquo;s <span>&middot; 50 years of expansion</span></a>
  <nav>
    <a href="index.html">Map</a>
    <a href="data.html" class="active">Data</a>
    <a href="https://github.com/telliott22/wenzels" target="_blank" rel="noopener">GitHub</a>
  </nav>
</header>
<div class="wrap">
  <header>
    <h1>Wenzel's expansion — the data</h1>
    <div class="back"><a href="index.html">&larr; Back to the map</a></div>
  </header>

  <p class="lead">A reconstructed record of every <strong>Wenzel's the Bakers</strong> shop from 1975 to 2026 —
  location, county, the years it appears in the archive, and whether it's still open. Free to download and reuse
  (data is from public sources; please credit).</p>

  <div class="stats" id="stats"></div>

  <h2>Download</h2>
  <div class="dl">
    <button onclick="dl('json')">Download JSON<small id="szjson"></small></button>
    <button class="alt" onclick="dl('csv')">Download CSV<small id="szcsv"></small></button>
    <button class="alt" onclick="dl('geojson')">Download GeoJSON<small>for mapping tools</small></button>
  </div>
  <p class="muted">JSON = full timeline (milestones + per-branch years). CSV = one row per branch. GeoJSON = points for QGIS / Mapbox / geojson.io.</p>

  <h2>Before 2009: the first 33 years</h2>
  <p>The hardest part of this dataset is the early history, so here's what the research actually supports —
  and what it doesn't:</p>
  <ul>
    <li><strong>The first shop opened in Sudbury Hill, north-west London, in 1975</strong>, founded by Peter Wenzel
      (still chairman; daughter Sarah Wenzel is now CEO). Confirmed by the <a href="https://www.watfordobserver.co.uk/news/25570682.wenzels-bakers-founder-peter-wenzel-humbled-award/" target="_blank" rel="noopener">Watford Observer</a> and others. That original shop has since closed (it's in the data, <code>HA1 3QS</code>, last seen 2020).</li>
    <li><strong>For its first ~33 years Wenzel's stayed tiny and hyper-local.</strong> By the time it launched its first
      website in 2008, it had only <strong>~11–13 shops — every one in the Harrow / Pinner / Ruislip / Wealdstone /
      Sudbury belt</strong> along the Metropolitan line, with a single outlier in Watford. That 2008 list matches the
      earliest mapped set in this dataset (2009).</li>
    <li><strong>The opening order and dates of those first shops are not in the public record.</strong> The website
      wasn't archived before 2008, Companies House holds no shop-level dates, and the company hasn't published them.
      An independent investigator (<a href="https://diamondgeezer.blogspot.com/2026/01/wenzels.html" target="_blank" rel="noopener">diamond geezer</a>), who mapped the same Wayback snapshots, reached the same conclusion.</li>
  </ul>
  <p class="muted">So treat any branch with a <code>first_seen</code> of 2009 as "present by 2008 / part of the
  original NW-London core" rather than "opened in 2009". The genuine explosion is a 2010s story.</p>

  <h2>Branch count over time</h2>
  <div class="tablewrap" style="max-height:none"><table class="mtable"><thead><tr><th>Year</th><th>Shops</th></tr></thead><tbody id="ms"></tbody></table></div>
  <p class="muted">Snapshot years (full branch lists) come from web.archive.org + the live store API; other years are reported counts.</p>

  <h2>All branches <span class="muted" id="bcount"></span></h2>
  <input id="q" placeholder="Filter by name, county or postcode…" oninput="renderRows()">
  <div class="tablewrap"><table>
    <thead><tr>
      <th onclick="sortBy('name')">Name</th><th onclick="sortBy('county')">County</th>
      <th onclick="sortBy('postcode')">Postcode</th><th onclick="sortBy('first_seen')">First seen</th>
      <th onclick="sortBy('last_seen')">Last seen</th><th onclick="sortBy('open')">Status</th>
      <th>Lat</th><th>Lng</th>
    </tr></thead><tbody id="rows"></tbody>
  </table></div>

  <h2>How it was built</h2>
  <p class="muted">Current shops + coordinates come straight from Wenzel's WordPress store API. The historical
  timeline is reconstructed by diffing Internet Archive snapshots of their store locator (2009, 2015, 2016,
  2019–2024), reconciled by slug + postcode. Full method, caveats and reproduction steps are in the
  <a href="https://github.com/telliott22/wenzels" target="_blank" rel="noopener">project README</a>.
  Sources: web.archive.org, wenzels.co.uk, postcodes.io, Natural Earth.</p>
</div>

<script>
const DATA = __DATA__;
const B = DATA.branches.slice();
let sortKey='first_seen', sortDir=1;

// ---- downloads (built client-side -> work offline & on static hosts) ----
function download(name, text, type){
  const blob=new Blob([text],{type}); const url=URL.createObjectURL(blob);
  const a=document.createElement('a'); a.href=url; a.download=name; a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1500);
}
function toCSV(){
  const cols=['name','slug','county','postcode','lat','lng','open','first_seen','last_seen','years'];
  const esc=v=>{v=(v==null?'':String(v)); return /[",\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;};
  const head=['name','slug','county','postcode','lat','lng','status','first_seen_year','last_seen_year','years_present'];
  const lines=[head.join(',')];
  DATA.branches.forEach(b=>lines.push(cols.map(c=>{
    if(c==='open') return b.open?'open':'closed';
    if(c==='years') return (b.years||[]).join('|');
    return esc(b[c]);
  }).join(',')));
  return lines.join('\n');
}
function toGeoJSON(){
  return JSON.stringify({type:'FeatureCollection',features:DATA.branches.filter(b=>b.lat!=null).map(b=>(
    {type:'Feature',geometry:{type:'Point',coordinates:[b.lng,b.lat]},
     properties:{name:b.name,county:b.county,postcode:b.postcode,status:b.open?'open':'closed',
       first_seen:b.first_seen,last_seen:b.last_seen,years:b.years}}))},null,1);
}
function dl(kind){
  if(kind==='json') download('wenzels_timeline.json', JSON.stringify(DATA,null,2),'application/json');
  if(kind==='csv')  download('wenzels_branches.csv', toCSV(),'text/csv');
  if(kind==='geojson') download('wenzels_branches.geojson', toGeoJSON(),'application/geo+json');
}

// ---- stats ----
const open=B.filter(b=>b.open).length, closed=B.length-open;
document.getElementById('stats').innerHTML=[
  [B.length,'branches recorded'],[open,'open today'],[closed,'closed / relocated'],
  [DATA.milestones.find(m=>m.year===2026)?.count||open,'open in 2026'],['1975','first shop, Sudbury Hill']
].map(([n,l])=>`<div class="stat"><b>${n}</b><span>${l}</span></div>`).join('');
document.getElementById('bcount').textContent=`(${B.length})`;
document.getElementById('szjson').textContent=Math.round(JSON.stringify(DATA).length/1024)+' KB';
document.getElementById('szcsv').textContent=Math.round(toCSV().length/1024)+' KB';

// ---- milestones ----
document.getElementById('ms').innerHTML=DATA.milestones.map(m=>`<tr><td>${m.year}</td><td>${m.count}</td></tr>`).join('');

// ---- branch table ----
function sortBy(k){ sortDir = (sortKey===k? -sortDir : 1); sortKey=k; renderRows(); }
function renderRows(){
  const q=(document.getElementById('q').value||'').toLowerCase();
  let rows=B.filter(b=>!q || [b.name,b.county,b.postcode].some(v=>(v||'').toLowerCase().includes(q)));
  rows.sort((a,b)=>{let x=a[sortKey],y=b[sortKey];
    if(sortKey==='open'){x=a.open?1:0;y=b.open?1:0;}
    x=x==null?'':x; y=y==null?'':y;
    return (x<y?-1:x>y?1:0)*sortDir;});
  document.getElementById('rows').innerHTML=rows.map(b=>`<tr>
    <td>${b.name}</td><td>${b.county||''}</td><td>${b.postcode||''}</td>
    <td>${b.first_seen}</td><td>${b.last_seen}</td>
    <td><span class="pill ${b.open?'open':'closed'}">${b.open?'open':'closed'}</span></td>
    <td>${b.lat!=null?b.lat.toFixed(4):''}</td><td>${b.lng!=null?b.lng.toFixed(4):''}</td></tr>`).join('');
}
renderRows();
</script>
<!-- Vercel Web Analytics + Speed Insights (activate once enabled in the Vercel project dashboard) -->
<script defer src="/_vercel/insights/script.js"></script>
<script defer src="/_vercel/speed-insights/script.js"></script>
</body>
</html>"""

(ROOT / "data.html").write_text(HTML.replace("__DATA__", DATA_JS))
print(f"wrote {ROOT/'data.html'}")
