import sys, time, numpy as np, pandas as pd
sys.path.insert(0,'Code')
import v7_m3_core as m3
from v7_m1_wind import wind_demand_factors
c, m, m2, coh, f, _ = m3.load_inputs(); H = c['horizon_years']
def factors(cfg):
    sc = np.exp(cfg['wind_log_trend_per_year']*np.arange(H)); tab,_ = wind_demand_factors(tuple(np.unique(sc)))
    return np.array([tab[s].to_numpy() for s in sc])
wf = factors(c)
def run(cfg, vdead, n):
    """Copy of v7_m3_core.simulate core loop (same RNG call order); optional absorbing cover floor vdead (%)."""
    rng = np.random.default_rng(cfg['seed']); C=len(coh); K=m['K_section_pct']; area=coh.area_ha.to_numpy(); crit=cfg['failure_cover_fraction_K']*K
    v=np.broadcast_to(coh.V_end_pct.to_numpy(),(n,C)).copy(); mm=np.broadcast_to(coh.M_end_mm.to_numpy(),(n,C)).copy()
    tau=np.full((n,C),H+1); ptau=np.full(n,H+1); eco=np.zeros(n); dead=np.zeros((n,C),bool)
    for t in range(H):
        dry=rng.random(n)<cfg['drought_probability']+t*cfg['drought_probability_increment']
        lam=cfg['storm_rate_per_year']*np.exp(cfg['storm_rate_log_trend_per_year']*t)*np.where(dry,cfg['storm_rate_drought_multiplier'],1.)
        ret,_=m3.storm_draw(rng,lam[:,None],cfg['storm_loss_low'],cfg['storm_loss_high'])
        eco+=(v/K*area).sum(axis=1)
        for flag in (False,True):
            ff=m3.climate(cfg,f,wf,t,flag); gross,_=m3.allocation(cfg,m2,coh,ff,flag); mask=dry==flag
            if mask.any():
                vn,mn,_,_=m3.batch_year(v[mask],mm[mask],ff,gross,m); v[mask]=vn; mm[mask]=mn
        v*=ret
        if vdead is not None:
            dead |= v < vdead; v = np.where(dead, 0., v)
        tau=np.where((tau==H+1)&(v<crit),t+1,tau)
        hit=((v<crit)*area).sum(axis=1)/area.sum()>=cfg['project_failed_area_fraction']; ptau=np.where((ptau==H+1)&hit,t+1,ptau)
    ever=((tau<=H)*area).sum(axis=1).mean(); cur=((v<crit)*area).sum(axis=1).mean()
    return dict(vdead=vdead, RMST=float(np.minimum(ptau,H).mean()), ever=float(ever), current=float(cur), recovered=float(ever-cur),
                eco=float(eco.mean()), dead_area=float((dead*area).sum(axis=1).mean()))
rows=[]; t0=time.time()
nodis = run({**c,'storm_rate_per_year':0.,'drought_probability':0.,'drought_probability_increment':0.}, None, 200)['eco']
for vd in (None, 1.0, 2.0, 3.0, 5.0):
    r = run(c, vd, c['paths']); r['eco_ratio_vs_no_random_disasters'] = r['eco']/nodis; rows.append(r)
    print({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()}, round(time.time()-t0,1), flush=True)
pd.DataFrame(rows).to_csv('Reports/audit_src/results/m3_mortality.csv', index=False)
