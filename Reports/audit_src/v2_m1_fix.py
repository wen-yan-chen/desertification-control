import json, numpy as np, pandas as pd
rng = np.random.default_rng(20261124)
R = 'Results/v7/model1/'
a = pd.read_csv(R+'yearly_table.csv')
veg = ['YT','MF','QM','RQ','KEL','YL','ALE']
nxt = a[['site','year','P','ET0g']].rename(columns={'year':'target_year','P':'P1','ET0g':'E1'})
t = a[a.site.isin(veg)].dropna(subset=['V','V_next']).merge(nxt, on=['site','target_year'])
t['x'], t['x1'] = t.V/t.K, t.V_next/t.K
tr, te = t[t.year < 2022].copy(), t[t.year >= 2022].copy()
for c in ('P1','E1'):
    m, s = tr.groupby('site')[c].mean(), tr.groupby('site')[c].std()
    for df in (tr, te): df[c+'z'] = (df[c]-df.site.map(m))/df.site.map(s)
# expanding K: 1.15*Q95 of V up to and including year t (known when forecasting t+1)
ek = []
for s,g in a[a.site.isin(veg)].sort_values('year').groupby('site'):
    v = g.V.values
    ek.append(pd.DataFrame({'site':s,'year':g.year.values,'Kexp':[1.15*np.quantile(v[:i+1],0.95) for i in range(len(v))]}))
te = te.merge(pd.concat(ek), on=['site','year'])
def design(df, clim, xcol='x'):
    x = df[xcol].values
    cols = [x*(1-x), -x] + ([df.P1z.values, df.E1z.values] if clim else [])
    return np.column_stack(cols)
def fit(df, clim, lam):
    X, y = design(df, clim), (df.x1-df.x).values
    pen = np.diag([lam]*X.shape[1])
    return np.linalg.solve(X.T@X + pen, X.T@y)
def pred(df, b, clim, expK=False):
    if not expK: return df.x.values + design(df, clim)@b
    xe = (df.V/df.Kexp).values
    d = df.assign(xe=xe); Xe = design(d, clim, 'xe')
    return (xe + Xe@b)*df.Kexp.values/df.K.values
def loso_lam(clim, grid):
    out = {}
    for lam in grid:
        err = []
        for s in tr.site.unique():
            b = fit(tr[tr.site!=s], clim, lam); q = tr[tr.site==s]
            err.append(pred(q,b,clim)-q.x1.values)
        out[lam] = float(np.sqrt(np.mean(np.concatenate(err)**2)))
    return min(out, key=out.get), out
grid = [0,0.01,0.03,0.1,0.3,1,3]
res = {}
y = te.x1.values
res['persistence'] = te.x.values
b0 = fit(tr, False, 0); res['M1 original'] = pred(te,b0,False)
res['expanding K'] = pred(te,b0,False,True)
bc = fit(tr, True, 0); res['+climate (OLS)'] = pred(te,bc,True)
res['expanding K +climate (OLS)'] = pred(te,bc,True,True)
for clim in (False, True):
    lam, cv = loso_lam(clim, grid)
    b = fit(tr, clim, lam)
    tag = f"ridge λ={lam} (LOSO-CV){' +climate' if clim else ''}"
    res[tag] = pred(te,b,clim); print(tag, 'coef', b.round(4), 'cv', {k:round(v,4) for k,v in cv.items()})
    res[tag+' +expK'] = pred(te,b,clim,True)
# joint with CON1-3 (diagnostic; K_coh circular, pixels selected on greening)
coh = pd.read_csv('Data/v7/section_modis/cohort_converted.csv')
nd = 0.0505 + coh.fvc*(0.5827-0.0505); coh['V'] = 100*np.clip((nd-0.05)/0.80,0,1); coh = coh[coh.tau>=0]
g = coh.groupby(['window','t0','tau']).V.agg(['median','count']).reset_index()
g = g[(g['count']>=3)&(g.window!='CON4')].sort_values(['window','t0','tau'])
g['Vn'] = g.groupby(['window','t0'])['median'].shift(-1); g['tn'] = g.groupby(['window','t0'])['tau'].shift(-1)
g = g[g.tn==g.tau+1]
Kc = json.load(open(R+'model1_results.json'))['cohort_transfer']['K_cohort']
xc, x1c = (g['median']/Kc).values, (g.Vn/Kc).values
Xj = np.vstack([design(tr,False), np.column_stack([xc*(1-xc), -xc])]); yj = np.r_[(tr.x1-tr.x).values, x1c-xc]
bj = np.linalg.lstsq(Xj, yj, rcond=None)[0]; res['joint CON1-3 (diagnostic)'] = pred(te,bj,False)
print('cohort pairs', len(g), 'x range', xc.min().round(2), xc.max().round(2), 'joint r,d', bj.round(4), 'x*', (1-bj[1]/bj[0]).round(3),
      'cond(ZtZ)', np.linalg.cond(Xj.T@Xj).round(1), 'corr', np.corrcoef(Xj[:,0],Xj[:,1])[0,1].round(3))
print('training OLS climate coef & SE:')
X = design(tr,True); yy=(tr.x1-tr.x).values; bb=np.linalg.lstsq(X,yy,rcond=None)[0]; e=yy-X@bb
se = np.sqrt(np.diag(e@e/(len(yy)-4)*np.linalg.inv(X.T@X))); print('  coef', bb.round(4), 'se', se.round(4), 't', (bb/se).round(2))
# metrics with site-cluster bootstrap CI of RMSE difference vs persistence
sites = te.site.values; us = np.unique(sites)
rm = lambda e: float(np.sqrt(np.mean(e**2)))
rows = []
for k,p in res.items():
    diffs = []
    for _ in range(4000):
        pick = rng.choice(us, len(us), replace=True); idx = np.concatenate([np.flatnonzero(sites==s) for s in pick])
        diffs.append(rm(p[idx]-y[idx]) - rm(res['persistence'][idx]-y[idx]))
    lo, hi = np.percentile(diffs,[2.5,97.5])
    dirn = int((np.sign(p-te.x.values)==np.sign(y-te.x.values)).sum()) if k!='persistence' else None
    rows.append(dict(method=k, rmse=round(rm(p-y),4), bias=round(float(np.mean(p-y)),4), dir_agree=dirn,
                     d_rmse_vs_pers=round(rm(p-y)-rm(res['persistence']-y),4), ci_lo=round(lo,4), ci_hi=round(hi,4)))
out = pd.DataFrame(rows); print(out.to_string(index=False)); out.to_csv('Reports/audit_src/results/m1_fix_results.csv', index=False)
from math import comb
def binom_p(k,n): return sum(comb(n,i) for i in range(k,n+1))/2**n
print('P(>=13/21 | p=0.5) one-sided =', round(binom_p(13,21),3), ' P(<=9/21) =', round(1-binom_p(10,21),3))
