"""
Generate the 4 manuscript figures from open data.
  Fig 1  Ukraine diurnal profile pre- vs post-invasion (night-share reshape)
  Fig 2  Weekly night-share DiD: Ukraine vs Poland (vs Russia), Jan-Apr 2022
  Fig 3  Air-raid dose-response: detrended alert-minutes vs detrended night-share
  Fig 4  Turkiye 2023 earthquake: hourly readership, deep-dawn spike at 04:17
Saves PNGs to consequence/figures/. Robust to flaky network (retries); prints a
status line per figure so a partial run still tells us what succeeded.
"""
import urllib.request, json, csv, datetime, math, time, os
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H={'User-Agent':'circadian-shock-research/0.1 (academic; yuqi19880516@gmail.com)'}
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence/figures"
CSV="/Users/xinchuanxueyuan/Documents/nature/circadian-shock/alerts_en.csv"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'figure.dpi':300,'font.size':10,'axes.grid':True,'grid.alpha':.25,
                     'axes.spines.top':False,'axes.spines.right':False})

CACHE=os.path.join(OUT,"_cache"); os.makedirs(CACHE,exist_ok=True)
def get(proj,a,b,tries=8):
    cf=os.path.join(CACHE,f'{proj}_{a}_{b}.json')
    if os.path.exists(cf):
        with open(cf) as fh: return json.load(fh)
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{proj}/all-access/user/hourly/{a}/{b}'
    for t in range(tries):
        try:
            items=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120))['items']
            with open(cf,'w') as fh: json.dump(items,fh)
            return items
        except Exception as e:
            if t==tries-1: raise
            time.sleep(2*(t+1))

OFF={'uk.wikipedia':2,'pl.wikipedia':1,'ru.wikipedia':3,'tr.wikipedia':3,'el.wikipedia':2}

# ---------- shared fetch: uk Jan1-Jul1 2022 hourly ----------
def hourly_map(items):
    m={}
    for it in items:
        ts=it['timestamp']; m[(int(ts[:4]),int(ts[4:6]),int(ts[6:8]),int(ts[8:10]))]=it['views']
    return m

done=[]

# ====================== FIG 1 + shared uk data ======================
try:
    uk=hourly_map(get('uk.wikipedia','2022010100','2022070123'))
    def local_profile(m,off,d0,d1):
        prof=[0.0]*24
        d=d0
        while d<=d1:
            for utch in range(24):
                v=m.get((d.year,d.month,d.day,utch),0)
                prof[(utch+off)%24]+=v
            d+=datetime.timedelta(days=1)
        s=sum(prof) or 1
        return [100*x/s for x in prof]
    pre =local_profile(uk,2,datetime.date(2022,1,20),datetime.date(2022,2,23))   # baseline
    post=local_profile(uk,2,datetime.date(2022,2,28),datetime.date(2022,3,13))   # peak weeks 9-10 (matches DiD)
    ns_pre=sum(pre[h] for h in range(0,6)); ns_post=sum(post[h] for h in range(0,6))
    fig,ax=plt.subplots(figsize=(6.4,4.0))
    hrs=list(range(24))
    ax.axvspan(-0.5,5.5,color='#1f3b73',alpha=.07,zorder=0,label='local night 00–05h')
    ax.plot(hrs,pre ,'-o',ms=3,color='#5a8f3c',label=f'before invasion (Jan–23 Feb): night {ns_pre:.1f}%')
    ax.plot(hrs,post,'-o',ms=3,color='#c0392b',label=f'invasion peak (wk 9–10): night {ns_post:.1f}%')
    ax.set_xlabel('hour of day (local, UTC+2)'); ax.set_ylabel('% of daily activity')
    ax.set_xticks(range(0,24,3)); ax.set_xlim(-0.5,23.5)
    ax.set_title('Fig 1  Ukraine’s diurnal rhythm deformed at the invasion\nnight activity rises, daytime peak flattens',fontsize=10)
    ax.legend(fontsize=8,loc='upper left')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig1_diurnal_reshape.png'); plt.close(fig)
    done.append(f'FIG1 ok  night-share {ns_pre:.1f}% -> {ns_post:.1f}%')
except Exception as e:
    done.append(f'FIG1 FAIL {type(e).__name__} {e}')

# ====================== FIG 2  DiD weekly night-share ======================
try:
    def weekly_nightshare(proj,off,m=None):
        if m is None: m=hourly_map(get(proj,'2022010100','2022043023'))
        night=set((lh-off)%24 for lh in range(0,6))
        wk=defaultdict(lambda:[0,0])
        for (y,mo,da,h),v in m.items():
            if y!=2022 or mo>4: continue
            wkn=datetime.date(y,mo,da).isocalendar()[1]
            wk[wkn][1]+=v
            if h in night: wk[wkn][0]+=v
        return {w:100*a/b for w,(a,b) in wk.items() if b>0}
    uk_w=weekly_nightshare('uk.wikipedia',2,uk)
    pl_w=weekly_nightshare('pl.wikipedia',1)
    ru_w=weekly_nightshare('ru.wikipedia',3)
    weeks=sorted(set(uk_w)|set(pl_w)|set(ru_w)); weeks=[w for w in weeks if w<=17]
    fig,ax=plt.subplots(figsize=(6.4,4.0))
    ax.axvline(8,color='k',ls='--',lw=1,alpha=.7); ax.text(8.1,ax.get_ylim()[1],'invasion\nFeb 24',fontsize=7,va='top')
    ax.plot(weeks,[uk_w.get(w,float('nan')) for w in weeks],'-o',ms=4,color='#c0392b',label='Ukraine (bombarded)')
    ax.plot(weeks,[pl_w.get(w,float('nan')) for w in weeks],'-s',ms=4,color='#2471a3',label='Poland (control)')
    ax.plot(weeks,[ru_w.get(w,float('nan')) for w in weeks],'-^',ms=3,color='#999999',label='Russia (11 TZ, not a control)')
    ax.set_xlabel('ISO week, 2022'); ax.set_ylabel('night share (% activity in local 00–05h)')
    ax.set_title('Fig 2  The rupture is war-specific\nUkraine steps up at the invasion week; Poland stays flat',fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f'{OUT}/figED1_did_poland.png'); plt.close(fig)
    done.append(f"FIG2 ok  UA w7={uk_w.get(7,float('nan')):.1f} w8={uk_w.get(8,float('nan')):.1f} w9={uk_w.get(9,float('nan')):.1f}")
except Exception as e:
    done.append(f'FIG2 FAIL {type(e).__name__} {e}')

# ====================== FIG 3  dose-response scatter ======================
try:
    START=datetime.date(2022,2,25); END=datetime.date(2022,6,30)
    def night_bounds(D):
        s=datetime.datetime(D.year,D.month,D.day,22,tzinfo=datetime.timezone.utc); return s,s+datetime.timedelta(hours=6)
    alert_min=defaultdict(float)
    with open(CSV) as f:
        for row in csv.DictReader(f):
            try:
                s=datetime.datetime.fromisoformat(row['started_at']); e=datetime.datetime.fromisoformat(row['finished_at'])
            except: continue
            h=s.hour
            if h>=22: D=s.date()
            elif h<4: D=(s-datetime.timedelta(days=1)).date()
            else: continue
            ns,ne=night_bounds(D); ov=(min(e,ne)-max(s,ns)).total_seconds()/60
            if ov>0: alert_min[D]+=ov
    def vh(dt): return uk.get((dt.year,dt.month,dt.day,dt.hour),0)
    days=[]; D=START
    while D<=END: days.append(D); D+=datetime.timedelta(days=1)
    amin=[]; nshare=[]
    for D in days:
        ns,ne=night_bounds(D)
        night=sum(vh(ns+datetime.timedelta(hours=k)) for k in range(6))
        win=sum(vh(datetime.datetime(D.year,D.month,D.day,12,tzinfo=datetime.timezone.utc)+datetime.timedelta(hours=k)) for k in range(24))
        amin.append(alert_min.get(D,0.0)); nshare.append(100*night/win if win else float('nan'))
    def detrend(v,w=7):
        out=[]
        for i in range(len(v)):
            lo=max(0,i-w//2); hi=min(len(v),i+w//2+1); m=sum(v[lo:hi])/(hi-lo); out.append(v[i]-m)
        return out
    dx=detrend(amin); dy=detrend(nshare)
    pts=[(a,b) for a,b in zip(dx,dy) if not(math.isnan(a) or math.isnan(b))]
    n=len(pts); mx=sum(a for a,_ in pts)/n; my=sum(b for _,b in pts)/n
    sxy=sum((a-mx)*(b-my) for a,b in pts); sxx=sum((a-mx)**2 for a,_ in pts); syy=sum((b-my)**2 for _,b in pts)
    r=sxy/math.sqrt(sxx*syy); slope=sxy/sxx; intc=my-slope*mx
    fig,ax=plt.subplots(figsize=(6.4,4.0))
    ax.scatter([a for a,_ in pts],[b for _,b in pts],s=16,color='#c0392b',alpha=.6,edgecolor='none')
    xs=[min(a for a,_ in pts),max(a for a,_ in pts)]
    ax.plot(xs,[slope*x+intc for x in xs],'-',color='k',lw=1.5)
    ax.axhline(0,color='#888',lw=.6); ax.axvline(0,color='#888',lw=.6)
    ax.set_xlabel('air-raid intensity, detrended  (oblast-alert-minutes, deep night)')
    ax.set_ylabel('night share, detrended  (pp)')
    ax.set_title(f'Fig 3  The rupture is bomb-driven  (n={n} nights)\nwithin-week dose-response, Pearson r = {r:+.2f}',fontsize=10)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig3_doseresponse.png'); plt.close(fig)
    done.append(f'FIG3 ok  detrended r={r:+.3f} n={n}')
except Exception as e:
    done.append(f'FIG3 FAIL {type(e).__name__} {e}')

# ====================== FIG 4  Turkiye quake hourly ======================
try:
    def quake_hourly(proj,off):
        m={}
        for it in get(proj,'2023020400','2023020823'):
            ts=it['timestamp']; m[(int(ts[6:8]),int(ts[8:10]))]=it['views']
        # local-hour profile per day, normalized within day to compare shapes
        return m
    tr=quake_hourly('tr.wikipedia',3); el=quake_hourly('el.wikipedia',2)
    # plot deep-dawn window across Feb4-8: local hour on x within each day, but simplest:
    # show local-hour curve for Feb6 (quake day) vs mean of neighbor days, for TR; EL as control.
    def curve(m,off,day,neighbors):
        prof=[m.get((day,(lh-off)%24),0) for lh in range(24)]
        base=[sum(m.get((d,(lh-off)%24),0) for d in neighbors)/len(neighbors) for lh in range(24)]
        return prof,base
    tr6,trb=curve(tr,3,6,[4,5,7,8]);
    fig,ax=plt.subplots(figsize=(6.4,4.0))
    hrs=list(range(24))
    ax.axvspan(3.5,7.5,color='#1f3b73',alpha=.07,zorder=0,label='deep dawn 04–07h')
    ax.plot(hrs,trb,'-o',ms=3,color='#888',label='neighbouring days (Feb 4,5,7,8)')
    ax.plot(hrs,tr6,'-o',ms=3,color='#c0392b',label='quake day (Feb 6)')
    ax.axvline(4+17/60,color='k',ls='--',lw=1); ax.text(4.4,ax.get_ylim()[1],'04:17\nrupture',fontsize=7,va='top')
    dawn6=sum(tr6[h] for h in (4,5,6,7)); dawnb=sum(trb[h] for h in (4,5,6,7))
    ax.set_xlabel('hour of day (local, UTC+3)'); ax.set_ylabel('Turkish Wikipedia pageviews / h')
    ax.set_xticks(range(0,24,3)); ax.set_xlim(-0.5,23.5)
    ax.set_title(f'Fig 4  Independent replication: 2023 Türkiye earthquake\ndeep-dawn surge ×{dawn6/dawnb:.2f}, time-locked to 04:17',fontsize=10)
    ax.legend(fontsize=8,loc='upper left')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig4_quake_replication.png'); plt.close(fig)
    done.append(f'FIG4 ok  deep-dawn x{dawn6/dawnb:.2f}')
except Exception as e:
    done.append(f'FIG4 FAIL {type(e).__name__} {e}')

print("\n".join(done))
print("figures dir:",OUT)
