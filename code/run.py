import urllib.request, json, sys, datetime, time
from collections import defaultdict
H={'User-Agent':'circadian-shock-research/0.1 (academic research; yuqi19880516@gmail.com)'}
OFF={'uk.wikipedia':2,'pl.wikipedia':1,'ru.wikipedia':3}
def get(proj,start,end,tries=6):
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{proj}/all-access/user/hourly/{start}/{end}'
    for t in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120))
        except Exception as e:
            if t==tries-1: raise
            time.sleep(2*(t+1))
def night_utc(off): return {(lh-off)%24 for lh in range(0,6)}
res={}
for proj in OFF:
    d=get(proj,'2022010100','2022043023'); items=d['items']
    nh=night_utc(OFF[proj]); wk=defaultdict(lambda:[0,0])
    for it in items:
        ts=it['timestamp']; y=int(ts[:4]);mo=int(ts[4:6]);da=int(ts[6:8]);h=int(ts[8:10]);v=it['views']
        wkn=datetime.date(y,mo,da).isocalendar()[1]
        wk[wkn][1]+=v
        if h in nh: wk[wkn][0]+=v
    res[proj]={w:100*a/b for w,(a,b) in wk.items() if b>0}
    sys.stderr.write(f'done {proj} weeks={len(res[proj])}\n'); sys.stderr.flush()
weeks=sorted(set().union(*[set(r) for r in res.values()]))
print("ISOweek  date(Mon)    uk_night%  pl_night%  ru_night%   (invasion Feb24 = wk8)")
for w in weeks:
    try: mon=datetime.date.fromisocalendar(2022,w,1).isoformat()
    except: mon='?'
    u=res['uk.wikipedia'].get(w,float('nan')); p=res['pl.wikipedia'].get(w,float('nan')); r=res['ru.wikipedia'].get(w,float('nan'))
    print(f"w{w:02d}   {mon}    {u:6.2f}     {p:6.2f}     {r:6.2f}{'  <== INVASION' if w==8 else ''}")
