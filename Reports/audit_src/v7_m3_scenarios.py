"""M3 scenario support: one-at-a-time ranking from saved runs, composite scenarios, cross-scenario robustness."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'Code')
import v7_m3_core as m3
from v7_m1_wind import wind_demand_factors
OUT = 'Reports/audit_src/results/'
s = pd.read_csv('Results/v7/model3/summary.csv')
P = s[s.entity == 'project'].set_index('case').restricted_mean_first_passage_years
pa = pd.read_csv('Results/v7/model3/project_annual.csv'); y50 = pa[pa.post_year == 50].set_index('case')
base = P['base_nonstationary']
oat = [('风暴频率 0.10 / 0.50 次/年（均损 30%）', 'joint_rate_0.1_loss_0.3', 'joint_rate_0.5_loss_0.3'),
       ('单次损失均值 15% / 45%（0.25 次/年）', 'joint_rate_0.25_loss_0.15', 'joint_rate_0.25_loss_0.45'),
       ('预警阈值 0.20K / 0.40K', 'threshold_20pctK', 'threshold_40pctK'),
       ('风暴时点：年初 / 年末（基准）', 'storm_at_year_start', None),
       ('申请水量 120% / 80%', 'water_120pct', 'water_80pct'),
       ('气候：偏湿偏缓 / 平稳', 'wetter_calmer', 'stationary_reference'),
       ('取消干旱', 'no_drought', None), ('取消旱年风暴放大', 'no_drought_storm_association', None),
       ('批次间风暴独立', 'independent_cohort_storms', None), ('固定损失 30%', 'fixed_mean_loss', None),
       ('仅风速趋势 / 仅降雨趋势', 'wind_trend_only', 'rain_trend_only')]
rows = []
for lab, a, b in oat:
    va = P[a]; vb = P[b] if b else np.nan
    rows.append(dict(item=lab, case_a=a, rmst_a=round(va, 2), case_b=b, rmst_b=round(vb, 2) if b else None,
                     span=round(abs(va-vb), 2) if b else round(abs(va-base), 2)))
oat = pd.DataFrame(rows).sort_values('span', ascending=False); print(oat.to_string(index=False)); oat.to_csv(OUT+'m3_oat_ranking.csv', index=False)
# robustness: core strip (600 mm ramp) vs 300 mm cohort across every saved case
c = s[s.entity != 'project'].pivot(index='case', columns='entity', values='restricted_mean_first_passage_years')
ratio = (c['eco_y1_ramp_100_300_600']/c['eco_y1_100_to_300_after_3']).drop('no_storm', errors='ignore').dropna()
ratio = ratio[np.isfinite(ratio)]
print('core/300mm RMST ratio across cases: min %.2f median %.2f max %.2f (n=%d)' % (ratio.min(), ratio.median(), ratio.max(), len(ratio)))
print(ratio.sort_values().head(6).round(2).to_dict())
rec = (y50.expected_ever_failed_area_ha - y50.expected_current_failed_area_ha).round(1)
print('recovered ha by case (selected):', rec[['base_nonstationary','joint_rate_0.5_loss_0.45','joint_rate_0.1_loss_0.15','water_80pct','no_irrigation','threshold_40pctK']].to_dict())
ratio.to_csv(OUT+'m3_core_ratio.csv')
# composite scenarios
c0, mdl, m2, coh, f, _ = m3.load_inputs(); H = c0['horizon_years']
def wf(cfg):
    sc = np.exp(cfg['wind_log_trend_per_year']*np.arange(H)); tab, _ = wind_demand_factors(tuple(np.unique(sc)))
    return np.array([tab[x].to_numpy() for x in sc])
comps = {'温和组合': dict(storm_rate_per_year=.10, storm_loss_low=.075, storm_loss_high=.225, wind_log_trend_per_year=-.002, rain_log_trend_per_year=.005,
                       storm_rate_log_trend_per_year=-.005, drought_probability_increment=0., irrigation_multiplier=1.2),
         '基准': {},
         '严酷组合': dict(storm_rate_per_year=.50, storm_loss_low=.225, storm_loss_high=.675, irrigation_multiplier=.8)}
nodis = {**c0, 'storm_rate_per_year': 0., 'drought_probability': 0., 'drought_probability_increment': 0.}
ref, _ = m3.simulate(nodis, mdl, m2, coh, f, wf(nodis), 'nodis', 1000)
eco_ref = ref['project_annual'].query('post_year==50').cumulative_cover_ha_year_mean.iloc[0]
out = []
for lab, ch in comps.items():
    cfg = {**c0, **ch}; tab, _ = m3.simulate(cfg, mdl, m2, coh, f, wf(cfg), lab, 3000)
    sm = tab['summary'].set_index('entity'); pr = tab['project_annual'].query('post_year==50').iloc[0]
    out.append(dict(case=lab, RMST=round(sm.loc['project'].restricted_mean_first_passage_years, 2),
                    RMST_core=round(sm.loc['eco_y1_ramp_100_300_600'].restricted_mean_first_passage_years, 2),
                    p_fail_50=round(sm.loc['project'].p_failure, 3), recovered=round(pr.expected_ever_failed_area_ha-pr.expected_current_failed_area_ha, 1),
                    eco_ratio=round(pr.cumulative_cover_ha_year_mean/eco_ref, 3)))
    print(out[-1], flush=True)
pd.DataFrame(out).to_csv(OUT+'m3_composite.csv', index=False)
