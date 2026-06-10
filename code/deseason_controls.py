"""
Placebo for Fig 7: run the IDENTICAL 2018-2019-referenced night-share anomaly on
UNAFFECTED control editions (Poland pl, Czech cs). If their anomalies ALSO rise over
2022-2026, the Ukrainian 'worsening' is secular/platform drift, not war — and the
'worsening' claim must be dropped (persistence then rests solely on post-conflict
cohorts). If they stay flat while Ukraine rises, secular drift is ruled out (though
Ukraine-specific composition drift, e.g. diaspora, would remain). Yearly blocks, cached.
"""
import urllib.request, json, time, os
H={'User-Agent':'circadian-shock-research/0.1 (academic; yuqi19880516@gmail.com)'}
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence"
CACHE=os.path.join(OUT,"figures","_cache")
OFF={'pl.wikipedia':1,'cs.wikipedia':1,'de.wikipedia':1,'fr.wikipedia':1}
night_local=set(range(0,6))

def get(proj,a,b,tries=6):
    cf=os.path.join(CACHE,f'{proj}_{a}_{b}.json')
    if os.path.exists(cf):
        with open(cf) as fh: return json.load(fh)
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{proj}/all-access/user/hourly/{a}/{b}'
    for t in range(tries):
        try:
            items=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90))['items']
            with open(cf,'w') as fh: json.dump(items,fh); return items
        except Exception as e:
            print(f"  retry {t+1}/{tries} {type(e).__name__}",flush=True)
            if t==tries-1: raise
            time.sleep(2*(t+1))

def monthly_ns(proj,off,block):
    m={}
    for it in get(proj,*block):
        ts=it['timestamp']; ym=ts[:4]+'-'+ts[4:6]; utch=int(ts[8:10]); v=it['views']
        loc=(utch+off)%24
        d=m.setdefault(ym,[0,0]); d[1]+=v
        if loc in night_local: d[0]+=v
    return {ym:100*n/t for ym,(n,t) in m.items() if t>0}

years=['2018','2019','2022','2023','2024','2025','2026']
def block(y): return (f'{y}010100', f'{y}053123' if y=='2026' else f'{y}123123')

uk=json.load(open(os.path.join(OUT,'traj_anomaly.json')))
uk_ym={yr: sum(a for k,a in uk.items() if k[:4]==yr)/max(1,len([k for k in uk if k[:4]==yr]))
       for yr in ('2022','2023','2024','2025','2026')}

print(f"{'year':6} | {'UKRAINE':>9} | "+" | ".join(f"{p[:2].upper():>9}" for p in OFF))
print("-"*48)
ctrl={}
for proj,off in OFF.items():
    print(f"fetching {proj} ...",flush=True)
    ns={}
    for y in years: ns.update(monthly_ns(proj,off,block(y)))
    clim={f'{mo:02d}': (lambda v:[x for x in v if x])([ns.get(f'{yr}-{mo:02d}') for yr in ('2018','2019')])
          for mo in range(1,13)}
    clim={k:(sum(v)/len(v) if v else None) for k,v in clim.items()}
    anom={ym:(v-clim[ym[5:7]]) for ym,v in ns.items() if ym[:4]>='2022' and clim.get(ym[5:7]) is not None}
    ctrl[proj]={yr: sum(a for k,a in anom.items() if k[:4]==yr)/max(1,len([k for k in anom if k[:4]==yr]))
                for yr in ('2022','2023','2024','2025','2026')}
for yr in ('2022','2023','2024','2025','2026'):
    row=f"{yr:6} | {uk_ym[yr]:>+8.2f} | "+" | ".join(f"{ctrl[p][yr]:>+8.2f}" for p in OFF)
    print(row,flush=True)
print("\nINTERPRETATION: if controls also rise ~like Ukraine -> secular drift, drop 'worsening'.")
print("if controls flat while Ukraine rises -> secular drift ruled out (diaspora confound remains).")
json.dump(ctrl,open(os.path.join(OUT,'traj_controls.json'),'w'),indent=0)
