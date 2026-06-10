import urllib.request, json, datetime, math, time
H={'User-Agent':'consequence-research/0.1 (academic; yuqi19880516@gmail.com)'}
def jget(u,tries=6):
    for t in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90))
        except Exception:
            if t==tries-1: raise
            time.sleep(2*(t+1))
# country -> (eurostat geo, wikipedia project)
C={'IT':'it','ES':'es','FR':'fr','DE':'de','PL':'pl','PT':'pt','NL':'nl','SE':'sv','NO':'no',
   'FI':'fi','DK':'da','CZ':'cs','HU':'hu','RO':'ro','EL':'el','BG':'bg','HR':'hr','SK':'sk',
   'SI':'sl','LT':'lt','LV':'lv','EE':'et'}
# --- 1) Eurostat monthly births -> COVID birth dip ---
geos='&'.join('geo='+g for g in C)
d=jget(f'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/demo_fmonth?format=JSON&{geos}&sinceTimePeriod=2018')
ids=d['id']; sizes=d['size']; dim=d['dimension']; val=d['value']
rev={k:{v:kk for kk,v in dim[k]['category']['index'].items()} for k in ids}
def dec(flat):
    o={}; r=flat
    for i in range(len(ids)-1,-1,-1): o[ids[i]]=rev[ids[i]][r%sizes[i]]; r//=sizes[i]
    return o
B={}  # (geo, 'YYYY-MM') -> births
for k,v in val.items():
    c=dec(int(k)); mo=c.get('month')
    if mo and mo.startswith('M') and mo!='TOTAL': B[(c['geo'],c['time']+'-'+mo[1:])]=v
def dip(g):
    def s(yrs,ms): 
        vs=[B.get((g,f'{y}-{m:02d}')) for y in yrs for m in ms]; vs=[x for x in vs if x]
        return sum(vs)/len(vs) if vs else None
    covid=s(['2020'],[12])  # Dec2020 conceived ~Mar2020
    covid2=s(['2021'],[1,2])
    base=s(['2018','2019'],[12]); base2=s(['2019','2020'],[1,2])
    if None in (covid,covid2,base,base2): return None
    return 100*((covid+covid2)/(base+base2)-1)
# --- 2) Wikipedia lockdown circadian disruption ---
def hourly(proj,a,b):
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{proj}.wikipedia/all-access/user/hourly/{a}00/{b}23'
    return {(it['timestamp'][:8],int(it['timestamp'][8:10])):it['views'] for it in jget(u)['items']}
def profile(pv):
    prof=[0.0]*24; 
    for (day,h),v in pv.items():
        dt=datetime.date(int(day[:4]),int(day[4:6]),int(day[6:8]))
        if dt.isoweekday()<=5: prof[h]+=v   # weekdays only
    s=sum(prof) or 1; return [x/s for x in prof]
def disruption(proj):
    base=profile(hourly(proj,'20200106','20200221'))   # pre-lockdown weekdays
    lock=profile(hourly(proj,'20200401','20200430'))    # hard-lockdown weekdays
    return 0.5*sum(abs(a-b) for a,b in zip(base,lock))   # total-variation distance 0..1
rows=[]
for g,proj in C.items():
    bd=dip(g)
    if bd is None: continue
    try: dis=disruption(proj)
    except Exception as e: continue
    rows.append((g,dis,bd)); time.sleep(0.2)
# --- 3) correlate ---
def pear(xs,ys):
    n=len(xs);mx=sum(xs)/n;my=sum(ys)/n
    sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys));sxx=sum((x-mx)**2 for x in xs);syy=sum((y-my)**2 for y in ys)
    return sxy/math.sqrt(sxx*syy) if sxx*syy else float('nan')
rows.sort(key=lambda r:-r[1])
print("country  lockdown_disruption  COVID_birth_dip(%)")
for g,dis,bd in rows: print(f"  {g}      {dis:.4f}            {bd:+6.1f}")
xs=[r[1] for r in rows]; ys=[r[2] for r in rows]
r=pear(xs,ys); n=len(xs); t=r*math.sqrt((n-2)/(1-r*r)) if abs(r)<1 else float('inf')
print(f"\nn={n}  Pearson(disruption, birth_dip) = {r:+.3f}   t={t:+.2f}")
print("HYPOTHESIS: bigger lockdown rhythm disruption -> bigger (more negative) birth dip => NEGATIVE r")
