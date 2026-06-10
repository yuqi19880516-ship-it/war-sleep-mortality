"""
De-seasonalize the night-share trajectory: fetch PRE-WAR pre-COVID baseline years
(2018, 2019), build a month-of-year climatology, and express the war years (2022-2026)
as ANOMALIES vs that baseline. If the war years show a sustained POSITIVE anomaly that
grows, that is the season-controlled exposure-persistence signal that can honestly feed
the burden (Step 1) and substantiate the post-war future claim — rather than the raw,
season-confounded level. 2020-2021 are skipped from the baseline (COVID lockdowns
disrupted rhythms). Reuses cached yearly blocks.
"""
import urllib.request, json, time, os
H={'User-Agent':'circadian-shock-research/0.1 (academic; yuqi19880516@gmail.com)'}
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence"
CACHE=os.path.join(OUT,"figures","_cache")
OFF=2; night_local=set(range(0,6))

def get(a,b,tries=6):
    cf=os.path.join(CACHE,f'uk_{a}_{b}.json')
    if os.path.exists(cf):
        with open(cf) as fh: return json.load(fh)
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/uk.wikipedia/all-access/user/hourly/{a}/{b}'
    for t in range(tries):
        try:
            items=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90))['items']
            with open(cf,'w') as fh: json.dump(items,fh); return items
        except Exception as e:
            print(f"  retry {t+1}/{tries} {type(e).__name__}",flush=True)
            if t==tries-1: raise
            time.sleep(2*(t+1))

def monthly_ns(block):
    items=get(*block); m={}
    for it in items:
        ts=it['timestamp']; ym=ts[:4]+'-'+ts[4:6]; mo=ts[4:6]; utch=int(ts[8:10]); v=it['views']
        loc=(utch+OFF)%24
        d=m.setdefault(ym,[0,0]); d[1]+=v
        if loc in night_local: d[0]+=v
    return {ym:100*n/t for ym,(n,t) in m.items() if t>0}

# baseline pre-war pre-COVID
base={}
for yr in ('2018','2019'):
    print(f"fetching baseline {yr} ...",flush=True)
    base.update(monthly_ns((f'{yr}010100',f'{yr}123123')))
clim={}  # month '01'..'12' -> mean night-share across 2018-2019
for mo in range(1,13):
    vals=[base[f'{yr}-{mo:02d}'] for yr in ('2018','2019') if f'{yr}-{mo:02d}' in base]
    if vals: clim[f'{mo:02d}']=sum(vals)/len(vals)
print("\nseasonal climatology (2018-2019 mean night-share by month):")
for mo in range(1,13): print(f"  {mo:02d}: {clim.get(f'{mo:02d}',float('nan')):5.2f}%",flush=True)

# war years from saved trajectory
with open(os.path.join(OUT,'traj_nightshare.json')) as fh: war=json.load(fh)
print("\nWAR-YEAR ANOMALY vs 2018-2019 seasonal baseline (pp above normal for that month):")
anom={}
for ym,v in war.items():
    mo=ym[5:7]
    if mo in clim:
        a=v-clim[mo]; anom[ym]=round(a,2)
        print(f"  {ym}  raw {v:5.2f}%  - clim {clim[mo]:5.2f}%  = {a:+5.2f}pp",flush=True)
# yearly mean anomaly = season-controlled exposure level per year
print("\nSEASON-CONTROLLED yearly mean anomaly (the exposure-persistence signal):")
for yr in ('2022','2023','2024','2025','2026'):
    vs=[a for ym,a in anom.items() if ym[:4]==yr]
    if vs: print(f"  {yr}: mean +{sum(vs)/len(vs):+.2f}pp over normal  (n={len(vs)} months)",flush=True)
with open(os.path.join(OUT,'traj_anomaly.json'),'w') as fh: json.dump(anom,fh,indent=0)
print("\nsaved -> traj_anomaly.json",flush=True)
