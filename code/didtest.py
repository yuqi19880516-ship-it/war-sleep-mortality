"""
Formal DiD / event-study inference for the invasion-week night-share step.
Design (robust to a single treated unit): a donor pool of ~20 unaffected European
Wikipedia editions as controls + Ukraine as treated, weekly night-share over ISO
weeks 1-17 of 2022 (invasion = week 8). Three pieces the re-review demanded:
 (1) EVENT-STUDY: per event-week tau, diff_tau = (UA_tau - UA_w7) - (ctrlmean_tau -
     ctrlmean_w7). Pre-period (tau<0) diffs ~0 => parallel trends; post jump = effect.
 (2) PERMUTATION INFERENCE: treat each edition in turn as 'treated', recompute its
     post-period ATT vs the remaining pool; permutation p = rank of UA's ATT.
 (3) SPECIFICATION CURVE: re-estimate UA's ATT under varied night-window definitions
     and pre/post window lengths.
Yearly-block-cached fetch (Jan-Apr 2022 only). Pure stdlib + arithmetic.
"""
import urllib.request, json, time, datetime, os, statistics
H={'User-Agent':'circadian-shock-research/0.1 (academic; yuqi19880516@gmail.com)'}
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence"; CACHE=os.path.join(OUT,"figures","_cache")
# edition -> local UTC offset (winter)
OFF={'uk':2,'pl':1,'cs':1,'de':1,'fr':1,'it':1,'nl':1,'sv':1,'ro':2,'hu':1,
     'bg':2,'hr':1,'sk':1,'sl':1,'fi':2,'da':1,'lt':2,'lv':2,'et':2,'el':2,'no':1}
# pt/es/ru excluded: multi-time-zone (Brazil/Latin America/11 Russian zones) corrupt
# the local-night window. el(Greece)+no(Norway) added as clean single-TZ controls.
TREATED='uk'
A,B='2022010100','2022043023'

def get(proj,tries=6):
    cf=os.path.join(CACHE,f'{proj}.wikipedia_{A}_{B}.json')
    if os.path.exists(cf):
        with open(cf) as fh: return json.load(fh)
    u=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{proj}.wikipedia/all-access/user/hourly/{A}/{B}'
    for t in range(tries):
        try:
            items=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90))['items']
            with open(cf,'w') as fh: json.dump(items,fh); return items
        except Exception as e:
            print(f"  {proj} retry {t+1}/{tries} {type(e).__name__}",flush=True)
            if t==tries-1: raise
            time.sleep(2*(t+1))

def weekly_nightshare(proj,off,night=range(0,6)):
    wk={}
    for it in get(proj):
        ts=it['timestamp']; y=int(ts[:4]);mo=int(ts[4:6]);da=int(ts[6:8]);utch=int(ts[8:10]);v=it['views']
        w=datetime.date(y,mo,da).isocalendar()[1]
        loc=(utch+off)%24
        d=wk.setdefault(w,[0,0]); d[1]+=v
        if loc in set(night): d[0]+=v
    return {w:100*n/t for w,(n,t) in wk.items() if t>0}

# fetch all
NS={}
for proj,off in OFF.items():
    try: NS[proj]=weekly_nightshare(proj,off)
    except Exception as e: print(f"{proj} FAIL {type(e).__name__}",flush=True)
print(f"editions fetched: {len(NS)}",flush=True)

WEEKS=list(range(1,18)); REF=7; INV=8
def diff_series(treated, pool, ns_map, weeks=WEEKS, ref=REF):
    """event-study diffs vs ref week: (T_w - T_ref) - (poolmean_w - poolmean_ref)"""
    out={}
    if ref not in ns_map[treated]: return None
    for w in weeks:
        if w not in ns_map[treated]: continue
        cm=[ns_map[c][w]-ns_map[c][ref] for c in pool if w in ns_map[c] and ref in ns_map[c]]
        if not cm: continue
        out[w]=(ns_map[treated][w]-ns_map[treated][ref])-statistics.mean(cm)
    return out
def att(treated,pool,ns_map,weeks=WEEKS,ref=REF,inv=INV):
    d=diff_series(treated,pool,ns_map,weeks,ref)
    if not d: return None
    post=[d[w] for w in d if w>=inv];
    return statistics.mean(post) if post else None

controls=[c for c in NS if c!=TREATED]
# (1) EVENT STUDY
es=diff_series(TREATED,controls,NS)
print("\n=== EVENT-STUDY: (Ukraine - control-pool) night-share diff vs week 7 ===")
print("event-wk  ISOwk   diff(pp)   (tau<0 pre / >=0 post; invasion=wk8,tau=0)")
for w in WEEKS:
    if w in es: print(f"  tau={w-INV:+d}    w{w:02d}    {es[w]:+6.2f}{'   <-- INVASION' if w==INV else ''}")
pre=[es[w] for w in es if w<INV and w!=REF]; post=[es[w] for w in es if w>=INV]
print(f"\nPRE-period mean |diff| = {statistics.mean([abs(x) for x in pre]):.2f}pp (parallel-trends: should be ~0)")
print(f"POST-period mean diff  = {statistics.mean(post):+.2f}pp  <-- DiD ATT")

# (2) PERMUTATION INFERENCE
ua_att=att(TREATED,controls,NS)
placebo=[]
for e in NS:
    # leave-treated-out: every placebo donor pool EXCLUDES the real treated unit (uk)
    # so Ukraine's own jump never contaminates any placebo's control mean.
    pool=[c for c in NS if c!=e and c!=TREATED]
    a=att(e,pool,NS)
    if a is not None: placebo.append((e,a))
placebo.sort(key=lambda x:-x[1])
rank=[e for e,_ in placebo].index(TREATED)+1
pval=rank/len(placebo)
print(f"\n=== PERMUTATION INFERENCE (n={len(placebo)} editions as placebo-treated) ===")
print(f"Ukraine ATT = {ua_att:+.2f}pp ; rank {rank}/{len(placebo)} ; permutation p = {pval:.3f}")
print("top placebo effects:", [(e,round(a,2)) for e,a in placebo[:6]])

# (3) SPECIFICATION CURVE
print("\n=== SPECIFICATION CURVE: Ukraine ATT under varied specs ===")
specs=[("night 00-05, w1-17", range(0,6), WEEKS, REF),
       ("night 00-06", range(0,7), WEEKS, REF),
       ("night 23-05", [23,0,1,2,3,4], WEEKS, REF),
       ("night 01-05", range(1,6), WEEKS, REF),
       ("ref=w6", range(0,6), WEEKS, 6),
       ("window w3-14", range(0,6), list(range(3,15)), REF)]
for name,night,weeks,ref in specs:
    nm={p:weekly_nightshare(p,OFF[p],night) for p in NS}
    a=att(TREATED,[c for c in nm if c!=TREATED],nm,weeks,ref)
    pl=[ (e,att(e,[c for c in nm if c!=e and c!=TREATED],nm,weeks,ref)) for e in nm]
    pl=[(e,v) for e,v in pl if v is not None]; pl.sort(key=lambda x:-x[1])
    r=[e for e,_ in pl].index(TREATED)+1
    print(f"  {name:22s}  ATT={a:+.2f}pp  rank {r}/{len(pl)}  p={r/len(pl):.3f}")
json.dump({'event_study':es,'ua_att':ua_att,'pval':pval,'rank':rank,'n':len(placebo)},
          open(os.path.join(OUT,'did_results.json'),'w'),indent=0)
print("\nsaved -> did_results.json",flush=True)
