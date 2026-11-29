import Foundation
import PDFKit
import AppKit
import CoreText

struct Target { let page1Based: Int; let severity: String; let tag: String; let shortLabel: String; let query: String; let comment: String }
struct Mark { let page: Int; let bounds: CGRect; let quads: [NSValue]; let badge: CGRect; let item: Target }

let root = "/Users/zhangjiarui/Documents/GitHub/desertification-control"
let inputPath = "\(root)/Paper/B13478王一鸣_章嘉睿_张瑞淇.pdf"
let outputPath = "\(root)/Reports/B13478王一鸣_章嘉睿_张瑞淇_高亮批注副本.pdf"
let tmpPath = NSTemporaryDirectory() + "b13478_base.pdf"

let targets: [Target] = [
    Target(page1Based: 2, severity: "S", tag: "[S1]", shortLabel: "[S1]", query: "binding bottleneck", comment: "【一级 · S1 情景依赖】“5 月占月上限 95%”在基准情景下成立，但由两项设定共同决定：灌溉按 ET0g 比例分配到各月，以及 12 个月上限曲线（Data/v7/m2_inputs/scenario.json）。第 8 年 4、5、6 月占用率为 88.7%、94.9%、87.3%，需求/上限比 4 月 10.1、5 月 10.8。\n建议：表述为“在所设月上限下，春末（4–6 月）供水最紧，5 月最高”，并在附录列出 12 个月上限。"),
    Target(page1Based: 2, severity: "M", tag: "[M3]", shortLabel: "[M3]", query: "discretised Markov", comment: "【二级 · M3 定位】平稳马尔可夫链只适用于“平稳气候、单批次、越线即吸收”的特例，与蒙特卡洛共用 batch_year 与配水函数，属数值方法核验而非独立验证。最细网格 9/9 落入 MC 95% 区间，最大差 1.05 pp。\n建议：摘要不再强调，关键词中移除；细节移入附录。"),
    Target(page1Based: 2, severity: "S", tag: "[S1]", shortLabel: "[S1]", query: "hits the warning threshold in 7.1", comment: "【一级 · S1/S3 单点值】7.1 年为基准灾害参数下的项目 RMST(50)。在 3×3 风暴频率×损失网格上为 2.8–41.8 年，预警阈值 0.2K/0.4K 时为 17.1/4.4 年（论文结果节已报告部分范围）。“恢复 99 ha、保留 65.5%”还依赖无不可逆损失的假设：阈值 5% 时为 49.1 ha、51.6%。\n建议：摘要给出区间与前提条件。"),
    Target(page1Based: 5, severity: "R", tag: "[R3]", shortLabel: "[R3]", query: "difference inner the green belt", comment: "【三级 · R3 文字】语法错误（inner / effect / model establishing）。可改为：“Within-belt spatial heterogeneity is neglected at the section scale.”"),
    Target(page1Based: 5, severity: "M", tag: "[M2]", shortLabel: "[M2]", query: "washing is supplied first", comment: "【二级 · M2 可忽略项】9.5 MW 光伏的清洗水为 190 m³/年，占第 8 年总用水的 0.018%；即使放大 10 倍仍低于 0.2%。“短缺时优先供应清洗水”对结果没有实质影响。\n建议：删去该规则与参数，或注明其量级可忽略。"),
    Target(page1Based: 7, severity: "R", tag: "[R2]", shortLabel: "[R2]", query: "Notations", comment: "【三级 · R2 符号重用】符号表与正文中有 11 组符号重用：R_t（光伏收入 / 风暴留存率）、Q（日溢流 / 取水量）、D（日需水 / 毛支出 / 干旱状态）、N（净现值 / 风暴次数）、γ（Eq.6 干湿表常数 / Eq.12 旱年乘子）、T（气温 / 规划期）、V_0（新植 2% / M3 继承批次 17.1%）、j（日 / 批次）、s（站点 / 建植年）、p（无胁迫比例 / 方案序号）、α_P / α_p（降雨有效率 / 光伏占地）。\n建议：统一重命名，对照表见检查报告 R2。"),
    Target(page1Based: 8, severity: "M", tag: "[M1]", shortLabel: "[M1]", query: "an annual average would smooth", comment: "【二级 · M1 日步长】此处称日步长用于保留降水脉冲与干旱期。代码 v7_m1_water.py（第 4–5、55–72 行）的输入为 12 个月多年平均气候态，月降雨、灌溉与需水按天数均分，日内没有脉冲，因此该理由在当前输入下未实现。平衡覆盖度存在闭式解 V* = rS/(d·a + rS/K)，S = α_P P + η_w I，a = 2c·ET0g/V_full，与数值解一致（300 mm: 17.9351%）。\n建议：改述日步长的作用，或改为月步长；用闭式解说明平衡状态。"),
    Target(page1Based: 10, severity: "R", tag: "[R3]", shortLabel: "[R3]", query: "until Vt reaches half of the full-cover value Vfull", comment: "【三级 · R3 一致性】(1) Eq.(4) 以入流前的 M_j 定义 K_s，而 Algorithm 1 与代码（第 65–69 行）使用入流并扣除溢流后的蓄水；建议定义 M̃_j = min(C, M_j + α_P P_j + η_w I_j) 统一使用。(2) 系数 2 无出处；且 min(1, 2V/V_full) 在全部情景中从未触发（最大覆盖 30.6% 对应 0.919），实际起作用的是斜率 2c/V_full，c 与 V_full 不可分辨（V_full = 69.4 等价于 c = 0.9595）。\n建议：写成线性需水并合并 c 与 V_full。"),
    Target(page1Based: 10, severity: "R", tag: "[R1]", shortLabel: "[R1]", query: "follows FAO-56 Penman", comment: "【三级 · R1 表达】Eq.(6) 在模型中仅用于计算风速缩放下的 ET0 比值（模型强迫使用数据源 ET0），其中 R_n、G、e_s、e_a 在正文其他处不再出现，γ 与 Eq.(12) 重名。\n建议：完整公式移入附录，正文给出结论（风速 +20% → 生长季 ET0 +7.7%）。"),
    Target(page1Based: 11, severity: "S", tag: "[S2]", shortLabel: "[S2]", query: "we estimate them by ordinary least squares", comment: "【一级 · S2 可辨识性】训练样本 x = V/K 位于 0.619–0.901，回归变量 x(1−x) 与 x 的相关系数 0.99（ZᵀZ 条件数 375.2）。整群自助：corr(r,d) = 0.98；r 区间 0.335–1.168，其中 13.7% 的样本 r > 1，超出 vegetation_step 定义域；平衡点 1−d/r 区间 0.729–0.834，相对稳定。\n影响（本次复算）：固定生态目标 1,258 ha·yr 时，M2 净现值在 18.0 M（剔除 YT）至 47.1 M（r−d 2.5% 分位）之间，论文未做此传递。\n建议：将 (r,d) 不确定性传递到 M2/M3，或改用 x* 与 r−d 参数化。"),
    Target(page1Based: 12, severity: "R", tag: "[R3]", shortLabel: "[R3]", query: "Parameter values for Model 1", comment: "【三级 · R3 引用】η_w 与 α_P 的数值后附 FAO-56 引用，易被理解为数值取自 FAO-56；代码注释（v7_m1_water.py 第 6 行）说明 FAO-56 只提供结构。\n建议：标注为“假设；结构参照 FAO-56”，并将这些参数纳入情景参数分档表。"),
    Target(page1Based: 13, severity: "S", tag: "[S2]", shortLabel: "[S2]", query: "does not beat persistence overall", comment: "【一级 · S2 回算能力】测试集 n = 21：RMSE 0.0635，沿用上年值 0.0536；平均偏差 −0.040，YT 为正、其余 6 站为负。原因：测试期平均年变化 +0.027（训练期 −0.005），且 76% 的测试点高于模型平衡点 0.804K，均值回复使预测偏低；改变 K 的系数不改变 RMSE。\n复核：按训练集交叉验证选正则参数，加入目标年气象距平与滚动 K 后 RMSE 0.0547，与沿用上年值差 +0.0011（95% 区间 −0.0066～+0.0079），不显著。\n建议：保留“适用于比较方案”的定位，把验证改为平衡水平、多年自由运行与 CON4 空间诊断（迁移 R² = 0.318）。"),
    Target(page1Based: 15, severity: "M", tag: "[M1]", shortLabel: "[M1]", query: "storage capacity", comment: "【二级 · M1 冗余参数】此处已说明 C 与 p 不改变长期覆盖度（差异 < 1e-6 pp）。它们只影响过渡期：在 M2 中 C = 37.5 / 150 mm 使净现值 +1.7% / −0.8%。\n建议：在正文说明这一点，并用闭式解解释原因（无溢流时年蒸腾等于年有效入流）。"),
    Target(page1Based: 15, severity: "S", tag: "[S4]", shortLabel: "[S4]", query: "raises it to 18.8%", comment: "【一级 · S4 题目覆盖】风速 ±20% 使 300 mm 下平衡覆盖变化约 −0.7 / +0.8 个百分点。这是“风只经 ET0 起作用”这一机制选择的结果，不是风沙影响小的证据。删除风损项有检验依据（18 项中 1 项 p < 0.05），但 M1 中“植被—水分—风沙”只有单向通道，暴露指数 S 不反馈到 V 或 M。\n建议：明确 M1/M3 的机制分工；如需展示耦合，加入情景化风损项作敏感性。"),
    Target(page1Based: 17, severity: "R", tag: "[R1]", shortLabel: "[R1]", query: "defines the 15-year ecological benefit", comment: "【三级 · R1 表达】Eq.(9) 的三重下标求和描述的是已预先模拟的方案曲线，优化中不再调用 𝒲。可记为 H = Σ_k e_k n_k，其中 e_k = Δ_A Σ_t V_k(t − s_k)/K 为每个地块的预计算得分，并用小表列出典型方案的 e_k。"),
    Target(page1Based: 18, severity: "S", tag: "[S1]", shortLabel: "[S1]", query: "Baseline resource constraints for the 15-year plan", comment: "【一级 · S1 缺少取值】表中月上限只给出范围（30,000–240,000 m³），12 个月的具体值（5、6、9、12、18、22、24、22、15、9、5、3 万 m³）未列出；“5 月瓶颈”直接取决于这组设定。另：劳力上限减半时最优解不变（常态占用 8.3%），土地占用 26.6%，二者为非紧约束；Q_t、Q_{t,m}、L_t 未给出与决策变量的显式关系。\n建议：附录列出月上限；注明非紧约束；补写 Q_t 与 L_t 的表达式。"),
    Target(page1Based: 19, severity: "S", tag: "[S1]", shortLabel: "[S1]", query: "Model 2 scenario parameters and sensitivity ranges", comment: "【一级 · S1 证据等级】表中仅 c_b（县试验田报道，迁移使用）与 d_p（文献）有外部依据，其余为情景设定，且未分档呈现。光伏决策对电价与造价呈开关式响应：电价 0.15 或造价 3,750 时为 0 MW（+9.8%），电价 0.40 时净现值 −43.7%。代码已计算独立盈亏平衡电价（pv_screening.csv）：第 1–4 年建设为 0.253–0.293，第 5 年 0.312；电价扫描显示光伏在 0.25–0.275 之间由 0 转为建设。表中未变动的参数同样重要（本次补算）：贴现率 8% 或规划期 10 年时光伏为 0，水价 2.0 元/m³ 时净现值 +31.9%。\n建议：按检查报告“情景参数分类与参数分布表”补充参数分布表，并以盈亏平衡电价作为光伏决策条件写入正文。"),
    Target(page1Based: 19, severity: "S", tag: "[S1]", shortLabel: "[S1]", query: "demand hits 95% of its monthly cap", comment: "【一级 · S1 情景依赖】见第 2 页批注：5 月最紧来自“ET0g 比例分配”与所设月上限的相对形状（需求/上限比 4 月 10.1、5 月 10.8）。\n建议：作为条件结论表述。"),
    Target(page1Based: 20, severity: "M", tag: "[M2]", shortLabel: "[M2]", query: "natural knee", comment: "【二级 · M2 口径与稳健性】正文称光伏收入“交叉补贴”，而预算约束按毛支出计、不允许收入回流，口径不一致。本次复算允许光伏收入抵减预算：60% 目标成本 25.35→25.35/25.17 M，80% 目标 40.52→40.52/40.36 M，100% 目标 64.42→约 64.0 M；80% 目标下起作用的是 5 月月上限与第 1 年新增面积上限。因此 60% 附近的拐点不是预算口径造成的，可作为稳健性证据写入。另：第 5 年起建设的光伏在 15 年内独立净现值为负，这解释了光伏只在第 1–4 年建设（无残值，光伏偏保守）。"),
    Target(page1Based: 21, severity: "R", tag: "[R1]", shortLabel: "[R1]", query: "remove a random share of cover", comment: "【三级 · R1 表达】Eq.(12) 可分两步叙述：(1) 旱年风暴率乘 1.5；(2) 当年发生 N_t 次，每次保留 1 − U，N_t = 0 时留存率为 1。另外 γ 与 Eq.(6) 重名，R_t 与 M2 的光伏收入重名，N_t 与 M2 的净现值 N 重名。"),
    Target(page1Based: 21, severity: "S", tag: "[S1]", shortLabel: "[S1]", query: "Baseline storm rate is", comment: "【一级 · S1 缺参数表】M3 约 14 个参数（λ0、损失上下限、干旱概率与增量、4 个干旱乘子、3 个趋势、阈值 ρ 与面积判据）仅在正文叙述，均为未标定的情景设定（仓库 m3_inputs/README.md 已说明）。\n建议：补参数表，并以“温和 / 基准 / 极端”三档呈现主要结果（RMST 41.8 / 7.1 / 2.8 年）。"),
    Target(page1Based: 21, severity: "M", tag: "[M3]", shortLabel: "[M3]", query: "An independent stationary Markov calculation", comment: "【二级 · M3 定位】“independent”指数值方法独立；该链与 MC 共用同一 M1 映射与配水函数，且只适用于平稳、单批次、越线即吸收的特例，不能计算恢复与项目级结果。最细网格 9/9 落入 MC 95% 区间，最大差 1.05 pp。\n建议：改述为“数值一致性核验”，细节移入附录。"),
    Target(page1Based: 21, severity: "S", tag: "[S3]", shortLabel: "[S3]", query: "about 99 ha has recovered", comment: "【一级 · S3 结构假设】模型不含不可逆损失阈值或补植，任何 V > 0 在供水下都会恢复。本次复算（6,000 路径、同一随机种子）：阈值 1% / 2% / 3% / 5% 时恢复面积 99.0 / 96.7 / 88.1 / 49.1 ha，累计效益比例 65.4% / 64.9% / 62.9% / 51.6%。此外，d 由含灾害年份的数据拟合，与风暴项可能部分重叠，现有数据无法量化。\n建议：增加阈值情景，并注明 99 ha 与 65.5% 的前提。"),
    Target(page1Based: 22, severity: "S", tag: "[S1]", shortLabel: "[S1]", query: "ranges from 41.8 yr for rare", comment: "【一级 · S1 已有证据】此处结果显示 RMST 随风暴参数在 2.8–41.8 年间变化，说明基准值 7.1 年对未标定参数敏感。\n建议：在摘要与政策信中同样给出该区间，而不是只报基准值。"),
    Target(page1Based: 24, severity: "R", tag: "[R3]", shortLabel: "[R3]", query: "monthly delivery capacity", comment: "【三级 · R3 前提条件】政策信整体采用条件式表述（如 “conditional on reliable water deliveries…”、“If PV fails to break even…”），但此句与后文 65.5% 以确定值给出。\n建议：补充“在所设月供水上限下”等前提。")
]


func hl(_ s: String) -> NSColor { s == "S" ? NSColor(calibratedRed: 0.96, green: 0.30, blue: 0.28, alpha: 0.36) : s == "M" ? NSColor(calibratedRed: 0.98, green: 0.76, blue: 0.14, alpha: 0.42) : NSColor(calibratedRed: 0.26, green: 0.64, blue: 0.96, alpha: 0.34) }
func dark(_ s: String) -> NSColor { s == "S" ? NSColor(calibratedRed: 0.69, green: 0.23, blue: 0.18, alpha: 1) : s == "M" ? NSColor(calibratedRed: 0.73, green: 0.47, blue: 0.05, alpha: 1) : NSColor(calibratedRed: 0.13, green: 0.38, blue: 0.55, alpha: 1) }
func level(_ s: String) -> String { s == "S" ? "一级" : s == "M" ? "二级" : "三级" }

// Phase 1: locate every target on the original document
guard let src = PDFDocument(url: URL(fileURLWithPath: inputPath)) else { fatalError("open failed") }
var marks: [Mark] = []; var used: [Int: [CGFloat]] = [:]
for t in targets {
    let pi = t.page1Based - 1
    guard let page = src.page(at: pi), let sel = src.findString(t.query, withOptions: [.caseInsensitive]).first(where: { $0.pages.contains { src.index(for: $0) == pi } }) else { print("MISS \(t.tag) p.\(t.page1Based) '\(t.query)'"); continue }
    let u = sel.bounds(for: page); var quads: [NSValue] = []
    for ls in sel.selectionsByLine() {
        let r = ls.bounds(for: page); if r.width < 1 { continue }
        quads += [NSPoint(x: r.minX-u.minX, y: r.maxY-u.minY), NSPoint(x: r.maxX-u.minX, y: r.maxY-u.minY), NSPoint(x: r.minX-u.minX, y: r.minY-u.minY), NSPoint(x: r.maxX-u.minX, y: r.minY-u.minY)].map { NSValue(point: $0) }
    }
    let pb = page.bounds(for: .mediaBox)
    var y = min(max(u.midY - 6, 30), pb.height - 60)
    for _ in 0..<20 where !(used[pi] ?? []).allSatisfy({ abs($0 - y) >= 15 }) { y -= 15 }
    used[pi, default: []].append(y)
    marks.append(Mark(page: pi, bounds: u, quads: quads, badge: CGRect(x: pb.width - 44, y: y, width: 34, height: 12), item: t))
}
print("located \(marks.count)/\(targets.count)")

// Phase 2: redraw pages with Core Graphics and paint margin tags + legend into page content
func drawText(_ ctx: CGContext, _ s: String, _ r: CGRect, _ size: CGFloat, _ color: NSColor, center: Bool) {
    let font = CTFontCreateWithName("Helvetica-Bold" as CFString, size, nil)
    let para = NSMutableParagraphStyle(); para.alignment = center ? .center : .left
    let a = NSAttributedString(string: s, attributes: [.font: font, .foregroundColor: color.cgColor, .paragraphStyle: para])
    let fs = CTFramesetterCreateWithAttributedString(a); let path = CGPath(rect: r, transform: nil)
    CTFrameDraw(CTFramesetterCreateFrame(fs, CFRange(location: 0, length: 0), path, nil), ctx)
}
guard let cg = CGPDFDocument(URL(fileURLWithPath: inputPath) as CFURL) else { fatalError() }
var box = CGRect.zero
guard let ctx = CGContext(URL(fileURLWithPath: tmpPath) as CFURL, mediaBox: &box, nil) else { fatalError() }
for i in 1...cg.numberOfPages {
    let p = cg.page(at: i)!; var mb = p.getBoxRect(.mediaBox)
    let info = [kCGPDFContextMediaBox as String: Data(bytes: &mb, count: MemoryLayout<CGRect>.size)] as CFDictionary
    ctx.beginPDFPage(info); ctx.drawPDFPage(p)
    for m in marks where m.page == i - 1 {
        ctx.setFillColor(dark(m.item.severity).cgColor)
        ctx.addPath(CGPath(roundedRect: m.badge, cornerWidth: 2.5, cornerHeight: 2.5, transform: nil)); ctx.fillPath()
        drawText(ctx, m.item.tag, m.badge.offsetBy(dx: 0, dy: -2.2), 7, .white, center: true)
    }
    if i == 2 {
        let r = CGRect(x: mb.width - 262, y: mb.height - 50, width: 248, height: 38)
        ctx.setFillColor(NSColor(calibratedWhite: 0.97, alpha: 1).cgColor); ctx.setStrokeColor(NSColor(calibratedWhite: 0.6, alpha: 1).cgColor); ctx.setLineWidth(0.6)
        ctx.addPath(CGPath(roundedRect: r, cornerWidth: 3, cornerHeight: 3, transform: nil)); ctx.drawPath(using: .fillStroke)
        drawText(ctx, "Review legend\nRED [S] level 1: robustness of conclusions / task coverage\nAMBER [M] level 2: unnecessary complexity   BLUE [R] level 3: presentation\nClick a highlight or note icon to read the full comment (Chinese).", r.insetBy(dx: 5, dy: 3), 5.6, NSColor(calibratedRed: 0.11, green: 0.16, blue: 0.29, alpha: 1), center: false)
    }
    ctx.endPDFPage()
}
ctx.closePDF()

// Phase 3: add highlight and note annotations (no FreeText) and write
guard let doc = PDFDocument(url: URL(fileURLWithPath: tmpPath)) else { fatalError() }
for m in marks {
    let page = doc.page(at: m.page)!
    let text = "\(m.item.tag)（\(level(m.item.severity))）\n\(m.item.comment)"
    let h = PDFAnnotation(bounds: m.bounds, forType: .highlight, withProperties: nil)
    h.color = hl(m.item.severity); h.quadrilateralPoints = m.quads; h.contents = text; h.userName = "Review"; page.addAnnotation(h)
    let n = PDFAnnotation(bounds: CGRect(x: m.badge.minX - 14, y: m.badge.minY, width: 12, height: 12), forType: .text, withProperties: nil)
    n.iconType = .comment; n.color = dark(m.item.severity); n.contents = text; n.userName = "Review"; page.addAnnotation(n)
}
guard doc.write(toFile: outputPath) else { fatalError("write failed") }
try? FileManager.default.removeItem(atPath: tmpPath)
print("WROTE \(outputPath)")
