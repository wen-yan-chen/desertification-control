import json, numpy as np, pandas as pd
R = 'Results/v7/model1/'
m1 = json.load(open(R+'model1_results.json'))
a = pd.read_csv(R+'yearly_table.csv')
veg = ['YT','MF','QM','RQ','KEL','YL','ALE']
t = a[a.site.isin(veg)].dropna(subset=['V','V_next']).copy()
t['x'] = t.V/t.K; t['x1'] = t.V_next/t.K
tr, te = t[t.year < 2022], t[t.year >= 2022]
print('n_train', len(tr), 'n_test', len(te))
print('train x range', tr.x.min().round(3), tr.x.max().round(3), 'quantiles 5/50/95', np.round(tr.x.quantile([.05,.5,.95]).values,3))
print('train x per site min/max:'); print(tr.groupby('site').x.agg(['min','max']).round(3).T)
Z = np.column_stack([tr.x*(1-tr.x), -tr.x])
print('corr(z1,z2) =', np.corrcoef(Z[:,0], Z[:,1])[0,1].round(3))
print('cond(Z) =', np.linalg.cond(Z).round(1), ' cond(Z^T Z) =', np.linalg.cond(Z.T@Z).round(1), ' (json cond =', round(m1['station_fit']['pooled_r_d']['cond'],1),')')
b = np.linalg.lstsq(Z, (tr.x1-tr.x).values, rcond=None)[0]
print('r,d =', b.round(4), ' x* = 1-d/r =', (1-b[1]/b[0]).round(3))
lo = m1['station_fit']['leave_one_station_out']
for s,v in lo.items(): print(f"  LOSO drop {s}: r={v['r']}, d={v['d']}, x*={1-v['d']/v['r']:.3f}")
bs = pd.read_csv(R+'parameter_cluster_bootstrap.csv'); print('bootstrap cols', list(bs.columns)[:8], len(bs))
if {'r','d'} <= set(bs.columns):
    print('  corr(r,d) bootstrap =', np.corrcoef(bs.r, bs.d)[0,1].round(3), ' x* 2.5/50/97.5 =', np.round(np.percentile(1-bs.d/bs.r,[2.5,50,97.5]),3))
    print('  r-d (low-cover net growth) 2.5/50/97.5 =', np.round(np.percentile(bs.r-bs.d,[2.5,50,97.5]),3))
# test diagnostics
pred = te.x + b[0]*te.x*(1-te.x) - b[1]*te.x
rm = lambda e: float(np.sqrt(np.mean(e**2)))
print('test RMSE model', round(rm(pred-te.x1),4), 'persistence', round(rm(te.x-te.x1),4))
print('test mean bias (pred-obs)', round(float(np.mean(pred-te.x1)),4))
print('per-site bias:'); print((pred-te.x1).groupby(te.site).mean().round(3).to_dict())
print('mean dx train', round(float((tr.x1-tr.x).mean()),4), 'test', round(float((te.x1-te.x).mean()),4))
print('share of test points with x_t > x*:', round(float((te.x > 1-b[1]/b[0]).mean()),3))
dirm = np.sign(pred-te.x) == np.sign(te.x1-te.x)
print('direction agreement model', int(dirm.sum()), '/', len(te))
# sensitivity & closed form
sens = pd.read_csv(R+'sensitivity.csv')
f = pd.read_csv(R+'section_forcing_climatology.csv')
P, ET = f.P_mm.sum(), f.ET0g_mm.sum()
p = m1['adopted_parameters']; w = p['water']; K = p['K_section_pct']; r, d = p['r'], p['d']
def vstar(I, c=w['c'], eta=w['eta_w'], alpha=w['rain_fraction'], vfull=w['v_full_pct']):
    S = alpha*P + eta*I; aa = c*2/vfull*ET
    return r*S/(d*aa + r*S/K)
base = sens[(sens.parameter=='wind_speed_scale')&(sens.value==1)].set_index('irrigation_mm_yr').V_pct
for I in (300, 600): print(f'I={I}: simulated V*={base[I]:.4f}  closed-form V*={vstar(I):.4f}')
for name,val,kw in [('c',0.7,dict(c=0.7)),('c',1.2,dict(c=1.2)),('eta_w',0.65,dict(eta=0.65)),('rain_fraction',1,dict(alpha=1)),('v_full_pct',69.4,dict(vfull=69.4))]:
    sim = sens[(sens.parameter==name)&(sens.value==val)&(sens.irrigation_mm_yr==300)].V_pct.iloc[0]
    print(f'  {name}={val}: sim {sim:.4f} closed {vstar(300,**kw):.4f}')
print('V_full=69.4 equals c =', round(66.5875/69.4,4), '->', round(vstar(300,c=66.5875/69.4),4))
for name in ('capacity_mm','depletion_fraction'):
    s = sens[(sens.parameter==name)&(sens.irrigation_mm_yr==300)]
    print(f'  {name}: V range {s.V_pct.min():.7f}-{s.V_pct.max():.7f} (base {base[300]:.7f}); M range {s.M_mm.min():.1f}-{s.M_mm.max():.1f}')
wc = pd.read_csv(R+'water_cover_curve.csv'); print('water curve max V', wc.filter(like='V').max().round(2).to_dict())
print('2V/Vfull at max cover 30.6% =', round(2*30.6/w['v_full_pct'],3))
print('PM/ET0 checks', {k: m1['wind']['channel_A_check'][k] for k in ('penman_monteith_vs_provider_monthly_r','wind_driven_share_of_et0')})
print('wind 1.2 ET0g change', m1['wind']['channel_A_check']['et0g_change_per_scale']['1.2'])
print('wind test', {k: m1['wind']['removed_term_test'][k] for k in ('tests','tests_with_p_below_0p05','tests_that_lower_holdout_rmse')})
print('cohort transfer CON4', m1['cohort_transfer']['spatial_diagnostic_CON4'])
