"""Fig 8 — event-study with placebo envelope. Ukraine (treated) vs each control edition's
own placebo event-study (gray), diffs vs invasion-1 week. Parallel-trends pre-period +
the invasion step/peak/decay + permutation p annotated."""
import json, os, datetime, statistics
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence"; CACHE=os.path.join(OUT,"figures","_cache")
OFF={'uk':2,'pl':1,'cs':1,'de':1,'fr':1,'it':1,'nl':1,'sv':1,'ro':2,'hu':1,
     'bg':2,'hr':1,'sk':1,'sl':1,'fi':2,'da':1,'lt':2,'lv':2,'et':2,'el':2,'no':1}
A,B='2022010100','2022043023'; WEEKS=list(range(1,18)); REF=7; INV=8
plt.rcParams.update({'figure.dpi':300,'font.size':10,'axes.grid':True,'grid.alpha':.25,
                     'axes.spines.top':False,'axes.spines.right':False})
def weekly(proj,off):
    p=os.path.join(CACHE,f'{proj}.wikipedia_{A}_{B}.json')
    if not os.path.exists(p): return None
    wk={}
    for it in json.load(open(p)):
        ts=it['timestamp']; w=datetime.date(int(ts[:4]),int(ts[4:6]),int(ts[6:8])).isocalendar()[1]
        loc=(int(ts[8:10])+off)%24; d=wk.setdefault(w,[0,0]); d[1]+=it['views']
        if loc in {0,1,2,3,4,5}: d[0]+=it['views']
    return {w:100*n/t for w,(n,t) in wk.items() if t>0}
NS={p:weekly(p,OFF[p]) for p in OFF}; NS={k:v for k,v in NS.items() if v}
def diffs(treated,pool):
    out={}
    for w in WEEKS:
        if w not in NS[treated] or REF not in NS[treated]: continue
        cm=[NS[c][w]-NS[c][REF] for c in pool if w in NS[c] and REF in NS[c]]
        if cm: out[w]=(NS[treated][w]-NS[treated][REF])-statistics.mean(cm)
    return out
res=json.load(open(os.path.join(OUT,'did_results.json')))
tau=lambda w:w-INV
fig,ax=plt.subplots(figsize=(7.2,4.4))
ax.axhline(0,color='#555',lw=.8); ax.axvline(0,color='k',ls='--',lw=1)
ax.axvspan(-7.5,-0.5,color='#2471a3',alpha=.05)
# placebo gray lines
for e in NS:
    if e=='uk': continue
    d=diffs(e,[c for c in NS if c!=e]); xs=sorted(d)
    ax.plot([tau(w) for w in xs],[d[w] for w in xs],'-',color='#bbbbbb',lw=.8,alpha=.7,zorder=1)
d=diffs('uk',[c for c in NS if c!='uk']); xs=sorted(d)
ax.plot([tau(w) for w in xs],[d[w] for w in xs],'-o',color='#c0392b',lw=2.4,ms=5,zorder=3,label='Ukraine (treated)')
ax.plot([],[],'-',color='#bbbbbb',label='20 control editions (placebo)')
ax.text(-6.8,ax.get_ylim()[1]*0.86,'pre-invasion\n(parallel trends)',fontsize=7.5,color='#2471a3')
ax.text(0.2,ax.get_ylim()[1]*0.92,'invasion',fontsize=7.5)
ax.set_xlabel('weeks relative to invasion (τ = ISO week − 8)')
ax.set_ylabel('night-share diff vs control pool, vs week −1 (pp)')
ax.set_title(f'Fig 8  Event-study with placebo envelope\nUkraine step at the invasion is the largest of 21 editions (permutation p = {res["pval"]:.3f}); '
             f'acute spike decays by ~τ+7',fontsize=9.5)
ax.legend(fontsize=8,loc='upper right')
fig.tight_layout(); fig.savefig(f'{OUT}/figures/fig2_event_study.png'); plt.close(fig)
print(f"FIG8 ok — UA ATT={res['ua_att']:+.2f}pp rank {res['rank']}/{res['n']} p={res['pval']:.3f}")
