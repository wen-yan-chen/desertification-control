function fig_m2_plan()
%FIG_M2_PLAN One metric per axis, with the same line style as M1.
S = paper_style(); c = S.c;
a = sortrows(readtable(fullfile(S.res2,'annual.csv')),'year');
m = readtable(fullfile(S.res2,'monthly.csv'));
r = jsondecode(fileread(fullfile(S.res2,'model2_results.json')));
cfg = r.config; y = a.year;
may = sortrows(m(m.month==5,:),'year');
assert(isequal(may.year,y),'Expected one May record per project year.');
fig = new_figure(S.textW,8.0);
tl = tiledlayout(fig,2,3,'TileSpacing','compact','Padding','compact');
axs = gobjects(1,6);
for j = 1:6, axs(j) = nexttile(tl); end
series = [a.eco_area_ha, a.pv_operating_kw/1000, a.labor_person_days, ...
    100*a.water_m3/cfg.annual_water_cap_m3, a.gross_spending_cny/1e6, 100*a.om_fund_share];
titles = {'(a) Planted area (ha)','(b) Operating PV (MW)','(c) Labour (person-days)', ...
    '(d) Water use (% of cap)','(e) Spending (million CNY)','(f) O&M share (%)'};
col = [c.veg; c.pvDark; c.sand; c.water; c.plum; c.plum];
top = [360 11.5 6800 116 14.5 120];
fmt = {'%.0f','%.1f','%.0f','%.0f%%','%.2f','%.0f%%'};
for j = 1:6
    ax = axs(j); style_axes(ax,S,'y'); z = series(:,j);
    xlim(ax,[0.6 y(end)+4]); xticks(ax,[1 5 10 15]); ylim(ax,[0 top(j)]);
    if j>3, xlabel(ax,'Project year'); end
    panel_title(ax,titles{j},S);
    if j==4
        yline(ax,100,'--','Color',c.limit,'LineWidth',0.9);
        q = 100*may.gross_water_m3./may.cap_m3;
        trajectory(ax,y,q,c.teal,'LineStyle',':','LineWidth',1.6);
        tag(ax,y(end)+0.4,q(end),sprintf('%.0f%%',q(end)),c.teal,S);
        tag(ax,9,q(end)-11,'May',c.teal,S);
        tag(ax,9,z(end)-12,'Annual',c.water,S);
    elseif j==5
        cap = cfg.annual_budget_cny/1e6;
        yline(ax,cap,'--','Color',c.limit,'LineWidth',0.9);
        tag(ax,11,cap+1,sprintf('Cap %g',cap),c.limit,S);
    end
    trajectory(ax,y,z,col(j,:));
    if j==3 || j==5
        [peak,k] = max(z);
        plot(ax,y(k),peak,'o','MarkerSize',3.8,'MarkerFaceColor','w','Color',col(j,:));
        tag(ax,y(k)+0.55,peak+0.085*top(j),sprintf(fmt{j},peak),col(j,:),S);
    else
        tag(ax,y(end)+0.4,z(end),sprintf(fmt{j},z(end)),col(j,:),S);
    end
    frame_axes(ax,S);
end
save_fig(fig,'m2_plan',S);
end

function tag(ax,x,y,lab,col,S)
text(ax,x,y,lab,'Color',col,'FontName',S.font,'FontSize',S.fs.note,'FontWeight','bold');
end
