import urllib.request, json, time, datetime
H={'User-Agent':'circadian-shock-research/0.1 (academic research; yuqi19880516@gmail.com)'}
def get(proj,a,b,tries=8):
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{proj}/all-access/user/hourly/{a}/{b}'
    for t in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120))
        except Exception:
            if t==tries-1: raise
            time.sleep(2*(t+1))
# quake 2023-02-06 04:17 local (UTC+3) = 2023-02-06 01:17 UTC
pv={}
for it in get('tr.wikipedia','2023020400','2023020823')['items']:
    ts=it['timestamp']; pv[(int(ts[6:8]),int(ts[8:10]))]=it['views']  # (day, UTC-hour)
print("Turkish Wikipedia hourly pageviews, Feb 4-8 2023.  local = UTC+3.  QUAKE 04:17 local = 01:17 UTC Feb6")
print("local_hr  UTC_hr   Feb4    Feb5    Feb6     Feb7    Feb8")
for utch in range(0,12):
    loc=(utch+3)%24
    row=[pv.get((d,utch),0) for d in (4,5,6,7,8)]
    star=' <-- quake hour' if utch in (1,2) else ''
    print(f"  {loc:02d}      {utch:02d}    "+"  ".join(f"{v:6d}" for v in row)+star)
# deep-dawn (local 04-07 = UTC 01-04) total per day, ratio Feb6 vs neighbors
def dawn(d): return sum(pv.get((d,u),0) for u in (1,2,3,4))
base=(dawn(4)+dawn(5)+dawn(7)+dawn(8))/4
print(f"\nDEEP-DAWN (local 04-07h) pageviews:  Feb4={dawn(4)}  Feb5={dawn(5)}  Feb6={dawn(6)}  Feb7={dawn(7)}  Feb8={dawn(8)}")
print(f"Feb6 dawn vs avg(Feb4,5,7,8)={base:.0f}  ->  x{dawn(6)/base:.2f}")
