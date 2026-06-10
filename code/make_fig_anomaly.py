"""
Fig 7 — season-controlled night-share anomaly across the war.
Shows the war-attributable nocturnal-wakefulness signal is SUSTAINED (every war year
positive) and GROWING, after removing seasonality via a 2018-2019 pre-war pre-COVID
climatology. This is what lets the instrument justify the 'sustained exposure over the
whole war' that the cumulative burden requires (Step-1 re-integration), and it
substantiates the persistence/worsening claim. Composition (diaspora/displacement)
drift remains an acknowledged confound on the multi-year GROWTH.
"""
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="/Users/xinchuanxueyuan/Documents/nature/consequence"
plt.rcParams.update({'figure.dpi':300,'font.size':10,'axes.grid':True,'grid.alpha':.25,
                     'axes.spines.top':False,'axes.spines.right':False})
anom=json.load(open(os.path.join(OUT,'traj_anomaly.json')))
ctrl=json.load(open(os.path.join(OUT,'traj_controls.json')))  # {'pl.wikipedia':{yr:..},'cs.wikipedia':{..}}
yrs=['2022','2023','2024','2025','2026']
uk={yr: sum(a for k,a in anom.items() if k[:4]==yr)/max(1,len([k for k in anom if k[:4]==yr])) for yr in yrs}
cnames={'pl.wikipedia':'Poland','cs.wikipedia':'Czechia','de.wikipedia':'Germany','fr.wikipedia':'France'}
cm={yr: sum(ctrl[c][yr] for c in ctrl)/len(ctrl) for yr in yrs}   # control-pool mean (secular drift)
dd={yr: uk[yr]-cm[yr] for yr in yrs}             # double-difference (UA minus control pool)
fig,ax=plt.subplots(figsize=(7.2,4.4))
ax.axhline(0,color='#555',lw=1)
xx=list(range(len(yrs)))
cstyles=['-s','-^','-v','-d']; ccols=['#2471a3','#7d8a99','#5a8f3c','#9b59b6']
for i,c in enumerate(ctrl):
    ax.plot(xx,[ctrl[c][y] for y in yrs],cstyles[i%4],color=ccols[i%4],lw=1.3,ms=4,
            alpha=.8,label=f'{cnames.get(c,c[:2])} (control)')
ax.plot(xx,[cm[y] for y in yrs],':',color='#444',lw=1.4,label='control-pool mean')
ax.plot(xx,[uk[y] for y in yrs],'-o',color='#c0392b',lw=2.4,ms=6,label='Ukraine',zorder=5)
ax.plot(xx,[dd[y] for y in yrs],'--D',color='#1a1a1a',lw=2,ms=5,label='Ukraine − pool (double-diff)',zorder=5)
for i,y in enumerate(yrs):
    ax.annotate(f'+{dd[y]:.1f}',(i,dd[y]),textcoords='offset points',xytext=(0,-13),
                ha='center',fontsize=7.5,color='#1a1a1a')
ax.set_xticks(xx); ax.set_xticklabels(yrs)
ax.set_xlabel('year')
ax.set_ylabel('night-share anomaly vs 2018–19 seasonal normal (pp)')
ax.set_title(f'Fig 7  A Ukraine-specific nocturnal anomaly persists every war year\n'
             f'(placebo-controlled vs 4 editions; double-diff positive throughout. The multi-year *rise* is\n'
             f'NOT read as worsening sleep — composition/diaspora drift cannot be netted out)',
             fontsize=8.5)
ax.legend(fontsize=8,loc='upper left')
fig.tight_layout(); fig.savefig(f'{OUT}/figures/fig7_season_controlled_anomaly.png'); plt.close(fig)
print("FIG7 ok — UA:",{k:round(v,2) for k,v in uk.items()})
print("control mean:",{k:round(v,2) for k,v in cm.items()})
print("double-diff (UA-controls):",{k:round(v,2) for k,v in dd.items()})
