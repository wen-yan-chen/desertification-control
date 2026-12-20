function fig_m1_coupling()
%FIG_M1_COUPLING One change in supply, two responses on the same time scale.
S = paper_style(); c = S.c;
a = readtable(fullfile(S.res,'scenario_annual.csv'),'TextType','string');
base = sortrows(a(a.scenario=="I600",:),'calendar_year');
stop = sortrows(a(a.scenario=="stop_after_10",:),'calendar_year');
x = base.calendar_year;
assert(isequal(x,stop.calendar_year),'Scenario years must match.');
k = find(stop.irrigation_mm_yr ~= base.irrigation_mm_yr,1);
assert(~isempty(k) && k>1 && all(stop.irrigation_mm_yr(k:end)==0), ...
    'Expected a common initial period followed by a cutoff.');
fig = new_figure(S.textW,5.5);
tl = tiledlayout(fig,1,2,'TileSpacing','compact','Padding','compact');
ax = [nexttile(tl) nexttile(tl)];
v = {100*[base.W stop.W], [base.V_end_pct stop.V_end_pct]};
head = {'(a) Annual demand met (%)','(b) Year-end cover (%)'};
col = [c.water; c.veg];
for j = 1:2
    a = ax(j); style_axes(a,S,'y'); z = v{j};
    xline(a,x(k)-0.5,':','Color',c.greyDark,'LineWidth',0.9);
    trajectory(a,x,z(:,1),col(j,:));
    trajectory(a,x(k-1:end),z(k-1:end,2),c.pvDark,'LineStyle','--');
    xlim(a,[x(1)-0.5 x(end)+5]); xticks(a,[x(1) x(k) x(end)-7 x(end)]);
    if j==1
        ylim(a,[0 108]); yticks(a,0:25:100);
    else
        ylim(a,[0 1.23*max(z,[],'all')]);
    end
    panel_title(a,head{j},S);
    lab = {sprintf('%g mm/yr',base.irrigation_mm_yr(end)),sprintf('Stop in %d',x(k))};
    colours = [col(j,:); c.pvDark];
    offset = [0.07 0.07; 0.07 0.31];
    for i = 1:2
        text(a,x(end)+0.55,z(end,i),sprintf('%.1f%%',z(end,i)), ...
            'FontName',S.font,'FontSize',S.fs.note,'Color',colours(i,:),'FontWeight','bold');
        text(a,x(end)-0.25,z(end,i)+offset(j,i)*max(z,[],'all'),lab{i}, ...
            'FontName',S.font,'FontSize',S.fs.label,'Color',colours(i,:), ...
            'HorizontalAlignment','right','VerticalAlignment','bottom');
    end
    plot(a,x(k),z(k,2),'o','Color',c.pvDark,'MarkerFaceColor','w','MarkerSize',3.6);
    if j==1
        tx = x(k)+0.9; ty = z(k,2)+6;
    else
        tx = x(k)-1.9; ty = z(k,2)-3.4;
    end
    text(a,tx,ty,sprintf('%.1f%%',z(k,2)),'FontName',S.font, ...
        'FontSize',S.fs.note,'FontWeight','bold','Color',c.pvDark,'BackgroundColor','w','Margin',0.5);
    frame_axes(a,S);
end
save_fig(fig,'m1_coupling',S);
end
