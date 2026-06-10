import urllib.request, json, csv, datetime, math, sys
from collections import defaultdict
H={'User-Agent':'circadian-shock-research/0.1 (academic research; yuqi19880516@gmail.com)'}
CSV="/Users/xinchuanxueyuan/Documents/nature/circadian-shock/alerts_en.csv"
START=datetime.date(2022,2,25); END=datetime.date(2022,6,30)
# --- night window: UTC 22:00 of D .. 04:00 of D+1 (~local 00-06 at UTC+2) ---
def night_bounds(D):
    s=datetime.datetime(D.year,D.month,D.day,22,tzinfo=datetime.timezone.utc)
    e=s+datetime.timedelta(hours=6)
    return s,e
# --- alerts: overlap minutes per night + distinct oblasts ---
alert_min=defaultdict(float); alert_obl=defaultdict(set)
with open(CSV) as f:
    for row in csv.DictReader(f):
        try:
            s=datetime.datetime.fromisoformat(row['started_at']); e=datetime.datetime.fromisoformat(row['finished_at'])
        except: continue
        if e< datetime.datetime(2022,2,24,tzinfo=datetime.timezone.utc) or s> datetime.datetime(2022,7,2,tzinfo=datetime.timezone.utc): continue
        # candidate night date = date of s if hour>=22 else date-1 if hour<4 else daytime(skip)
        h=s.hour
        if h>=22: D=s.date()
        elif h<4: D=(s-datetime.timedelta(days=1)).date()
        else: continue
        ns,ne=night_bounds(D)
        ov=(min(e,ne)-max(s,ns)).total_seconds()/60
        if ov>0: alert_min[D]+=ov; alert_obl[D].add(row['region'])
# --- wikipedia hourly pageviews uk ---
def get(proj,a,b,tries=8):
    import time
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{proj}/all-access/user/hourly/{a}/{b}'
    for t in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120))
        except Exception as e:
            if t==tries-1: raise
            time.sleep(2*(t+1))
pv={}
for it in get('uk.wikipedia','2022022400','2022070123')['items']:
    ts=it['timestamp']; pv[(int(ts[:4]),int(ts[4:6]),int(ts[6:8]),int(ts[8:10]))]=it['views']
def vh(dt): return pv.get((dt.year,dt.month,dt.day,dt.hour),0)
# --- build nightly series ---
days=[]; D=START
while D<=END: days.append(D); D+=datetime.timedelta(days=1)
amin=[]; aobl=[]; nshare=[]; nabs=[]
for D in days:
    ns,ne=night_bounds(D)
    night=sum(vh(ns+datetime.timedelta(hours=k)) for k in range(6))
    win=sum(vh(datetime.datetime(D.year,D.month,D.day,12,tzinfo=datetime.timezone.utc)+datetime.timedelta(hours=k)) for k in range(24))
    amin.append(alert_min.get(D,0.0)); aobl.append(len(alert_obl.get(D,()))); nabs.append(night)
    nshare.append(100*night/win if win else float('nan'))
def pearson(x,y):
    p=[(a,b) for a,b in zip(x,y) if not(math.isnan(a) or math.isnan(b))]
    n=len(p); mx=sum(a for a,_ in p)/n; my=sum(b for _,b in p)/n
    sxy=sum((a-mx)*(b-my) for a,b in p); sx=math.sqrt(sum((a-mx)**2 for a,_ in p)); sy=math.sqrt(sum((b-my)**2 for _,b in p))
    return sxy/(sx*sy) if sx*sy else float('nan')
def rank(v):
    idx=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v)
    for k,i in enumerate(idx): r[i]=k
    return r
def detrend(v,w=7):
    out=[]
    for i in range(len(v)):
        lo=max(0,i-w//2); hi=min(len(v),i+w//2+1); m=sum(v[lo:hi])/(hi-lo); out.append(v[i]-m)
    return out
def diff(v): return [v[i]-v[i-1] for i in range(1,len(v))]
print(f"nights={len(days)}  ({START}..{END})")
print(f"RAW      Pearson(alert_min, night_share)   = {pearson(amin,nshare):+.3f}")
print(f"RAW      Spearman(alert_min, night_share)  = {pearson(rank(amin),rank(nshare)):+.3f}")
print(f"RAW      Pearson(n_oblasts, night_share)   = {pearson([float(x) for x in aobl],nshare):+.3f}")
print(f"DETREND  Pearson(alert_min, night_share)   = {pearson(detrend(amin),detrend(nshare)):+.3f}   <-- within-week, key test")
print(f"DETREND  Spearman(alert_min, night_share)  = {pearson(rank(detrend(amin)),rank(detrend(nshare))):+.3f}")
print(f"1st-DIFF Pearson(d alert_min, d night_share)= {pearson(diff(amin),diff(nshare)):+.3f}")
print(f"RAW      Pearson(alert_min, night_ABS pv)   = {pearson(amin,[float(x) for x in nabs]):+.3f}")
# show 8 highest-alert nights
order=sorted(range(len(days)),key=lambda i:amin[i],reverse=True)[:8]
print("\ntop-8 alert nights:  date        alert_min  n_obl  night_share%")
for i in sorted(order,key=lambda i:days[i]):
    print(f"   {days[i]}   {amin[i]:8.0f}   {aobl[i]:3d}    {nshare[i]:5.2f}")
