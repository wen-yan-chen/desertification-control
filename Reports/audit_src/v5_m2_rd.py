import sys, copy, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore'); sys.path.insert(0,'Code')
from v7_m2_core import load_inputs, build_problem, solve
cfg, m1, forcing = load_inputs()
bs = pd.read_csv('Results/v7/model1/parameter_cluster_bootstrap.csv'); bs['net'] = bs.r-bs.d
q = {lab: bs.iloc[(bs.net-bs.net.quantile(qq)).abs().argmin()] for lab,qq in (('bootstrap r-d P2.5',.025),('bootstrap r-d P50',.5),('bootstrap r-d P97.5',.975))}
cases = [('adopted', m1['r'], m1['d']), ('LOSO without YT', 0.958, 0.168)] + [(k, float(v.r), float(v.d)) for k,v in q.items()]
TARGET = 1258.219166  # absolute ecological target of the paper's base case
rows = []
for lab, r, d in cases:
    mm = copy.deepcopy(m1); mm['r'], mm['d'] = r, d
    try:
        p = build_problem(cfg, mm, forcing)
    except ValueError as e:
        rows.append(dict(case=lab, r=round(r,3), d=round(d,3), note=f'not runnable: {e} (vegetation_step requires r<=1)')); print(rows[-1]); continue
    _, mx = solve(p, 'ecology'); x, mb = solve(p, 'cost', TARGET)
    rows.append(dict(case=lab, r=round(r,3), d=round(d,3), x_star=round(1-d/r,3), Hmax=round(mx['ecological_ha_year'],0),
                     feasible=mb['feasible'], NPC_M=round(mb['net_present_cost_cny']/1e6,2) if mb['feasible'] else None,
                     area=mb.get('new_area_total_ha'), PV_kW=mb.get('pv_installed_final_kw')))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv('Reports/audit_src/results/m2_rd_uncertainty.csv', index=False)
