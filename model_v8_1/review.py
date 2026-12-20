"""From repository root: .venv/bin/python /path/to/review.py. Outputs beside this script."""
import sys
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,'Code')
from v7_m2_core import load_inputs,policy_library,simulate_policy
out=Path(__file__).resolve().parent
c,m,f=load_inputs(); w=m['water'];K=m['K_section_pct']/100
a=pd.read_csv('Results/v7/model1/prediction_pairs.csv').query("split=='test'")
for key in ('predicted_x','persistence_x'):
 print('rmse',key,np.sqrt(((a[key]-a.observed_x)**2).mean()))
rows=[]
for name,plan in policy_library(15).items():
 ref,_=simulate_policy(c,m,f,plan)
 v=c['initial_V_pct']/100; M=c['initial_M_mm']; C=w['capacity_mm']
 for t,I in enumerate(plan):
  T=D=0.;err=0.
  for days,rain,E in f:
   X=M+w['rain_fraction']*rain+w['eta_w']*I*E/f[:,2].sum()
   demand=2*w['c']*v/(w['v_full_pct']/100)*E
   assert 2*v<w['v_full_pct']/100
   use=min(X,demand);L=max(0,X-use-C);M=X-use-L
   err=max(err,abs(X-use-L-M))
   assert 0<=M<=C+1e-8
   T+=use;D+=demand
  W=T/D if D else 0
  v0=v;v+=m['r']*v*(1-v/K)*W-m['d']*v
  assert 0<=v<=K
  r=ref.iloc[t]
  rows.append([name,t+1,I,v*100,r.V_end_pct,M,r.M_end_mm,(v0-r.V_start_pct/100),v*100-r.V_end_pct,M-r.M_end_mm,err])
df=pd.DataFrame(rows,columns='policy year irrigation_mm v81_end_pct v7_end_pct v81_store_mm v7_store_mm delta_canopy_ha_yr_per_ha delta_cover_pp delta_M_mm residual_mm'.split())
df.to_csv(out/'M1_check.csv',index=False)
for col in ['delta_cover_pp','delta_M_mm','residual_mm']:
 print(col,df[col].abs().mean(),df.loc[df[col].abs().idxmax()].to_list())
print(df.groupby('policy').delta_canopy_ha_yr_per_ha.sum().abs().nlargest(2))
print(df[(df.year==15)&df.policy.isin(['constant_300','constant_600','constant_0'])].round(4).to_string(index=False))
# Historical examples only, no new optimisation.
b=Path('Results/v7/model2')
ss=pd.read_csv(b/'scenario_summary.csv').set_index('case')
y=pd.read_csv(b/'scenario_annual.csv');z=pd.read_csv(b/'scenario_monthly.csv')
o=[]
for x in ['0.4','0.6','0.8','1.0']:
 k='frontier_'+x;r=ss.loc[k];q=y[y.case==k];u=z[z.case==k]
 assert len(q)==15 and len(u)==180
 assert np.isclose(q.gross_spending_cny.sum(),r.gross_spending_cny)
 o.append([k,r.ecological_ha_year*K,r.net_present_cost_cny/1e6,r.gross_spending_cny/1e6,r.new_area_total_ha,r.pv_installed_final_kw/1000,q.water_m3.sum()/1e6,q.labor_person_days.max(),(u.gross_water_m3/u.cap_m3).max(),q.construction_cny.sum()/q.gross_spending_cny.sum(),q.om_cny.sum()/q.gross_spending_cny.sum(),q.pv_facilities_cny.sum()/q.gross_spending_cny.sum()])
g=pd.DataFrame(o,columns='case B N gross area MW water labor peak planting OM pv'.split())
for key in ['B','N','water']:
 g[key+'scaled']=(g[key]-g[key].min())/(g[key].max()-g[key].min())
for label,e,n,h in [('eco',.7,.2,.1),('cost',.2,.7,.1),('water_priority',.25,.15,.6),('balanced',.5,.35,.15)]:
 g[label]=g.Bscaled*e+(1-g.Nscaled)*n+(1-g.waterscaled)*h
g['increment']=g.N.diff()*1e6/g.B.diff()
print(g.round(4).to_string(index=False));g.to_csv(out/'M2_example.csv',index=False)
y[y.case.isin(g.case)].to_csv(out/'M2_years.csv',index=False)
# Switch only the water routine. B is a diagnostic intermediate, not a proposed replacement.
ab=[]
for name,plan in policy_library(15).items():
 base=df[df.policy==name].reset_index(drop=True)
 for daysplit,stress,capfirst,label in [(1,1,1,'A'),(1,0,1,'B'),(0,0,1,'C'),(0,0,0,'D')]:
  v=c['initial_V_pct']/100; M=c['initial_M_mm']
  for t,I in enumerate(plan):
   use=dem=0.
   for days,rain,E in f:
    steps=int(days) if daysplit else 1
    add=(w['rain_fraction']*rain+w['eta_w']*I*E/f[:,2].sum())/steps
    need=2*w['c']*v/(w['v_full_pct']/100)*E/steps
    for _ in range(steps):
     X=M+add
     if capfirst:X=min(C,X)
     ks=min(1,X/(C*(1-w['depletion_fraction']))) if stress else 1
     actual=min(X,ks*need)
     M=min(C,X-actual);use+=actual;dem+=need
   v+=m['r']*v*(1-v/K)*use/dem-m['d']*v
   ab.append((name,t+1,label,v*100,M))
ab=pd.DataFrame(ab,columns=['policy','year','mode','V','M'])
ab.to_csv(out/'M1_variants.csv',index=False)
for key in ['M','V']:
 u=ab.pivot(index=['policy','year'],columns='mode',values=key)
 for l,h in ['AB','BC','CD','AD']:
  print(key,l+h,(u[l]-u[h]).abs().mean(),(u[l]-u[h]).abs().max())
 ref=df.set_index(['policy','year'])
 for mode,ver in [('A','v7'),('D','v81')]:
  assert (u[mode]-ref[ver+('_store_mm' if key=='M' else '_end_pct')]).abs().max()<1e-6
print('maximin',g[['eco','cost','water_priority','balanced']].min(axis=1))
print(y.query("case=='frontier_1.0'").new_area_ha.to_list())
