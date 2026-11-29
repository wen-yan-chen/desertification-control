# -*- coding: utf-8 -*-
"""Audit figures (v2). Every number is read from repo results or Reports/audit_src/results/*.csv."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
from matplotlib.font_manager import FontProperties, fontManager

ROOT = Path("/Users/zhangjiarui/Documents/GitHub/desertification-control")
OUT = ROOT/"Reports/audit_figs"; OUT.mkdir(parents=True, exist_ok=True)
VER = ROOT/"Reports/audit_src/results"
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"
fontManager.addfont(FONT)
plt.rcParams.update({"font.family": FontProperties(fname=FONT).get_name(), "axes.unicode_minus": False,
                     "mathtext.fontset": "dejavusans", "savefig.dpi": 300, "font.size": 8})
F = lambda s, w="normal": FontProperties(fname=FONT, size=s, weight=w)
NAVY, RED, AMB, BLUE, GRN, GRY = "#1B2A4A", "#B03A2E", "#B9770E", "#21618C", "#1E8449", "#7F8C8D"
REDB, AMBB, BLUB, GRNB, LINE = "#FBEDEC", "#FEF5E7", "#EBF5FB", "#EAFAF1", "#D5D8DC"

def style(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color("#AAB7B8")
    ax.tick_params(labelsize=7.5, colors="#2C3E50")
def title(ax, s): ax.set_title(s, fontproperties=F(9.2, "bold"), color=NAVY, loc="left", pad=6)

# ---------------------------------------------------------------- Fig 1 overview
def fig1():
    fig, ax = plt.subplots(figsize=(10.6, 5.0)); ax.set_xlim(0, 4); ax.set_ylim(0, 3.2); ax.axis("off")
    cols = ["Model 1  水分—覆盖动力学", "Model 2  15 年建设与配置", "Model 3  50 年复合灾害", "跨模型 / 全文"]
    rows = [("三级\n表述与一致性", BLUE, BLUB), ("二级\n不必要的复杂度", AMB, AMBB), ("一级\n影响结论稳健性\n或题目完成度", RED, REDB)]
    x0, y0 = 0.70, 0.10; cw = (3.97-x0)/4; rh = (2.80-y0)/3
    for i, c in enumerate(cols):
        ax.add_patch(mp.FancyBboxPatch((x0+i*cw+.03, 2.84), cw-.06, .28, boxstyle="round,pad=0.01,rounding_size=0.03", fc=NAVY, ec="none"))
        ax.text(x0+i*cw+cw/2, 2.98, c, ha="center", va="center", color="white", fontproperties=F(8.2, "bold"))
    for j, (n, c, bg) in enumerate(rows):
        y = y0+j*rh
        ax.add_patch(mp.FancyBboxPatch((.02, y+.04), x0-.07, rh-.08, boxstyle="round,pad=0.01,rounding_size=0.03", fc=c, ec="none"))
        ax.text(.02+(x0-.07)/2, y+rh/2, n, ha="center", va="center", color="white", fontproperties=F(7.8, "bold"), linespacing=1.3)
        for i in range(4):
            ax.add_patch(mp.FancyBboxPatch((x0+i*cw+.03, y+.04), cw-.06, rh-.08, boxstyle="round,pad=0.01,rounding_size=0.02", fc=bg, ec=LINE, lw=.7))
    cards = {
     (2,0): ("[S2] 参数可辨识性与回算能力", "回算 RMSE 0.0635，基准 0.0536\nr、d 自助相关系数 0.98\n(r,d) 不确定 → M2 成本 18–47 M", "无需新数据；需重跑 M2/M3"),
     (2,1): ("[S1] 关键结论依赖情景设定", "5 月占用率最高源于月上限设定\n电价 0.15 或造价 +25% 时光伏为 0\n第 5 年起建光伏不盈利（期末截断）", "无需新数据；整理已有结果"),
     (2,2): ("[S3] 恢复结论依赖结构假设", "模型无不可逆损失阈值\n阈值 5% 时恢复面积 99→49 ha\nRMST 随灾害参数 2.8–41.8 年", "无需新数据；补一组情景"),
     (2,3): ("[S1] 缺情景参数分类与分档", "M2 未列 12 个月上限与 18 个方案\nM3 约 14 个灾害/气候参数无表\n摘要只报基准单点值", "无需新数据；补表"),
     (1,0): ("[M1] 日步长与冗余参数", "输入为月气候态按日均摊\nC、p 不改变平衡覆盖\nc 与 V_full 只以比值出现；有闭式解", "无需新数据"),
     (1,1): ("[M2] 非紧约束与可忽略项", "劳力常态占用 8.3%，上限减半不变\n清洗水占总用水 0.018%\n25 ha 网格使成本仅变 -0.22%", "无需新数据"),
     (1,2): ("[M3] 马尔可夫链的定位", "仅适用于平稳、单批次、无恢复\n与 MC 最大差 1.05 pp，9/9 在区间\n属数值核验，非独立验证", "无需新数据"),
     (1,3): ("[S4] 风沙相互作用覆盖不足", "M1 仅有风→ET0 单向通道\n暴露指数 S 不反馈植被与土壤\n直接风损交由 M3 情景表示", "受数据限制；可作情景"),
     (0,0): ("[R3] 公式—算法一致性", "Eq.(4) 以入流前 M_j 定义 K_s\n算法与代码用入流后蓄水\n表 3 引用易误读数值来源", "无需新数据"),
     (0,1): ("[R1] 表达方式", "Eq.(9) 三重下标求和\nQ_t、Q_t,m、L_t 无显式定义\n可改为预计算系数的线性式", "无需新数据"),
     (0,2): ("[R1] 表达方式", "Eq.(12) 随机上限连乘\nγ 与 Eq.(6) 心理常数同名\n可改为两步文字描述", "无需新数据"),
     (0,3): ("[R2] 符号重用（11 组）", "R_t、Q、D、N、γ、T、V_0\nj、s、p、α_P / α_p\n建议统一重命名", "无需新数据"),
    }
    for (j, i), (t, b, tag) in cards.items():
        x, y = x0+i*cw, y0+j*rh
        ax.text(x+.06, y+rh-.12, t, ha="left", va="top", color=NAVY, fontproperties=F(7.4, "bold"))
        ax.text(x+.06, y+rh-.29, b, ha="left", va="top", color="#2C3E50", fontproperties=F(6.3), linespacing=1.35)
        col = AMB if "受数据" in tag else GRN
        ax.text(x+cw-.07, y+.09, tag, ha="right", va="bottom", color=col, fontproperties=F(6.2, "bold"))
    fig.savefig(OUT/"fig1_overview.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------------------------------------------------------------- Fig 2 Model 1
def fig2():
    a = pd.read_csv(ROOT/"Results/v7/model1/yearly_table.csv"); veg = ["YT","MF","QM","RQ","KEL","YL","ALE"]
    t = a[a.site.isin(veg)].dropna(subset=["V","V_next"]).copy(); t["x"], t["x1"] = t.V/t.K, t.V_next/t.K
    tr, te = t[t.year<2022], t[t.year>=2022].copy()
    Z = np.column_stack([tr.x*(1-tr.x), -tr.x]); b = np.linalg.lstsq(Z, (tr.x1-tr.x).values, rcond=None)[0]
    te["bias"] = te.x + b[0]*te.x*(1-te.x) - b[1]*te.x - te.x1
    bias = te.groupby("site").bias.mean().reindex(["QM","ALE","RQ","YL","KEL","MF","YT"])
    fig, axs = plt.subplots(1, 3, figsize=(11.4, 3.7), gridspec_kw={"width_ratios": [1, 1.05, 1.25]})
    ax = axs[0]; yy = np.arange(len(bias))
    ax.barh(yy, bias.values, color=[RED if v < -.03 else (AMB if v < 0 else GRN) for v in bias], height=.6, alpha=.9)
    ax.axvline(0, color=NAVY, lw=.8); ax.set_yticks(yy); ax.set_yticklabels(bias.index, fontproperties=F(7.5))
    for k, v in enumerate(bias.values):
        ax.text(v+(-.003 if v < 0 else .003), k, f"{v:+.3f}", va="center", ha="right" if v < 0 else "left", fontproperties=F(6.8))
    ax.set_xlim(-.11, .07); ax.set_xlabel("测试期平均偏差（预测 - 观测，单位 V/K）", fontproperties=F(7.5))
    title(ax, "(a) 2023–2025 一步回算偏差（n = 21）"); style(ax)
    ax = axs[1]; bs = pd.read_csv(ROOT/"Results/v7/model1/parameter_cluster_bootstrap.csv")
    ax.scatter(bs.r, bs.d, s=7, color=BLUE, alpha=.45, lw=0)
    rr = np.linspace(.2, 1.4, 50)
    for xs in (.70, .75, .80, .85):
        ax.plot(rr, (1-xs)*rr, color=GRY, lw=.6, ls="--"); pass
    ax.axvline(1, color=RED, lw=.8); ax.text(1.48, .012, "虚线：x* = 0.70 / 0.75 / 0.80 / 0.85\n（自左上至右下）", ha="right", fontproperties=F(6.0), color=GRY); ax.text(1.02, .275, "r = 1：vegetation_step 定义域上限", ha="left", fontproperties=F(6.2), color=RED)
    ax.plot(.5467, .1073, "o", ms=6, color=NAVY); ax.annotate("采用值 (0.547, 0.107)", (.5467, .1073), (.24, .175), fontproperties=F(6.6), arrowprops=dict(arrowstyle="-", color=NAVY, lw=.6))
    ax.plot(.958, .168, "s", ms=5.5, color=AMB); ax.annotate("剔除 YT (0.958, 0.168)", (.958, .168), (.50, .255), fontproperties=F(6.6), color=AMB, arrowprops=dict(arrowstyle="-", color=AMB, lw=.6))
    ax.text(.98, .20, "300 次站点整群自助\ncorr(r, d) = 0.98；r > 1 占 13.7%\nx* 95% 区间 0.729–0.834\nr - d 95% 区间 0.246–0.977", transform=ax.transAxes, va="bottom", ha="right", fontproperties=F(6.6), color=NAVY, bbox=dict(boxstyle="round,pad=.25", fc="white", ec=LINE))
    ax.set_xlim(.2, 1.5); ax.set_ylim(0, .3); ax.set_xlabel("r", fontproperties=F(7.5)); ax.set_ylabel("d", fontproperties=F(7.5))
    title(ax, "(b) r 与 d 单独不稳定，平衡点相对稳定"); style(ax)
    ax = axs[2]; res = pd.read_csv(VER/"m1_fix_results.csv").set_index("method")
    order = [("M1 original", "原模型"), ("expanding K", "滚动更新 K"), ("ridge λ=0.1 (LOSO-CV)", "岭回归（λ 由训练集留一站 CV 选定）"),
             ("ridge λ=0.1 (LOSO-CV) +climate", "岭回归 + 目标年降水/ET0 距平"), ("ridge λ=0.1 (LOSO-CV) +climate +expK", "岭回归 + 距平 + 滚动 K"),
             ("joint CON1-3 (diagnostic)", "联合 CON1–3（存在选择偏差）")]
    yy = np.arange(len(order))[::-1]
    for y, (k, lab) in zip(yy, order):
        r = res.loc[k]; ax.plot([r.ci_lo, r.ci_hi], [y, y], color=NAVY, lw=1.2); ax.plot(r.d_rmse_vs_pers, y, "o", color=RED if k == "M1 original" else BLUE, ms=5)
        ax.text(.0325, y, f"RMSE {r.rmse:.4f}   方向 {int(r.dir_agree)}/21", va="center", fontproperties=F(6.6), color="#2C3E50")
    ax.axvline(0, color=GRY, lw=.8, ls="--"); ax.text(0.0005, len(order)-.35, "沿用上年值 RMSE 0.0536", fontproperties=F(6.4), color=GRY)
    ax.set_yticks(yy); ax.set_yticklabels([l for _, l in order], fontproperties=F(6.8)); ax.set_xlim(-.012, .058); ax.set_ylim(-.6, len(order)-.1)
    ax.set_xlabel("RMSE 差值（方法 - 沿用上年值），站点整群自助 95% 区间", fontproperties=F(7.2))
    title(ax, "(c) 各改进方案均未显著优于沿用上年值"); style(ax)
    fig.tight_layout(w_pad=1.2); fig.savefig(OUT/"fig2_m1.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------------------------------------------------------------- Fig 3 scenario dependence
def fig3():
    mon = pd.read_csv(ROOT/"Results/v7/model2/monthly.csv"); y8 = mon[mon.year == 8].set_index("month")
    s = pd.read_csv(ROOT/"Results/v7/model2/scenario_summary.csv").set_index("case"); base = s.loc["base"].net_present_cost_cny
    rd = pd.read_csv(VER/"m2_rd_uncertainty.csv").dropna(subset=["NPC_M"]).set_index("case")
    m3 = pd.read_csv(ROOT/"Results/v7/model3/summary.csv")
    fig, axs = plt.subplots(1, 3, figsize=(11.4, 3.8), gridspec_kw={"width_ratios": [1, 1.35, .95]})
    ax = axs[0]; u = (y8.gross_water_m3/y8.cap_m3*100).values; cap = y8.cap_m3.values/1e4
    ax.bar(range(1, 13), u, color=[RED if m == 5 else (AMB if v > 85 else BLUE) for m, v in zip(range(1, 13), u)], width=.66, alpha=.9)
    for m in (4, 5, 6): ax.text(m, u[m-1]+1.5, f"{u[m-1]:.1f}", ha="center", fontproperties=F(6.5))
    ax2 = ax.twinx(); ax2.plot(range(1, 13), cap, color=NAVY, marker="o", ms=3, lw=1); ax2.set_ylabel("月上限（万 m$^3$，情景设定）", fontproperties=F(7.2)); ax2.set_ylim(0, 40)
    ax2.spines["top"].set_visible(False); ax2.tick_params(labelsize=7)
    ax.set_xticks(range(1, 13)); ax.set_xlabel("月份", fontproperties=F(7.5)); ax.set_ylabel("占用率（%）", fontproperties=F(7.5)); ax.set_ylim(0, 128)
    ax.text(.98, .97, "灌溉按 ET0g 比例分配到各月\n需求/上限比：4 月 10.1，5 月 10.8", transform=ax.transAxes, va="top", ha="right", fontproperties=F(6.6), color=NAVY)
    title(ax, "(a) 第 8 年各月渠系占用率"); style(ax)
    ax = axs[1]
    lab = {"pv_price_high":"电价 0.40","pv_capex_low":"光伏造价 -25%","initial_cover_high":"初始覆盖 4%","eco_capex_low":"造林单价 -25%","om_low":"运维 -50%",
           "water_relax_10pct":"供水 +10%","storage_high":"C = 150 mm","finer_area_grid":"25 ha 网格","labor_low":"劳力上限减半","budget_low":"总预算 64 M",
           "storage_low":"C = 37.5 mm","constant_irrigation_only":"仅恒定配额方案","water_low":"供水 -20%","pv_price_low":"电价 0.15（光伏 0）","pv_capex_high":"光伏造价 +25%（光伏 0）",
           "om_high":"运维 +50%","eco_capex_high":"造林单价 +25%","initial_cover_low":"初始覆盖 1%"}
    items = [(v, s.loc[k].net_present_cost_cny/base-1, False) for k, v in lab.items()]
    items += [("M1 参数：剔除 YT 拟合值", rd.loc["LOSO without YT"].NPC_M*1e6/base-1, True), ("M1 参数：自助 r-d 2.5% 分位", rd.loc["bootstrap r-d P2.5"].NPC_M*1e6/base-1, True)]
    items.sort(key=lambda z: z[1]); yy = np.arange(len(items))
    ax.barh(yy, [z[1]*100 for z in items], color=[AMB if z[2] else (RED if z[1] > 0 else GRN) for z in items], height=.66, alpha=.9)
    for y, z in zip(yy, items): ax.text(z[1]*100+(1.5 if z[1] >= 0 else -1.5), y, f"{z[1]*100:+.1f}%", va="center", ha="left" if z[1] >= 0 else "right", fontproperties=F(6.2))
    ax.set_yticks(yy); ax.set_yticklabels([z[0] for z in items], fontproperties=F(6.5)); ax.axvline(0, color=NAVY, lw=.8); ax.set_xlim(-62, 110)
    ax.set_xlabel("净现值成本相对基准变化（%），固定生态目标 1,258 ha·yr", fontproperties=F(7.2))
    ax.text(.98, .03, "橙色：本次复算新增\n（论文未做 M1 参数传递）", transform=ax.transAxes, ha="right", fontproperties=F(6.5), color=AMB)
    title(ax, "(b) M2 对各情景参数的敏感性"); style(ax)
    ax = axs[2]; mat = np.zeros((3, 3))
    for i, r in enumerate((.1, .25, .5)):
        for j, l in enumerate((.15, .3, .45)):
            mat[i, j] = m3[(m3.case == f"joint_rate_{r}_loss_{l}") & (m3.entity == "project")].restricted_mean_first_passage_years.iloc[0]
    ax.imshow(mat, cmap="RdYlGn", vmin=0, vmax=45, aspect="auto")
    for i in range(3):
        for j in range(3): ax.text(j, i, f"{mat[i,j]:.1f}", ha="center", va="center", fontproperties=F(8, "bold"), color="white" if (mat[i,j] < 11 or mat[i,j] > 38) else NAVY)
    ax.set_xticks(range(3)); ax.set_xticklabels(["均损 15%", "均损 30%", "均损 45%"], fontproperties=F(6.8))
    ax.set_yticks(range(3)); ax.set_yticklabels(["0.10 次/年", "0.25 次/年", "0.50 次/年"], fontproperties=F(6.8))
    ax.set_xlabel("基准（U(0.10,0.50)）：7.13 年", fontproperties=F(7))
    title(ax, "(c) M3 项目 RMST(50)（年）"); 
    fig.tight_layout(w_pad=1.0); fig.savefig(OUT/"fig3_scenarios.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------------------------------------------------------------- Fig 4 verification experiments
def fig4():
    br = pd.read_csv(VER/"m2_budget_rule.csv"); mo = pd.read_csv(VER/"m3_mortality.csv")
    fig, axs = plt.subplots(1, 2, figsize=(10.6, 3.4), gridspec_kw={"width_ratios": [1.05, 1]})
    ax = axs[0]; rules = ["gross (paper)", "net total budget", "net total+annual"]; names = ["论文口径：毛支出", "总预算扣除光伏收入", "总预算与年度预算均扣除"]
    targets = br.target.unique(); w = .26
    for k, (rule, nm, col) in enumerate(zip(rules, names, (NAVY, BLUE, GRN))):
        q = br[br.rule == rule].set_index("target").loc[targets]
        bars = ax.bar(np.arange(3)+(k-1)*w, q.NPC_M, w, color=col, alpha=.88, label=nm)
        for bx, v, pv in zip(bars, q.NPC_M, q.PV_kW): ax.text(bx.get_x()+w/2, v+.8, f"{v:.2f}\n{pv/1000:.1f} MW", ha="center", fontproperties=F(5.8))
    ax.set_xticks(range(3)); ax.set_xticklabels(["60% 目标", "80% 目标", "100% 目标"], fontproperties=F(7.5)); ax.set_ylim(0, 92)
    ax.set_ylabel("净现值成本（M 元）", fontproperties=F(7.5)); ax.legend(prop=F(6.8), frameon=False, loc="upper left")
    ax.text(.99, .985, "目标均按论文 H_max = 2,097 的比例取绝对值\n80% 时起作用的约束：5 月月上限、第 1 年新增面积", transform=ax.transAxes, ha="right", va="top", fontproperties=F(6.3), color=NAVY)
    title(ax, "(a) 复算：允许光伏收入用于支出后成本基本不变"); style(ax)
    ax = axs[1]; lab = ["无阈值\n（论文）", "1%", "2%\n(=新植覆盖)", "3%", "5%"]; x = np.arange(len(mo))
    ax.bar(x, mo.recovered, color=BLUE, width=.55, alpha=.88)
    for i, v in enumerate(mo.recovered): ax.text(i, v+2, f"{v:.1f} ha", ha="center", fontproperties=F(6.6))
    ax.set_ylabel("第 50 年已恢复面积（ha）", fontproperties=F(7.5), color=BLUE); ax.set_ylim(0, 125); ax.set_xticks(x); ax.set_xticklabels(lab, fontproperties=F(7))
    ax.set_xlabel("不可逆损失阈值：覆盖度低于该值即视为死亡且不补植", fontproperties=F(7.2))
    a2 = ax.twinx(); a2.plot(x, mo.eco_ratio_vs_no_random_disasters*100, color=RED, marker="o", ms=4, lw=1.2); a2.set_ylim(40, 70)
    for i, v in enumerate(mo.eco_ratio_vs_no_random_disasters*100): a2.text(i+(.08 if i < 4 else -.12), v+(.9 if i < 4 else .6), f"{v:.1f}%", fontproperties=F(6.4), color=RED, ha="left" if i < 4 else "right")
    a2.set_ylabel("累计覆盖效益 / 无随机灾害情景（%）", fontproperties=F(7.2), color=RED); a2.spines["top"].set_visible(False); a2.tick_params(labelsize=7)
    title(ax, "(b) 复算：M3 恢复结论对不可逆阈值的敏感性（6,000 路径）"); style(ax)
    fig.tight_layout(w_pad=1.4); fig.savefig(OUT/"fig4_checks.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------------------------------------------------------------- Fig 5 complexity
def fig5():
    sens = pd.read_csv(ROOT/"Results/v7/model1/sensitivity.csv"); s3 = sens[sens.irrigation_mm_yr == 300]
    base = float(s3[(s3.parameter == "wind_speed_scale") & (s3.value == 1)].V_pct.iloc[0])
    items = [("蒸腾系数 c（0.7–1.2）", "c", .7, 1.2), ("灌溉有效率 η_w（0.65–0.85）", "eta_w", .65, .85), ("降雨有效率 α_P（0–1）", "rain_fraction", 0, 1),
             ("风速缩放（0.8–1.2）", "wind_speed_scale", .8, 1.2), ("V_full（64.85–69.40）", "v_full_pct", 64.85, 69.4),
             ("根区容量 C（30–150 mm）", "capacity_mm", 30, 150), ("无胁迫比例 p（0.3–0.7）", "depletion_fraction", .3, .7)]
    ann = pd.read_csv(ROOT/"Results/v7/model2/annual.csv"); mon = pd.read_csv(ROOT/"Results/v7/model2/monthly.csv"); cfg = json.load(open(ROOT/"Data/v7/m2_inputs/scenario.json"))
    fig, axs = plt.subplots(1, 2, figsize=(10.8, 3.5), gridspec_kw={"width_ratios": [1, 1.1]})
    ax = axs[0]; yy = np.arange(len(items))[::-1]
    for y, (lab, p, lo, hi) in zip(yy, items):
        q = s3[s3.parameter == p].set_index("value").V_pct; d = sorted([q[lo]-base, q[hi]-base])
        if max(abs(d[0]), abs(d[1])) < 1e-4:
            ax.plot(0, y, "o", color=RED, ms=4); ax.text(.12, y, "变化 < 1e-6 pp（仅蓄水 M 改变）", va="center", fontproperties=F(6.5), color=RED)
        else:
            ax.barh(y, d[0], color=BLUE, height=.55, alpha=.85); ax.barh(y, d[1], color=GRN, height=.55, alpha=.85)
            ax.text(d[0]-.08, y, f"{d[0]:+.2f}", va="center", ha="right", fontproperties=F(6.3)); ax.text(d[1]+.08, y, f"{d[1]:+.2f}", va="center", fontproperties=F(6.3))
    ax.set_yticks(yy); ax.set_yticklabels([z[0] for z in items], fontproperties=F(6.8)); ax.axvline(0, color=NAVY, lw=.8); ax.set_xlim(-2.6, 4.6)
    ax.set_xlabel("长期平衡覆盖度变化（百分点），灌溉 300 mm/yr，基准 17.94%", fontproperties=F(7.2))
    title(ax, "(a) M1：平衡覆盖度只取决于供需比"); style(ax)
    ax = axs[1]; may = mon[mon.month == 5]
    rows = [("年度预算（第 1–4 年峰值）", ann.gross_spending_cny.max()/cfg["annual_budget_cny"]*100, RED), ("光伏装机上限", ann.pv_installed_kw.max()/cfg["pv_capacity_cap_kw"]*100, RED),
            ("5 月月上限（第 8–15 年）", (may.gross_water_m3/may.cap_m3).max()*100, RED), ("15 年总预算", ann.gross_spending_cny.sum()/cfg["total_budget_cny"]*100, AMB),
            ("年度供水上限", ann.water_m3.max()/cfg["annual_water_cap_m3"]*100, BLUE), ("劳力（第 2 年峰值）", ann.labor_person_days.max()/cfg["annual_labor_cap_person_days"]*100, GRY),
            ("土地上限", ann.land_ha.max()/cfg["land_cap_ha"]*100, GRY), ("劳力（第 5–15 年）", ann.loc[ann.year >= 5, "labor_person_days"].mean()/cfg["annual_labor_cap_person_days"]*100, GRY),
            ("光伏清洗水 / 总用水（第 8 年）", 9500*.02/ann.loc[ann.year == 8, "water_m3"].iloc[0]*100, GRY)]
    yy = np.arange(len(rows))[::-1]
    for y, (lab, v, c) in zip(yy, rows):
        ax.barh(y, max(v, .6), color=c, height=.6, alpha=.88); ax.text(max(v, .6)+1.5, y, f"{v:.3f}%" if v < 1 else f"{v:.1f}%", va="center", fontproperties=F(6.6))
    ax.set_yticks(yy); ax.set_yticklabels([r[0] for r in rows], fontproperties=F(6.8)); ax.set_xlim(0, 118)
    ax.set_xlabel("基准方案中的占用率（%）；劳力上限减半时最优解不变", fontproperties=F(7.2))
    title(ax, "(b) M2：约束占用率"); style(ax)
    fig.tight_layout(w_pad=1.4); fig.savefig(OUT/"fig5_complexity.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ---------------------------------------------------------------- Fig 6 scenario-parameter overview
def fig6():
    inv = pd.read_csv(VER/"parameter_inventory.csv"); sw = pd.read_csv(VER/"m2_tariff_sweep.csv"); oat = pd.read_csv(VER/"m3_oat_ranking.csv")
    fig, axs = plt.subplots(1, 3, figsize=(11.4, 3.6), gridspec_kw={"width_ratios": [.75, 1, 1.2]})
    ax = axs[0]; models = ["M1", "M2", "M3"]; x = np.arange(3); bottom = np.zeros(3)
    for t, col, lab in (("A", GRN, "A 数据拟合"), ("B", BLUE, "B 外部迁移"), ("C", AMB, "C 情景设定"), ("D", GRY, "D 数值设置")):
        v = np.array([((inv.model == m) & (inv.tier == t)).sum() for m in models]); ax.bar(x, v, .55, bottom=bottom, color=col, label=lab, alpha=.9)
        for i in range(3):
            if v[i]: ax.text(i, bottom[i]+v[i]/2, str(v[i]), ha="center", va="center", color="white", fontproperties=F(7, "bold"))
        bottom += v
    for i, m in enumerate(models):
        g = inv[inv.model == m]; ax.text(i, bottom[i]+.5, f"高 {(g.level=='高').sum()} · 未测 {(g.level=='未测').sum()}", ha="center", fontproperties=F(6.3), color=RED)
    ax.set_xticks(x); ax.set_xticklabels(models, fontproperties=F(7.5)); ax.set_ylim(0, 34); ax.set_ylabel("参数个数", fontproperties=F(7.5))
    ax.legend(prop=F(6.5), frameon=False, loc="upper right", ncol=2); title(ax, "(a) 49 个参数的证据来源"); style(ax)
    ax = axs[1]; ax.axvspan(.253, .293, color=AMBB, zorder=0); ax.text(.273, 10.6, "独立盈亏平衡电价\n0.253–0.293（第 1–4 年建设）", ha="center", fontproperties=F(6.2), color=AMB)
    ax.step(sw.p_e, sw.PV_kW/1000, where="mid", color=BLUE, lw=1.4); ax.plot(sw.p_e, sw.PV_kW/1000, "o", color=BLUE, ms=3)
    ax.axvline(.30, color=GRY, ls="--", lw=.8); ax.text(.302, 1, "基准 0.30", fontproperties=F(6.3), color=GRY)
    ax.set_ylim(0, 12); ax.set_xlabel("上网电价 p_e（元/kWh）", fontproperties=F(7.5)); ax.set_ylabel("最优光伏容量（MW）", fontproperties=F(7.5), color=BLUE)
    a2 = ax.twinx(); a2.plot(sw.p_e, sw.NPC_M, color=RED, lw=1.2, marker="s", ms=2.5); a2.set_ylim(0, 32); a2.set_ylabel("净现值成本（M 元）", fontproperties=F(7.2), color=RED)
    a2.spines["top"].set_visible(False); a2.tick_params(labelsize=7)
    title(ax, "(b) 光伏决策的电价临界值（固定生态目标）"); style(ax)
    ax = axs[2]; base = 7.13; o = oat.iloc[::-1].reset_index(drop=True); yy = np.arange(len(o))
    for y, r in o.iterrows():
        vals = [r.rmst_a] + ([r.rmst_b] if not pd.isna(r.rmst_b) else [])
        lo, hi = min(vals+[base]), max(vals+[base]); ax.plot([lo, hi], [y, y], color=NAVY if r.span >= 5 else (AMB if r.span >= 1 else GRY), lw=5, solid_capstyle="butt", alpha=.85)
        ax.text(hi+.4, y, " / ".join(f"{v:.1f}" for v in vals), va="center", ha="left", fontproperties=F(6.2))
    ax.axvline(base, color=RED, lw=.8); ax.text(base+.3, -.75, "基准 7.13", fontproperties=F(6.3), color=RED)
    ax.set_yticks(yy); ax.set_yticklabels(o["item"], fontproperties=F(6.4)); ax.set_xlim(0, 27); ax.set_ylim(-1, len(o)-.4)
    ax.set_xlabel("项目 RMST(50)（年），单参数变动", fontproperties=F(7.2)); title(ax, "(c) M3 结果对各参数的敏感性排序"); style(ax)
    fig.tight_layout(w_pad=1.2); fig.savefig(OUT/"fig6_scenario_params.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, fig6): f()
    print("written:", sorted(p.name for p in OUT.glob("*.png")))
