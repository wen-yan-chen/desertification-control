"""Scenario-table support: tariff sweep, composite M2 scenarios, robustness of M2 decisions across saved runs."""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore'); sys.path.insert(0, 'Code')
from v7_m2_core import load_inputs, build_problem, solve
cfg, m1, forcing = load_inputs(); TARGET = 1258.219166
OUT = 'Reports/audit_src/results/'
rows = []
for pe in np.round(np.arange(0.15, 0.4001, 0.025), 3):
    x, m = solve(build_problem({**cfg, 'pv_price_cny_kwh': float(pe)}, m1, forcing), 'cost', TARGET)
    rows.append(dict(p_e=pe, NPC_M=round(m['net_present_cost_cny']/1e6, 2), PV_kW=m['pv_installed_final_kw'], area=m['new_area_total_ha']))
sweep = pd.DataFrame(rows); print(sweep.to_string(index=False)); sweep.to_csv(OUT+'m2_tariff_sweep.csv', index=False)
cons = {'eco_capex_cny_ha': 65625., 'eco_om_cny_ha_year': 2250., 'pv_om_cny_kw_year': 75., 'pv_capex_cny_kw': 3750., 'pv_price_cny_kwh': .15,
        'annual_water_cap_m3': 1200000., 'monthly_water_caps_m3': [v*.8 for v in cfg['monthly_water_caps_m3']], 'initial_V_pct': 1.}
opt = {'eco_capex_cny_ha': 39375., 'eco_om_cny_ha_year': 750., 'pv_om_cny_kw_year': 25., 'pv_capex_cny_kw': 2250., 'pv_price_cny_kwh': .40,
       'annual_water_cap_m3': 1650000., 'monthly_water_caps_m3': [v*1.1 for v in cfg['monthly_water_caps_m3']], 'initial_V_pct': 4.}
econ = ('eco_capex_cny_ha', 'eco_om_cny_ha_year', 'pv_om_cny_kw_year', 'pv_capex_cny_kw', 'pv_price_cny_kwh')
comp = []
for lab, ch in (('基准', {}), ('经济参数全取不利端', {k: cons[k] for k in econ}), ('经济参数全取有利端', {k: opt[k] for k in econ}),
                ('水与建植全取不利端', {k: v for k, v in cons.items() if k not in econ}), ('水与建植全取有利端', {k: v for k, v in opt.items() if k not in econ}),
                ('全部取不利端', cons), ('全部取有利端', opt)):
    x, m = solve(build_problem({**cfg, **ch}, m1, forcing), 'cost', TARGET)
    comp.append(dict(case=lab, feasible=m['feasible'], NPC_M=round(m['net_present_cost_cny']/1e6, 2) if m['feasible'] else None,
                     PV_kW=m.get('pv_installed_final_kw'), area=m.get('new_area_total_ha'), gross_M=round(m['gross_spending_cny']/1e6, 1) if m['feasible'] else None))
    print(comp[-1], flush=True)
pd.DataFrame(comp).to_csv(OUT+'m2_composite.csv', index=False)
d = pd.read_csv('Results/v7/model2/scenario_decisions.csv'); eco = d[d.kind == 'eco']
rob = eco.groupby('case').apply(lambda g: pd.Series(dict(last_planting_year=g.start_year.max(), area=g.area_ha.sum(),
        staged=bool(g.policy.str.contains('_to_|ramp').any()), policies=';'.join(sorted(set(g.policy))))), include_groups=False)
print(rob.to_string()); rob.to_csv(OUT+'m2_decision_robustness.csv')
