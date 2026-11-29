"""Fill gaps in the parameter table: parameters the paper did not vary but the code can."""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore'); sys.path.insert(0, 'Code')
from v7_m2_core import load_inputs, build_problem, solve
import v7_m3_core as m3
from v7_m1_wind import wind_demand_factors
OUT = 'Reports/audit_src/results/'
cfg, m1, forcing = load_inputs(); TARGET = 1258.219166
et = forcing[:, 2]; caps = np.array(cfg['monthly_water_caps_m3'], float)
flat = list(np.where(et > 0, caps.sum()*et/et.sum(), 0) + 0.0)       # caps proportional to demand (same total)
flat = [max(v, 2000.) for v in flat]
cases = {'annual_budget 9 M': {'annual_budget_cny': 9e6}, 'annual_budget 15 M': {'annual_budget_cny': 15e6},
         'discount 3%': {'discount_rate': .03}, 'discount 8%': {'discount_rate': .08},
         'caps ∝ ET0g (same total)': {'monthly_water_caps_m3': flat}, 'water price 2.0': {'water_cny_m3': 2.0}}
rows = []
for lab, ch in cases.items():
    p = build_problem({**cfg, **ch}, m1, forcing); x, m = solve(p, 'cost', TARGET)
    util = None
    if m['feasible']:
        mw = (p.arrays['monthly_water_m3'] @ x)
        c = np.array(p.config['monthly_water_caps_m3']); u = mw/np.where(c > 0, c, np.nan)
        util = f"max month {int(np.nanargmax(u.max(axis=0)))+1} ({np.nanmax(u):.1%})"
    rows.append(dict(case=lab, NPC_M=round(m['net_present_cost_cny']/1e6, 2) if m['feasible'] else None, PV_kW=m.get('pv_installed_final_kw'),
                     area=m.get('new_area_total_ha'), note=util)); print(rows[-1], flush=True)
for T in (10, 20):
    p = build_problem({**cfg, 'years': T}, m1, forcing); _, mx = solve(p, 'ecology'); x, m = solve(p, 'cost', .6*mx['ecological_ha_year'])
    rows.append(dict(case=f'horizon {T} yr (60% of own Hmax)', NPC_M=round(m['net_present_cost_cny']/1e6, 2), PV_kW=m['pv_installed_final_kw'], area=m['new_area_total_ha'],
                     note=f"Hmax {mx['ecological_ha_year']:.0f}")); print(rows[-1], flush=True)
c0, mdl, m2, coh, f, _ = m3.load_inputs(); H = c0['horizon_years']
sc = np.exp(c0['wind_log_trend_per_year']*np.arange(H)); tab, _ = wind_demand_factors(tuple(np.unique(sc))); wf = np.array([tab[v].to_numpy() for v in sc])
for frac in (.3, .7):
    t, _ = m3.simulate({**c0, 'project_failed_area_fraction': frac}, mdl, m2, coh, f, wf, 'area', 3000)
    r = t['summary'].set_index('entity').loc['project']; rows.append(dict(case=f'M3 area criterion {frac:.0%}', NPC_M=None, PV_kW=None, area=None,
                     note=f"project RMST {r.restricted_mean_first_passage_years:.2f} yr")); print(rows[-1], flush=True)
for lab, ch in (('drought rain x0.7', {'drought_rain_multiplier': .7}), ('drought supply x0.85', {'drought_supply_multiplier': .85}), ('drought supply x0.5', {'drought_supply_multiplier': .5})):
    t, _ = m3.simulate({**c0, **ch}, mdl, m2, coh, f, wf, lab, 3000)
    r = t['summary'].set_index('entity').loc['project']; rows.append(dict(case='M3 '+lab, note=f"project RMST {r.restricted_mean_first_passage_years:.2f} yr")); print(rows[-1], flush=True)
t, _ = m3.simulate(c0, mdl, m2, coh, f, wf, 'base3000', 3000); r = t['summary'].set_index('entity').loc['project']
rows.append(dict(case='M3 base (3000 paths, for comparison)', note=f"project RMST {r.restricted_mean_first_passage_years:.2f} yr")); print(rows[-1])
pd.DataFrame(rows).to_csv(OUT+'untested_params.csv', index=False)
