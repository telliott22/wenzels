import json, os, re, urllib.request, urllib.parse, time
import pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
SP=str(ROOT/'data'/'raw'); OUT=str(ROOT/'data')
PCRE=re.compile(r'\b[A-Z]{1,2}[0-9R][0-9A-Z]?\s*[0-9][A-Z]{2}\b')
VALID=re.compile(r'^[A-Z]{1,2}[0-9R][0-9A-Z]?[0-9][A-Z]{2}$')
npc=lambda p: re.sub(r'\s+','',p.upper()) if p else None
slugify=lambda s: re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def goodpc(p): return p if (p and VALID.match(npc(p))) else None

ALIAS={'staines':'staines-upon-thames','salisbury':'salisbury-bakery','watford-f-c':'watford-fc',
       'joel-street-northwood-hills':'northwood-hills','harrow-on-the-hill-station':'harrow-on-the-hill',
       'southend':'southend-on-sea'}
TOWN={'southend-on-sea':'Southend-on-Sea','kingston':'Kingston upon Thames','winchester':'Winchester',
      'westcliff-on-sea':'Westcliff-on-Sea','edgware-2':'Edgware','oxford-road':'New Denham',
      'watford':'Watford'}

live=json.load(open(f"{SP}/store_p1.json"))+json.load(open(f"{SP}/store_p2.json"))
tax={t['id']:t['name'] for t in json.load(open(f"{SP}/store_location.json"))}
def pcof(a):
    m=PCRE.search((a or '').upper()); return m.group(0) if m else None

# ---- parsers ----
def p2009(h):
    o=[]
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>(.*?)(?=<h2|</body)',h,re.S|re.I):
        t=re.sub('<[^>]+>','',m.group(1)).strip()
        if t and len(t)<=60:
            pc=PCRE.search(re.sub('<[^>]+>',' ',m.group(2)).upper())
            o.append(dict(slug=slugify(t),name=t,lat=None,lng=None,postcode=pc.group(0) if pc else None))
    return o
COUNTY={'MIDDLESEX','HERTS','HERTFORDSHIRE','BUCKS','BUCKINGHAMSHIRE','ESSEX','LONDON','BERKSHIRE','BERKS','SURREY','HAMPSHIRE','HANTS','KENT','GREATER LONDON','UK'}
def p2015(h):
    h=h.replace('\\',''); o=[]
    for ob in re.split(r'\}\s*,\s*\{',h):
        if '"lat"' not in ob or '"address"' not in ob: continue
        a=re.search(r'"address":"([^"]*)"',ob);la=re.search(r'"lat":"([^"]*)"',ob);ln=re.search(r'"lng":"([^"]*)"',ob)
        if not(a and la and ln): continue
        addr=a.group(1);pcm=PCRE.search(addr.upper());pc=pcm.group(0) if pcm else None
        nm=None
        if pc:
            seg=[x.strip() for x in addr.upper().split(pc)[0].rstrip(', ').split(',') if x.strip()]
            seg=[s for s in seg if s not in COUNTY]
            nm=seg[-1].title() if seg else None
        try:o.append(dict(slug=None,name=nm,lat=float(la.group(1)),lng=float(ln.group(1)),postcode=pc))
        except:pass
    return o
def pjson(h):
    h=h.replace('\\','');o=[];seen=set()
    for m in re.finditer(r'"name":"([^"]*)","permalink":"https://www\.wenzels\.co\.uk/shop/([a-z0-9\-]+)/?".*?"lat":"([^"]*)","lng":"([^"]*)".*?"postal":"([^"]*)"',h,re.S):
        nm,slug,lat,lng,pc=m.groups()
        if slug in seen: continue
        seen.add(slug);o.append(dict(slug=slug,name=nm,lat=float(lat) if lat else None,lng=float(lng) if lng else None,postcode=pc or None))
    return o
def pshop(h):return [dict(slug=s,name=None,lat=None,lng=None,postcode=None) for s in sorted(set(re.findall(r'/shop/([a-z0-9\-]+)/',h.replace('\\',''))))]
def pour(h):return [dict(slug=s,name=None,lat=None,lng=None,postcode=None) for s in sorted(set(re.findall(r'/our-stores/([a-z0-9\-]+)/',h))-{'catering','menu'})]

snaps=[("2009",p2009),("2015",p2015),("2016",pshop),("2019",pjson),("2020",pjson),("2021",pjson),("2022",pour),("2023",pour),("2024",pour)]
parsed={}
for yr,fn in snaps:
    rs=fn(open(f"{SP}/wb/snap_{yr}.html").read())
    for r in rs:
        if r.get('slug') in ALIAS: r['slug']=ALIAS[r['slug']]
        r['postcode']=goodpc(r.get('postcode')); r['year']=int(yr)
    parsed[yr]=rs

# ---- LIVE branches (authoritative, never merged together) ----
B={}
liveslug=set(); pc2live={}
for s in live:
    acf=s.get('acf',{});addr=acf.get('street_address') or '';loc=s.get('store_location') or []
    lat=acf.get('map_latitude');lng=acf.get('map_longitude');pc=goodpc(pcof(addr))
    sl=s['slug']; liveslug.add(sl)
    B[sl]=dict(slug=sl,name=re.sub(r'\s+Bakery$','',s['title']['rendered']).strip(),
        lat=float(lat) if lat else None,lng=float(lng) if lng else None,postcode=pc,
        county=tax.get(loc[0]) if loc else None,open=True,years={2026})
    if pc: pc2live[npc(pc)]=sl
# slug->pc from find-us (to bridge slug-only years whose slug isn't live)
slug2pc={}; slug2ll={}
for yr in ("2019","2020","2021"):
    for r in parsed[yr]:
        if r['slug'] and r['postcode']: slug2pc.setdefault(r['slug'],r['postcode'])
        if r['slug'] and r.get('lat'): slug2ll.setdefault(r['slug'],(r['lat'],r['lng']))

def canon(r):
    """return live slug this record belongs to, or None."""
    if r['slug'] in liveslug: return r['slug']
    pc=npc(r['postcode'])
    if pc and pc in pc2live: return pc2live[pc]
    if r['slug'] in slug2pc and npc(slug2pc[r['slug']]) in pc2live: return pc2live[npc(slug2pc[r['slug']])]
    return None

closed_recs=[]
for yr,_ in snaps:
    for r in parsed[yr]:
        if not (r['slug'] or r['postcode']): continue
        c=canon(r)
        if c:
            b=B[c]; b['years'].add(r['year'])
            if not b['lat'] and r.get('lat'): b['lat'],b['lng']=r['lat'],r['lng']
            if not b['postcode'] and r['postcode']: b['postcode']=r['postcode']
        else:
            closed_recs.append(r)
# ---- closed pool: union-find by slug/postcode (no live shops here) ----
par=list(range(len(closed_recs)))
def f(x):
    while par[x]!=x: par[x]=par[par[x]];x=par[x]
    return x
idx={}
for i,r in enumerate(closed_recs):
    for k in ([('s:'+r['slug']) if r['slug'] else None,('p:'+npc(r['postcode'])) if r['postcode'] else None]):
        if not k: continue
        if k in idx: par[f(i)]=f(idx[k])
        else: idx[k]=i
comp={}
for i,r in enumerate(closed_recs): comp.setdefault(f(i),[]).append(r)
for recs in comp.values():
    yrs={r['year'] for r in recs}
    slug=next((r['slug'] for r in recs if r['slug']),'hist')
    name=next((r['name'] for r in recs if r.get('name')),None) or slug.replace('-',' ').title()
    pc=next((r['postcode'] for r in recs if r['postcode']),None)
    ll=next(((r['lat'],r['lng']) for r in recs if r.get('lat')),(None,None))
    key='closed-'+slug
    B[key]=dict(slug=slug,name=name,lat=ll[0],lng=ll[1],postcode=pc,county=None,open=False,years=yrs)

# fill coords from slug maps; first/last
for b in B.values():
    if not b['lat'] and b['slug'] in slug2ll: b['lat'],b['lng']=slug2ll[b['slug']]
    if not b['postcode'] and b['slug'] in slug2pc: b['postcode']=slug2pc[b['slug']]
    b['first_seen']=min(b['years']); b['last_seen']=max(b['years'])

# ---- geocode missing ----
need=[b for b in B.values() if not b['lat']]
pcs=[b['postcode'] for b in need if b['postcode']]
if pcs:
    req=urllib.request.Request("https://api.postcodes.io/postcodes",data=json.dumps({"postcodes":pcs}).encode(),headers={"Content-Type":"application/json"})
    try:
        res=json.load(urllib.request.urlopen(req,timeout=60))
        g={npc(it['query']):(it['result']['latitude'],it['result']['longitude']) for it in res.get('result',[]) if it.get('result')}
        for b in need:
            if b['postcode'] and npc(b['postcode']) in g: b['lat'],b['lng']=g[npc(b['postcode'])]
    except Exception as e: print("pcio",e)
for b in B.values():
    if not b['lat'] and b['slug'] in TOWN:
        try:
            u="https://nominatim.openstreetmap.org/search?"+urllib.parse.urlencode({"q":TOWN[b['slug']]+", UK","format":"json","limit":1})
            j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"wenzels/1.0"}),timeout=30))
            if j: b['lat'],b['lng']=float(j[0]['lat']),float(j[0]['lon']); b['approx']=True
            time.sleep(1.1)
        except Exception as e: print("nom",b['slug'],e)

branches=sorted(B.values(),key=lambda b:(b['first_seen'],b['name']))
order=[2009,2015,2016,2019,2020,2021,2022,2023,2024,2026]
present={y:[b['slug'] for b in branches if y in b['years']] for y in order}
import csv
os.makedirs(OUT,exist_ok=True)
with open(f"{OUT}/wenzels_branches.csv","w",newline="") as fo:
    w=csv.writer(fo);w.writerow(["name","slug","county","postcode","lat","lng","status","first_seen_year","last_seen_year","years_present"])
    for b in branches:
        w.writerow([b['name'],b['slug'],b.get('county') or '',b['postcode'] or '',
            f"{b['lat']:.6f}" if b['lat'] else '',f"{b['lng']:.6f}" if b['lng'] else '',
            'open' if b['open'] else 'closed',b['first_seen'],b['last_seen'],'|'.join(map(str,sorted(b['years'])))])
ms=[(1975,1),(2008,11),(2009,len(present[2009])),(2013,26),(2015,len(present[2015])),(2016,len(present[2016])),
 (2019,len(present[2019])),(2020,len(present[2020])),(2021,len(present[2021])),(2022,len(present[2022])),
 (2023,len(present[2023])),(2024,len(present[2024])),(2025,109),(2026,len(present[2026]))]
json.dump({"milestones":[{"year":y,"count":c} for y,c in ms],"snapshot_years":order,
  "branches":[{"name":b['name'],"slug":b['slug'],"county":b.get('county'),"postcode":b['postcode'],
    "lat":round(b['lat'],6) if b['lat'] else None,"lng":round(b['lng'],6) if b['lng'] else None,
    "open":b['open'],"first_seen":b['first_seen'],"last_seen":b['last_seen'],"years":sorted(b['years']),
    "coord_approx":b.get('approx',False)} for b in branches]},open(f"{OUT}/wenzels_timeline.json","w"),indent=2)

print("=== reconciled snapshot counts ===")
for y in order: print(f"  {y}: {len(present[y])}")
print(f"\ndistinct ever: {len(branches)} | open: {sum(b['open'] for b in branches)} | closed: {sum(not b['open'] for b in branches)}")
mc=[b['slug'] for b in branches if not b['lat']]; print("missing coords:",mc or "none")
print("\n=== closed/relocated ===")
for b in sorted([b for b in branches if not b['open']],key=lambda x:x['first_seen']):
    print(f"  {b['name']:28s} {b['postcode'] or '?':9s} {b['first_seen']}-{b['last_seen']}")
