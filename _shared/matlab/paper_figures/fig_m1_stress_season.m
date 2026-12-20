function fig_m1_stress_season()
%FIG_M1_STRESS_SEASON Show the two thresholds and their seasonal effect.
S = paper_style(); c = S.c;
r = jsondecode(fileread(fullfile(S.res,'model1_results.json')));
water = r.adopted_parameters.water;
C = water.capacity_mm; thr = (1-water.depletion_fraction)*C;
clim = readtable(fullfile(S.res,'section_forcing_climatology.csv'));
fig = new_figure(S.textW,5.2);
tl = tiledlayout(fig,1,3,'TileSpacing','compact','Padding','compact');
a = [nexttile(tl) nexttile(tl) nexttile(tl)];
for ax = a, style_axes(ax,S,'y'); end
ax = a(1);
trajectory(ax,[0 thr C],[0 1 1],c.water);
threshold(ax,thr,sprintf('%g mm',thr),S);
xlim(ax,[0 C]); xticks(ax,[0 thr C]); ylim(ax,[0 1.28]); yticks(ax,0:0.5:1);
xlabel(ax,'Root-zone water (mm)'); panel_title(ax,'(a) Water stress factor',S);
ax = a(2);
trajectory(ax,[-10 5 25 32],[0 0 1 1],c.veg);
for t = [5 25], threshold(ax,t,sprintf('%g °C',t),S); end
xlim(ax,[-10 32]); xticks(ax,[-10 0 10 20 30]); ylim(ax,[0 1.28]); yticks(ax,0:0.5:1);
xlabel(ax,'Temperature (°C)'); panel_title(ax,'(b) Seasonal factor',S);
ax = a(3);
b = bar(ax,clim.month,[clim.ET0_mm clim.ET0g_mm],0.92,'EdgeColor','none');
b(1).FaceColor = c.grey; b(2).FaceColor = c.water;
xlim(ax,[0.4 12.6]); xticks(ax,[1 4 7 10]); xticklabels(ax,{'Jan','Apr','Jul','Oct'});
ylim(ax,[0 355]); yticks(ax,0:100:300);
lg = legend(ax,b,{'Reference ET_0','Seasonal demand'},'Location','northwest', ...
    'FontName',S.font,'FontSize',S.fs.note,'Box','off');
lg.ItemTokenSize = [9 6];
xlabel(ax,'Month'); panel_title(ax,'(c) Monthly demand (mm)',S);
for ax = a, frame_axes(ax,S); end
save_fig(fig,'m1_stress_season',S);
end

function threshold(ax,x,lab,S)
plot(ax,[x x],[0 1.04],'--','Color',S.c.limit,'LineWidth',0.9);
text(ax,x,1.15,lab,'FontName',S.font,'FontSize',S.fs.note,'Color',S.c.limit, ...
    'HorizontalAlignment','center');
end
