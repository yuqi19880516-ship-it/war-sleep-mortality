"""
Fetch uk.wikipedia hourly pageviews in YEARLY blocks (5 calls, not 53) and compute
the MONTHLY night-share trajectory (local 00-05h, UTC+2) across the whole war.
Fewer, larger calls = robust to flaky home internet (6-month blocks already worked).
Step-1 re-integration input: the survey anchors the absolute short-sleep level at one
point; this trajectory supplies the SHAPE of exposure across 2022-2026.
Saves traj_nightshare.json. Disk-cached per block. Unbuffered prints for live progress.
"""
import urllib.request, json, time, datetime, os, sys
H={'User-Agent':'circadian-shock-research/0.1 (academic; yuqi19880516@gmail.com)'}
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence"
CACHE=os.path.join(OUT,"figures","_cache"); os.makedirs(CACHE,exist_ok=True)
OFF=2

def get(a,b,tries=6):
    cf=os.path.join(CACHE,f'uk_{a}_{b}.json')
    if os.path.exists(cf):
        with open(cf) as fh: return json.load(fh)
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/uk.wikipedia/all-access/user/hourly/{a}/{b}'
    for t in range(tries):
        try:
            items=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90))['items']
            with open(cf,'w') as fh: json.dump(items,fh)
            return items
        except Exception as e:
            print(f"    retry {t+1}/{tries} ({type(e).__name__})",flush=True)
            if t==tries-1: raise
            time.sleep(2*(t+1))

blocks=[('2022010100','2022123123'),('2023010100','2023123123'),
        ('2024010100','2024123123'),('2025010100','2025123123'),
        ('2026010100','2026053123')]
night_local=set(range(0,6))
monthly={}  # 'YYYY-MM' -> [night, total]
for a,b in blocks:
    print(f"fetching {a[:4]} ...",flush=True)
    try: items=get(a,b)
    except Exception as e:
        print(f"  {a[:4]} FAILED {type(e).__name__}",flush=True); continue
    for it in items:
        ts=it['timestamp']; ym=ts[:4]+'-'+ts[4:6]; utch=int(ts[8:10]); v=it['views']
        loc=(utch+OFF)%24
        d=monthly.setdefault(ym,[0,0]); d[1]+=v
        if loc in night_local: d[0]+=v
    print(f"  {a[:4]} done",flush=True)

result={ym:round(100*n/t,3) for ym,(n,t) in sorted(monthly.items()) if t>0}
with open(os.path.join(OUT,'traj_nightshare.json'),'w') as fh:
    json.dump(result,fh,indent=0)
for ym,v in result.items(): print(f"{ym}  {v:5.2f}%",flush=True)
print(f"\nsaved {len(result)} months -> traj_nightshare.json",flush=True)
if result:
    vals=list(result.values())
    print(f"min {min(vals):.2f}  max {max(vals):.2f}  first {vals[0]:.2f}  last {vals[-1]:.2f}",flush=True)
