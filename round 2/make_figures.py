#!/usr/bin/env python3
"""Plot the frozen benchmark; analysis only, never changes policies or inputs."""
import json
from pathlib import Path
from statistics import median
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/'controller/evaluation_results.json').read_text())
order=['anchor','fixed_modular','fixed_projected','greedy','racr','racr_no_memory']
labels=['Full exact','Fixed modular → exact','Fixed projected → exact','Calibrated greedy','RACR prototype','RACR without memory']
colors=['#64748b','#2563eb','#94a3b8','#64748b','#0f766e','#64748b']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False})
fig,(ax,bx)=plt.subplots(1,2,figsize=(13,5.6),gridspec_kw={'width_ratios':[1.25,1]})
y=np.arange(len(order))
warm=[data['aggregate'][p]['median_cpu_seconds'] for p in order]
cold=[data['aggregate'][p]['median_cold_start_cpu_seconds'] for p in order]
ax.barh(y,warm,color=colors,height=.58)
ax.barh(y,np.array(cold)-warm,left=warm,color='#e2e8f0',height=.58,
        edgecolor='#cbd5e1',hatch='//',label='Calibration cost')
for i,p in enumerate(order):
    values=data['aggregate'][p]['cpu_seconds_all']
    ax.scatter(values,[i-.14,i,i+.14],s=22,color='#0f172a',zorder=3)
    if cold[i]>warm[i]:
        ax.text(warm[i]/2,i,f'{warm[i]:.3f}',va='center',ha='center',fontsize=9,color='white')
        ax.text((warm[i]+cold[i])/2,i,f'+ {cold[i]-warm[i]:.3f} calibration',
                va='center',ha='center',fontsize=8,color='#334155')
        ax.text(cold[i]+.014,i,f'{cold[i]:.3f} s',va='center',fontsize=9)
    else:
        ax.text(max(values)+.014,i,f'{warm[i]:.3f} s',va='center',fontsize=9)
ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,1.02)
ax.set_xlabel('CPU seconds for all 180 held-out systems')
ax.set_title('Total cost, including checks and logging',fontweight='bold',loc='left',pad=14)
ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
budgets=[.02,.1,.25,1.0]
for p,color,label in [('anchor','#64748b','Full exact'),('fixed_modular','#2563eb','Fixed modular'),
                       ('fixed_projected','#94a3b8','Fixed projected'),('racr','#0f766e','RACR')]:
    arms=[next(a for a in rep['arms'] if a['policy']==p) for rep in data['repetitions']]
    vals=[[next(c['completed_before_budget'] for c in a['budget_curve'] if c['budget_cpu_seconds']==b)
           for a in arms] for b in budgets]
    mids=[median(v) for v in vals]
    bx.plot(budgets,mids,'o-',color=color,label=label,lw=2,ms=5)
    bx.fill_between(budgets,[min(v) for v in vals],[max(v) for v in vals],color=color,alpha=.08)
bx.set_xscale('log');bx.set_xticks(budgets,[str(x) for x in budgets]);bx.set_ylim(0,190)
bx.set_xlabel('Shared CPU budget, seconds (log scale)')
bx.set_ylabel('Certified systems completed before budget')
bx.set_title('Measured prefix throughput',fontweight='bold',loc='left',pad=14)
bx.legend(frameon=False,loc='lower right');bx.grid(alpha=.15);bx.set_axisbelow(True)
fig.suptitle('RACR–Encabulator verification pilot',x=.02,ha='left',fontsize=17,fontweight='bold')
fig.text(.02,.902,'Same 47 feasible and 133 infeasible systems in every pass; no unresolved outcomes.',fontsize=11)
fig.text(.02,.045,'Bars: median of three permutations. Black dots: every measured pass. Hatching: one-time calibration.\n'
                    'Right: median and range from measured prefixes; the budget-crossing task earns no completion credit.\n'
                    'These subsecond feasibility runs do not establish a general routing or discovery speedup.',fontsize=9,color='#475569')
fig.subplots_adjust(left=.225,right=.97,top=.81,bottom=.22,wspace=.50)
out=ROOT/'figures';out.mkdir(exist_ok=True)
fig.savefig(out/'racr-controller-results.png',dpi=180,facecolor='white')
fig.savefig(out/'racr-controller-results.svg',facecolor='white')
plt.close(fig)
print(out/'racr-controller-results.png')
