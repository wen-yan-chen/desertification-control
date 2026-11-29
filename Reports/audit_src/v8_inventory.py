"""Single source for the scenario-parameter distribution table (report, figure, paper-ready table)."""
import pandas as pd
OUT = 'Reports/audit_src/results/'
# model, group, symbol, meaning, base, tested range (where), tier, effect, level, key, en_meaning, en_range
A, B, C, D = 'A', 'B', 'C', 'D'
rows = [
 ('M1','生长','$r$','内禀增长率','0.547','自助 0.335--1.168（表 3）',A,'$(r,d)$ 取剔除 YT / 自助 $r{-}d$ 2.5\\% 分位：M2 净现值 18.0 / 47.1 M（新增）','高',1,'Intrinsic growth rate','bootstrap 0.335--1.168'),
 ('M1','生长','$d$','自然衰减率','0.107','自助 0.077--0.202（表 3）',A,'与 $r$ 相关 0.98；平衡点 $1-d/r$ 区间 0.729--0.834','高',1,'Natural decay rate','bootstrap 0.077--0.202'),
 ('M1','生长','$K$','覆盖上限（1.15$\\times$Q95）','38.08\\%','系数 1.15--1.50（本次）',A,'回算 RMSE 不变，被 $r,d$ 吸收；长期情景未测','未测',0,'Cover ceiling','—'),
 ('M1','需水','$V_{\\mathrm{full}}$','满需水覆盖（NDVI 端元）','66.59\\%','64.85--69.40（图 10）',A,'平衡覆盖 17.7--18.3\\%；与 $c$ 只以比值出现','低',0,'Full-demand cover','64.85--69.40\\%'),
 ('M1','需水','$c$','蒸腾系数','1.0','0.7--1.2（图 10）',C,'平衡覆盖 16.2--21.3\\%','高',1,'Transpiration coefficient','0.7--1.2'),
 ('M1','入流','$\\eta_w$','灌溉有效率','0.75','0.65--0.85（图 10）',C,'平衡覆盖 16.7--19.1\\%','中',1,'Irrigation efficiency','0.65--0.85'),
 ('M1','入流','$\\alpha_P$','降雨有效率','0.25','0--1（图 10）',C,'平衡覆盖 17.4--19.4\\%','中',0,'Effective rain fraction','0--1'),
 ('M1','蓄水','$C$','根区容量','75 mm','30--150 mm（图 10；M2 37.5/150）',C,'平衡覆盖不变；M2 净现值 +1.7\\% / $-$0.8\\%','低',0,'Root-zone capacity','30--150 mm'),
 ('M1','蓄水','$p$','无胁迫比例','0.5','0.3--0.7（图 10）',B,'平衡覆盖不变','低',0,'Stress-free fraction','0.3--0.7'),
 ('M1','初值','$V_0$','新植初始覆盖','2\\%','1--4\\%（M2 敏感性）',C,'M2 净现值 +29.1\\% / $-$19.5\\%；面积 400 / 200 ha','高',1,'Initial cover of new stands','1--4\\%'),
 ('M1','初值','$M_0$','新植初始蓄水','37.5 mm','随 $C$ 取 $C/2$',C,'仅随 $C$ 联动测试','低',0,'Initial storage','$C/2$'),
 ('M1','强迫','风速缩放','经 ET$_0$ 的风速变化','1.0','0.8--1.2（图 10）',C,'平衡覆盖 $-$0.70 / +0.82 pp','低',0,'Wind-speed scaling','0.8--1.2'),
 ('M1','诊断','$u_T$','起沙风速阈值','5 m/s','未测',B,'只影响诊断量 $E$、$S$，不进入动力学','低',0,'Saltation threshold','—'),
 ('M2','边界','$T$','规划期','15 年','10 / 20 年（本次；目标取各自 $H_{\\max}$ 的 60\\%）',C,'10 年：光伏 0 MW、350 ha；20 年：10 MW；并决定光伏只在前期建设','高',1,'Planning horizon','10 / 20 yr (new)'),
 ('M2','边界','$i_d$','实际贴现率','5\\%','3\\% / 8\\%（本次）',C,'3\\%：10 MW、净现值 $-$8.2\\%；8\\%：光伏 0 MW','高',1,'Real discount rate','3 / 8\\% (new)'),
 ('M2','目标','$\\varphi$','生态目标比例','60\\%','0--100\\%（前沿）',C,'边际成本 22.6→57.1 千元/(ha·yr)','高',1,'Ecological target share','0--100\\%'),
 ('M2','预算','总预算','15 年毛支出上限','80 M','64 M（M2 敏感性）',C,'净现值 +0.4\\%','低',0,'Total budget','64 M'),
 ('M2','预算','年度预算','年毛支出上限','12 M','9 / 15 M（本次）',C,'光伏 5.5 / 10 MW；净现值 +5.6\\% / $-$4.5\\%','中',1,'Annual budget','9 / 15 M (new)'),
 ('M2','水','年供水上限','年取水上限','150 万 m$^3$','$-$20\\% / +10\\%（与月上限同比例）',C,'净现值 +9.7\\%（350 ha）/ $-$1.4\\%','中',1,'Annual water cap','$-$20\\% / +10\\%'),
 ('M2','水','月上限曲线','12 个月输水上限','5--24 万 m$^3$','同比例缩放；按 ET$_{0g}$ 比例重排（总量不变，本次）',C,'重排后最紧月份变为 3 月（90\\%），面积 250 ha，净现值 $-$4.9\\%','中',1,'Monthly canal caps','rescaled; reshaped (new)'),
 ('M2','土地','土地上限','林带 + 光伏占地上限','1,200 ha','未测',C,'非紧约束（占用 26.6\\%）','低',0,'Land cap','—'),
 ('M2','土地','新增面积上限','年新植上限','200 ha/年','未测',C,'80\\% 目标下第 1 年为紧约束','未测',0,'Annual planting cap','—'),
 ('M2','劳力','劳力上限','年人日上限','12,000','6,000（M2 敏感性）',C,'最优解不变（常态占用 8.3\\%）','低',0,'Labour cap','6,000'),
 ('M2','劳力','$\\ell_b,\\ell_m,\\ell_p,\\ell_{pm}$','工效','30, 3, 0.1, 0.01','未测',C,'劳力为非紧约束，预计影响低','低',0,'Labour rates','—'),
 ('M2','成本','$c_b$','造林单价','52,500 元/ha','$\\pm$25\\%',B,'净现值 +18.1\\% / $-$17.7\\%','高',1,'Planting capex','$\\pm$25\\%'),
 ('M2','成本','$c_m$, $c_{pm}$','林带 / 光伏运维单价','1,500 / 50','$\\pm$50\\%（同时变化）',C,'净现值 +14.8\\% / $-$16.3\\%；光伏 5.6 / 10 MW','高',1,'O\\&M rates','$\\pm$50\\%'),
 ('M2','成本','$c_w$','水价','1.0 元/m$^3$','2.0（本次）',C,'净现值 +31.9\\%；光伏 9.1 MW','高',1,'Water price','2.0 (new)'),
 ('M2','光伏','$c_p$','光伏造价','3,000 元/kW','$\\pm$25\\%',C,'+25\\%：光伏 0 MW（+9.8\\%）；$-$25\\%：$-$30.0\\%','高',1,'PV capex','$\\pm$25\\%'),
 ('M2','光伏','$p_e$','上网电价','0.30 元/kWh','0.15--0.40（本次扫描步长 0.025）',C,'$\\le$0.25 时 0 MW；0.275 时 2.3 MW；$\\ge$0.30 时 9.5--10 MW','高',1,'PV tariff','0.15--0.40'),
 ('M2','光伏','$e_0$','首年净发电量','1,500 kWh/kW','未测',C,'只以 $p_e e_0$ 进入收入，效应等同电价同比例变化','高',1,'First-year yield','equivalent to $p_e$'),
 ('M2','光伏','$d_p$','光伏衰减率','0.5\\%/年','未测',B,'文献中位值；预计影响低','低',0,'PV degradation','—'),
 ('M2','光伏','光伏容量上限','并网上限','10 MW','未测',C,'电价 $\\ge$0.325 时为紧约束','未测',0,'PV capacity cap','—'),
 ('M2','光伏','$\\alpha_p$, $w_c$','占地 / 清洗水','0.002 ha/kW；0.02 m$^3$/kW','未测',C,'清洗水占总用水 0.018\\%','低',0,'PV land / cleaning water','—'),
 ('M2','光伏','光伏投资占比下限','政策约束','0','10\\% / 30\\%',C,'最优解不变','低',0,'Minimum PV share','10\\% / 30\\%'),
 ('M2','数值','$\\Delta_A$, $\\Delta_P$','地块 / 光伏单元','50 ha / 100 kW','25 ha',D,'净现值 $-$0.22\\%','低',0,'Lot sizes','25 ha'),
 ('M2','数值','方案库','18 个灌溉方案','18','仅恒定配额 5 个',C,'净现值 +6.65\\%','中',0,'Irrigation library','constant only'),
 ('M3','灾害','$\\lambda_0$','基准风暴频率','0.25 次/年','0.10--0.50（均损 30\\%）',C,'项目 RMST 16.7 / 3.7 年','高',1,'Storm rate','0.10--0.50 /yr'),
 ('M3','灾害','$U$','单次覆盖损失','U(0.10, 0.50)','均值 15--45\\%',C,'项目 RMST 20.7 / 5.2 年','高',1,'Loss per storm','mean 15--45\\%'),
 ('M3','灾害','$p^{\\mathrm{dr}}$','干旱概率（含年增量）','0.12（+0.002/年）','取消干旱',C,'RMST +0.73 年','低',0,'Drought probability','removed'),
 ('M3','灾害','干旱乘子','降雨 / 需水 / 供水','0.40 / 1.15 / 0.70','降雨 0.7；供水 0.85 / 0.5（本次）',C,'RMST 7.27--7.45 年（同路径数基准 7.38）','低',0,'Drought multipliers','rain 0.7; supply 0.5--0.85 (new)'),
 ('M3','灾害','旱年风暴放大','旱年风暴率乘子','1.5','1.0',C,'RMST +0.51 年','低',0,'Drought storm multiplier','1.0'),
 ('M3','气候','趋势','风 / 雨 / 风暴率年趋势','+0.5 / $-$0.5 / +1\\%','平稳；偏湿偏缓；单项',C,'RMST 7.5--8.2 年（$\\le$0.7 年）','低',0,'Climate trends','stationary / wetter'),
 ('M3','供水','申请水量倍数','相对 M2 末年申请','1.0','0.8 / 1.2',C,'RMST 6.5 / 8.1 年；0.8 时恢复面积 61.4 ha','中',1,'Irrigation multiplier','0.8--1.2'),
 ('M3','判据','$\\rho$','预警覆盖阈值','0.30$K$','0.20$K$ / 0.40$K$',C,'RMST 17.1 / 4.4 年','高',1,'Warning threshold','0.20--0.40 K'),
 ('M3','判据','面积判据','项目预警面积比例','50\\%','30\\% / 70\\%（本次）',C,'RMST 7.38 / 7.41 年（批次共同受灾，影响小）','低',0,'Project area criterion','30 / 70\\% (new)'),
 ('M3','结构','风暴时点','年初 / 年末','年末','年初',C,'RMST 9.45 年（+2.3）','中',0,'Shock timing','start of year'),
 ('M3','结构','批次间关联','共同 / 独立风暴','共同','独立',C,'RMST 6.56 年','低',0,'Shared storms','independent'),
 ('M3','结构','不可逆阈值','低于即死亡、不补植','无','1 / 2 / 3 / 5\\%（本次）',C,'恢复 99.0 / 96.7 / 88.1 / 49.1 ha；效益 65.4--51.6\\%','高',1,'Irreversible-loss threshold','1--5\\% (new)'),
 ('M3','数值','路径数','蒙特卡洛路径','6,000','3,000（敏感性）',D,'RMST 标准误 0.077 年','低',0,'MC paths','3,000'),
]
cols = ['model','group','symbol','meaning','base','tested','tier','effect','level','key','en_meaning','en_range']
df = pd.DataFrame(rows, columns=cols); df.to_csv(OUT+'parameter_inventory.csv', index=False)
print('total', len(df)); print(pd.crosstab(df.model, df.tier, margins=True)); print(pd.crosstab(df.model, df.level, margins=True))
tiername = {'A':'A 数据拟合','B':'B 外部迁移','C':'C 情景设定','D':'D 数值设置'}
with open(OUT+'inventory_rows.tex','w') as f:
    for m, g in df.groupby('model', sort=False):
        f.write('\\rowcolor{SoftGray}\\multicolumn{7}{@{}l@{}}{\\sffamily\\bfseries Model %s}\\\\\n' % m[-1])
        for r in g.itertuples():
            lv = {'高':'\\textcolor{Crimson}{\\textbf{高}}','中':'\\textcolor{Amber}{\\textbf{中}}','低':'低','未测':'\\textcolor{Steel}{未测}'}[r.level]
            f.write(f'{r.symbol} & {r.meaning} & {r.base} & {r.tested} & {r.tier} & {r.effect} & {lv}\\\\\n')
key = df[df.key == 1]

# ---- paper-ready English table (key parameters only), to be \input into the paper's appendix or Section 4
en_base = {'$r$':'0.547','$d$':'0.107','$c$':'1.0','$\\eta_w$':'0.75','$V_0$':'2\\%','$T$':'15 yr','$i_d$':'5\\%','$\\varphi$':'60\\%',
           '年度预算':'12 M CNY/yr','年供水上限':'1.5 M m$^3$/yr','月上限曲线':'0.03--0.24 M m$^3$','$c_b$':'52{,}500 CNY/ha',
           '$c_m$, $c_{pm}$':'1{,}500 CNY/ha; 50 CNY/kW','$c_p$':'3{,}000 CNY/kW','$p_e$':'0.30 CNY/kWh','$e_0$':'1{,}500 kWh/kW','$c_w$':'1.0 CNY/m$^3$',
           '$\\lambda_0$':'0.25 /yr','$U$':'U(0.10, 0.50)','申请水量倍数':'1.0','$\\rho$':'0.30$K$','不可逆阈值':'none'}
en_sym = {'$c_w$':'$c_w$','年度预算':'$D^{\\max}_t$','年供水上限':'$Q^{\\max}$','月上限曲线':'$Q^{\\max}_m$','申请水量倍数':'$m_I$','不可逆阈值':'$V_{\\mathrm{dead}}$'}
en_effect = {'$r$':'M2 NPC 18.0--47.1 M (new)','$d$':'with $r$; $1-d/r$: 0.73--0.83','$c$':'$V^*$ 16.2--21.3\\%','$\\eta_w$':'$V^*$ 16.7--19.1\\%',
             '$V_0$':'NPC +29\\% / $-$19\\%','$T$':'10 yr: PV 0 MW; 20 yr: 10 MW','$i_d$':'8\\%: PV 0 MW','$\\varphi$':'marginal cost 23$\\to$57 k CNY',
             '年度预算':'PV 5.5 / 10 MW','年供水上限':'NPC +9.7\\% / $-$1.4\\%','月上限曲线':'reshaped: tightest month Mar','$c_b$':'NPC +18\\% / $-$18\\%',
             '$c_m$, $c_{pm}$':'NPC +15\\% / $-$16\\%','$c_p$':'PV 0 MW / NPC $-$30\\%','$p_e$':'PV 0 MW if $p_e\\le0.25$','$e_0$':'acts via $p_e e_0$','$c_w$':'NPC +32\\% at 2.0',
             '$\\lambda_0$':'RMST 16.7 / 3.7 yr','$U$':'RMST 20.7 / 5.2 yr','申请水量倍数':'RMST 8.1 / 6.5 yr','$\\rho$':'RMST 17.1 / 4.4 yr',
             '不可逆阈值':'recovered 99$\\to$49 ha'}
tier_en = {'A':'fitted','B':'transferred','C':'scenario','D':'numerical'}
with open('Reports/audit_src/paper_scenario_table.tex','w') as f:
    f.write('% Paper-ready scenario-parameter table (English). Requires booktabs and tabularx (already loaded in Paper/main.tex).\n')
    f.write('% Evidence: fitted = estimated from data; transferred = taken from an external source; scenario = declared assumption.\n')
    f.write('\\begin{table}[htbp]\n\\centering\\scriptsize\n\\caption{Scenario parameters: evidence, tested range and effect on headline results.}\\label{tab:scenario-params}\n')
    f.write('\\setlength{\\tabcolsep}{3pt}\\renewcommand{\\arraystretch}{1.12}\n\\begin{tabularx}{\\linewidth}{@{}c l >{\\raggedright\\arraybackslash}X >{\\raggedright\\arraybackslash}p{0.15\\linewidth} >{\\raggedright\\arraybackslash}p{0.15\\linewidth} l >{\\raggedright\\arraybackslash}X@{}}\n\\toprule\n')
    f.write('Model & Symbol & Meaning & Base & Tested & Evidence & Effect \\\\ \\midrule\n')
    for r in key.itertuples():
        sym = en_sym.get(r.symbol, r.symbol)
        f.write(f'{r.model[-1]} & {sym} & {r.en_meaning} & {en_base[r.symbol]} & {r.en_range} & {tier_en[r.tier]} & {en_effect[r.symbol]} \\\\\n')
    f.write('\\bottomrule\n\\end{tabularx}\n\\end{table}\n')
print('paper table written')
