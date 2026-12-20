"""From repo root: .venv/bin/python Reports/compare.py"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,'Code')
from v7_m2_core import load_inputs,build_problem,solve
out=Path(__file__).parent
c,m,f=load_inputs()
target=1258.219166
K=m['K_section_pct']
r,d=m['r'],m['d']
P,E=f[:,1:].sum(0)
print(m,P,E,K*target/100,flush=True)
money=dict(eco_capex_cny_ha=65625.,eco_om_cny_ha_year=2250.,pv_om_cny_kw_year=75.,pv_capex_cny_kw=3750.,pv_price_cny_kwh=.15)
water=dict(annual_water_cap_m3=1200000.,monthly_water_caps_m3=[v*.8 for v in c['monthly_water_caps_m3']],initial_V_pct=1.)
def cross(name,cases):
    models={i:build_problem({**c,**ch},m,f) for i,ch in cases.items()}
    plans={};schedule=[];rows=[]
    for i,p in models.items():
        assert p.columns==next(iter(models.values())).columns
        x,res=solve(p,'cost',target)
        assert res['status']==0 and res['mip_gap']<=.002001
        plans[i]=x
        for j in np.flatnonzero(x):
            col=p.columns[j]
            schedule.append(dict(plan=i,start=col['start']+1,policy=col['policy'],units=x[j]))
    for i,x in plans.items():
        for j,p in models.items():
            a={k:(v*x).sum(-1) for k,v in p.arrays.items()}
            h=a['effective_ha'].sum()
            valid=np.all((p.A*x).sum(1)<=p.upper+1e-7) and np.all(x<=p.variable_upper) and h>=target-1e-5
            df=(1+p.config['discount_rate'])**(-np.arange(15,dtype=float))
            npc=sum(df*(a['construction_cny']+a['pv_facilities_cny']+(a['om_cny']-a['revenue_cny'])/(1+p.config['discount_rate'])))/1e6
            assert np.isfinite(npc) and abs(npc-(p.net_cost*x).sum()/1e6)<1e-7
            assert valid or i!=j
            rows.append(dict(plan=i,scenario=j,valid=valid,npc=npc,canopy=h*K/100,area=a['new_area_ha'].sum(),pvMW=a['new_pv_kw'].sum()/1000,annual_peak=a['gross_spending_cny'].max()/1e6,monthly_ratio=(a['monthly_water_m3']/np.array(p.config['monthly_water_caps_m3'])).max(),gross=a['gross_spending_cny'].sum()/1e6))
    t=pd.DataFrame(rows)
    ref=t[t.plan==t.scenario].set_index('scenario').npc
    t['regret']=(t.npc-t.scenario.map(ref)).where(t.valid)
    print(t.round(4).to_string(index=False),flush=True)
    t.to_csv(out/(name+'.csv'),index=False)
    pd.DataFrame(schedule).to_csv(out/(name+'_plans.csv'),index=False)
cross('tariffs',{str(t):dict(pv_price_cny_kwh=t) for t in [.25,.275,.30,.35]})
cross('bundles',dict(base={},finance=money,water=water,both={**money,**water}))
for rate in [.03,.05,.08]:
    for start in [1,2,3,4,5]:
        y=np.arange(1,16-start)
        disc=(1+rate)**(-y-1.)
        print(rate,start,(3000+50.02*disc.sum())/(1500*(disc*.995**(y-1)).sum()))
from v7_m2_core import policy_library,simulate_policy
w=m['water']
a=2*w['c']*E/w['v_full_pct']
ve=K*(1-d/r)
S0=a*d*K/r
def imin(v):return max(0,(S0*v/(K-v)-w['rain_fraction']*P)/w['eta_w'])
print('slope,ve,S0,critical',a,ve,S0,imin(ve))
for v in (15,18,20,24,25,30):print('min',v,imin(v))
for I in (0,100,300,600):
    S=w['rain_fraction']*P+w['eta_w']*I
    v=K*S/(S+S0)
    ann,_=simulate_policy({**c,'years':180},m,f,np.full(180,I,dtype=float))
    actual=ann.iloc[-1].V_end_pct
    print('cover',I,v,actual,1-d-r*S/(a*K))
    assert abs(v-actual)<.001
lib=policy_library(15)
del lib['constant_0']
p=build_problem({**c,**money,**water},m,f,lib)
x,res=solve(p,'cost',target)
print('no zero',res,flush=True)
if x is not None:
    assert res['status']==0
    print([(p.columns[j],x[j]) for j in np.flatnonzero(x)])
    for case in ({},money,water,{**money,**water}):
        q=build_problem({**c,**case},m,f,lib)
        assert q.columns==p.columns and np.all((q.A*x).sum(1)<=q.upper+1e-7) and (q.eco*x).sum()>=target-1e-5
        print('check',sum(q.net_cost*x)/1e6,sum(q.eco*x)*K/100)
