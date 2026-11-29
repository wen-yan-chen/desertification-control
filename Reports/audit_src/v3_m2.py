import sys, time, copy, numpy as np, pandas as pd
sys.path.insert(0, 'Code')
from v7_m2_core import load_inputs, build_problem, solve
cfg, m1, forcing = load_inputs()
summ = pd.read_csv('Results/v7/model2/scenario_summary.csv').set_index('case')
ann = pd.read_csv('Results/v7/model2/annual.csv'); mon = pd.read_csv('Results/v7/model2/monthly.csv')
# --- facts from saved results
fr = summ.loc[[f'frontier_{f:.1f}' for f in (0,.2,.4,.6,.8,1.)]]
H, N = fr.ecological_ha_year.values, fr.net_present_cost_cny.values/1e3
print('frontier PV kW', fr.pv_installed_final_kw.tolist(), 'gross M', (fr.gross_spending_cny/1e6).round(2).tolist())
print('marginal k CNY per ha-yr', np.round(np.diff(N)/np.diff(H),1).tolist())
print('annual gross spend M (base)', (ann.gross_spending_cny/1e6).round(2).tolist()[:5])
may = mon[mon.month==5]; print('May util max', round(float((may.gross_water_m3/may.cap_m3).max()),4), 'first year >=0.9:', int(may[may.gross_water_m3/may.cap_m3>=0.9].year.min()))
y8 = mon[mon.year==8].set_index('month'); print('year-8 util by month', (y8.gross_water_m3/y8.cap_m3).round(3).to_dict())
for k in ('finer_area_grid','labor_low','storage_low','storage_high','constant_irrigation_only','water_low','budget_low','initial_cover_low','initial_cover_high','om_high','pv_price_high','pv_capex_low','no_pv'):
    print(f'  {k}: NPC change {summ.loc[k].net_present_cost_cny/summ.loc["base"].net_present_cost_cny-1:+.3%}, PV {summ.loc[k].pv_installed_final_kw:.0f} kW, area {summ.loc[k].new_area_total_ha:.0f}')
print('PV wash share yr8', round(9500*0.02/ann.loc[ann.year==8,'water_m3'].iloc[0],6))
# frontier under the 80% target: which constraints bind?
t0 = time.time(); p = build_problem(cfg, m1, forcing); print('build s', round(time.time()-t0,1))
Hmax_ref = summ.loc['maximum_ecology_reference'].ecological_ha_year
x80, meta80 = solve(p, 'cost', 0.8*Hmax_ref); print('re-solve 80%:', round(meta80['net_present_cost_cny']/1e6,2), meta80['pv_installed_final_kw'], 'time', round(time.time()-t0,1))
slack = p.upper - p.A@x80
tight = [(n, round(float(s),4)) for n,s in zip(p.row_names, slack) if abs(s) < 1e-3*max(1,abs(p.upper[p.row_names.index(n)]))]
print('binding rows at 80%:', tight[:20])
# --- variant: revenue may fund spending (total and annual budget rows use gross - revenue)
def recycled(prob, annual_too):
    q = copy.copy(prob); A = prob.A.copy(); up = prob.upper.copy()
    rev = prob.arrays['revenue_cny']; gross = prob.arrays['gross_spending_cny']
    i = prob.row_names.index('total_budget'); A[i] = (gross.sum(0)-rev.sum(0))/1e6
    if annual_too:
        for t in range(cfg['years']):
            j = prob.row_names.index(f'annual_budget_y{t+1}'); A[j] = (gross[t]-rev[t])/1e6
    q.A, q.upper = A, up; return q
rows = []
for label, prob in (('gross (paper)', p), ('net total budget', recycled(p, False)), ('net total+annual', recycled(p, True))):
    xm, mm = solve(prob, 'ecology'); hmax = mm['ecological_ha_year']
    for frac in (0.6, 0.8, 1.0):
        x, m = solve(prob, 'cost', frac*Hmax_ref)
        rows.append(dict(rule=label, Hmax=round(hmax,1), target=f'{frac:.0%} of paper Hmax', feasible=m['feasible'],
                         NPC_M=round(m.get('net_present_cost_cny',np.nan)/1e6,2) if m['feasible'] else None,
                         PV_kW=m.get('pv_installed_final_kw'), area=m.get('new_area_total_ha')))
    print(label, 'done', round(time.time()-t0,1), flush=True)
df = pd.DataFrame(rows); print(df.to_string(index=False)); df.to_csv('Reports/audit_src/results/m2_budget_rule.csv', index=False)
