"""
Consequence-side figures (the payoff the instrument figures were missing):
  Fig 5  The hidden toll in proportion — sleep-mediated excess deaths vs causal-
         attribution fraction cf, against the documented direct-civilian-death line.
  Fig 6  A debt that outlasts the war — cumulative excess deaths over time, the
         realised (war) portion vs the projected post-war persistence tail.
Same Monte-Carlo model as burden.py. cf enters linearly, so we draw once at cf=1
and scale. Saves PNGs to consequence/figures/.
"""
import random, math, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
random.seed(20260610)
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence/figures"; os.makedirs(OUT,exist_ok=True)
plt.rcParams.update({'figure.dpi':300,'font.size':10,'axes.grid':True,'grid.alpha':.25,
                     'axes.spines.top':False,'axes.spines.right':False})
N=200_000; DOC=12_500
WAR_START=2022.15            # 24 Feb 2022
CUTOFF=2026.45              # mid-2026 data cutoff / assumed wind-down
def tri(a,m,b): return random.triangular(a,b,m)
def normci(mn,lo,hi): return random.gauss(mn,(hi-lo)/3.92)

# ---- draw the cf=1 distributions + the per-year rate + decay halflife ----
per_year=[]; halflife=[]; stepf=[]; todate1=[]; total1=[]
for _ in range(N):
    adults=tri(21e6,24e6,27e6)
    p_war=normci(0.394,0.36,0.43); p_peace=tri(0.18,0.27,0.33)   # matches burden2.py
    inc=max(0.0,p_war-p_peace)
    m0=normci(0.0140,0.0115,0.0165); HR=normci(1.14,1.10,1.18)
    py=adults*inc*m0*(HR-1)
    step=tri(0.3,0.5,0.7); hl=tri(3.0,5.0,8.0); k=math.log(2)/hl   # war-end step-down + decay
    war_yrs=CUTOFF-WAR_START
    tail=step*(1-math.exp(-k*10))/k
    per_year.append(py); halflife.append(hl); stepf.append(step)
    todate1.append(py*war_yrs); total1.append(py*(war_yrs+tail))
def pct(xs,p): xs=sorted(xs); return xs[int(p*(len(xs)-1))]

# ================= FIG 5: hidden toll vs cf, against documented line =================
cfs=[i/100 for i in range(30,101,2)]
td_med=[];td_lo=[];td_hi=[];tt_med=[];tt_lo=[];tt_hi=[]
for cf in cfs:
    td=[v*cf for v in todate1]; tt=[v*cf for v in total1]
    td_med.append(pct(td,.5)); td_lo.append(pct(td,.05)); td_hi.append(pct(td,.95))
    tt_med.append(pct(tt,.5)); tt_lo.append(pct(tt,.05)); tt_hi.append(pct(tt,.95))
fig,ax=plt.subplots(figsize=(6.6,4.2))
ax.fill_between(cfs,tt_lo,tt_hi,color='#7b241c',alpha=.15)
ax.plot(cfs,tt_med,'-',color='#7b241c',lw=2,label='incl. post-war persistence (to 2035)')
ax.fill_between(cfs,td_lo,td_hi,color='#c0392b',alpha=.18)
ax.plot(cfs,td_med,'-',color='#c0392b',lw=2,label='realised to date (2022–mid 2026)')
ax.axhline(DOC,ls='--',color='k',lw=1.2)
ax.text(0.99,DOC*1.03,'documented direct civilian deaths ≈ 12,500 (OHCHR)',ha='right',fontsize=7.5)
# mark cf=0.40 transparent central
i50=cfs.index(0.40)
ax.axvline(0.4,color='#2471a3',ls=':',lw=1)
ax.plot([0.4],[td_med[i50]],'o',color='#c0392b'); ax.plot([0.4],[tt_med[i50]],'o',color='#7b241c')
ax.annotate(f'transparent\ncentral\ncf ≈ 0.40',xy=(0.4,tt_med[i50]),xytext=(0.46,tt_med[i50]*1.05),
            fontsize=7.5,color='#2471a3')
ax.text(0.305,td_med[0]*0.9,f'≈{td_med[0]/1000:.0f}k',fontsize=7,color='#c0392b')
ax.set_xlabel('causal-attribution fraction  cf  (share of risk genuinely sleep-specific)')
ax.set_ylabel('sleep-mediated excess deaths')
ax.set_ylim(0,None); ax.set_xlim(0.3,1.0)
ax.set_title('Fig 5  The hidden toll is of the same order as the visible one\nsleep-mediated excess deaths vs how much is honestly charged to sleep',fontsize=10)
ax.legend(fontsize=8,loc='upper left')
ax.yaxis.set_major_formatter(lambda x,_:f'{x/1000:.0f}k')
fig.tight_layout(); fig.savefig(f'{OUT}/fig6_hidden_toll_vs_cf.png'); plt.close(fig)

# ============ FIG 6: cumulative debt over time (cf=0.40 transparent central) ============
CF=0.40
years=[2022.15+0.1*i for i in range(int((2035-2022.15)/0.1)+1)]
def cum_curve(py,hl,step):
    # war: full per_year accrues; post-war (after CUTOFF): increment steps down to `step`
    # then decays with half-life hl.
    k=math.log(2)/hl; out=[]
    for t in years:
        if t<=CUTOFF: c=py*(t-WAR_START)
        else: c=py*(CUTOFF-WAR_START)+step*py*(1-math.exp(-k*(t-CUTOFF)))/k
        out.append(c*CF)
    return out
curves=[cum_curve(per_year[j],halflife[j],stepf[j]) for j in range(0,N,8)]  # subsample
med=[pct([c[i] for c in curves],.5) for i in range(len(years))]
lo =[pct([c[i] for c in curves],.05) for i in range(len(years))]
hi =[pct([c[i] for c in curves],.95) for i in range(len(years))]
fig,ax=plt.subplots(figsize=(6.6,4.2))
ax.fill_between(years,lo,hi,color='#c0392b',alpha=.15)
ax.plot(years,med,'-',color='#7b241c',lw=2)
# shade realised vs projected
ax.axvspan(2022.15,CUTOFF,color='#c0392b',alpha=.06)
ax.axvline(CUTOFF,color='k',ls='--',lw=1)
ax.text(CUTOFF-0.1,max(hi)*0.96,'today (mid-2026)\n← incurred   projected →',ha='right',fontsize=7.5)
ax.axhline(DOC,ls=':',color='#555',lw=1)
ax.text(2022.3,DOC*0.80,'documented direct civilian deaths ≈ 12,500',fontsize=7.5,color='#555')
icut=min(range(len(years)),key=lambda i:abs(years[i]-CUTOFF))
ax.annotate(f'incurred to date\n≈{med[icut]/1000:.1f}k',xy=(CUTOFF,med[icut]),
            xytext=(2023.3,med[icut]+9000),fontsize=8,color='#c0392b',
            arrowprops=dict(arrowstyle='->',color='#c0392b',lw=1))
ax.text(2034.8,med[-1]*0.86,f'≈{med[-1]/1000:.1f}k\nby 2035',fontsize=8,color='#7b241c',ha='right')
ax.set_xlabel('year'); ax.set_ylabel('cumulative sleep-mediated excess deaths (cf ≈ 0.40)')
ax.set_ylim(0,None)
ax.set_title('Fig 6  A mortality debt that outlasts the war\ndeaths keep accruing after the guns fall silent',fontsize=10)
ax.yaxis.set_major_formatter(lambda x,_:f'{x/1000:.0f}k')
fig.tight_layout(); fig.savefig(f'{OUT}/fig7_debt_over_time.png'); plt.close(fig)

print(f"FIG5 ok  cf=0.40: to-date {td_med[i50]:,.0f}  incl-tail {tt_med[i50]:,.0f}  (doc {DOC:,})")
print(f"FIG6 ok  cf=0.40: realised(2026)≈{med[icut]:,.0f}  by-2035≈{med[-1]:,.0f}")
print("figures dir:",OUT)
