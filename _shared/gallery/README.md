# 图册

## 正文首选

以下图号对应原论文。每幅图下方提供可直接采用的英文短图注。图中数值来自本题基准设置或模拟结果，换题时按新数据调整。通用图型和配色演示使用合成数据。

### 图 2 · 模型之间传递什么

![从水分响应到建设计划和风险判断](workflow.png)

Each stand’s water and cover history informs planting decisions and subsequent risk tests.

### 图 3 · 地图与观测共用站号

![图 3 站网与覆盖](data_stations.jpg)

Growing-season cover by station, June–September 2015–2025 (mean ± 1 SD across years). Basemap © Esri World Imagery.

### 核心符号表

![贯穿论文的七个量](key_notation.png)

[表格源码](../tikz/key_notation.tex)中的表体可以直接复制到正文。局部下标和仅使用一次的参数在首次出现处定义。

### 图 5、6 合并 · 植被需水与根区储水

![根区剖面及日、年反馈](m1_water_cover.png)

Cover sets daily demand, and the share met over the year limits growth.

### 图 7 · 水分和温度阈值

![胁迫阈值与季节变化](m1_stress_season.png)

Water stress begins below 37.5 mm of storage. Seasonal demand reaches its full rate at 25 °C.

### 图 8 补充 · 停灌后的响应

![持续灌溉与停灌的模拟对照](m1_coupling.png)

In the first year without irrigation, plants meet 4.5% of demand while cover remains at 19.5%.

### 图 12 · 同年不同林龄

![各批次灌溉定额](m2_cohort_idea.png)

In year 4, the younger cohort C receives 100 mm, compared with 300 mm for A and B.

### 图 13 · 年度计划

![建设、用水与资金](m2_plan.png)

At the 60% ecological target, the plan uses 95% of the May water allowance and 70% of the annual allowance in year 8.

## 配色

![配色版面](palettes.png)

![色带](colormaps.png)

### `oasis`

![oasis](palettes/oasis.png)

### `economist`

![economist](palettes/economist.png)

### `nejm`

![nejm](palettes/nejm.png)

### `hiroshige`

![hiroshige](palettes/hiroshige.png)

### `nord`

![nord](palettes/nord.png)

### `sailboat`

![sailboat](palettes/sailboat.png)

### `tol_muted`

![tol_muted](palettes/tol_muted.png)

### `vangogh`

![vangogh](palettes/vangogh.png)

## 通用图型

每张图对应 `matlab/charts/` 里的一个函数，默认配色 `oasis`。

### 比较

#### 分组柱 · `grouped_bars`

![grouped_bars](charts/grouped_bars.png)

#### 堆叠构成条 · `stacked_bars`

![stacked_bars](charts/stacked_bars.png)

#### 瀑布图 · `waterfall_bars`

![waterfall_bars](charts/waterfall_bars.png)

#### 哑铃图 · `dumbbell_rows`

![dumbbell_rows](charts/dumbbell_rows.png)

#### 龙卷风图 · `tornado_bars`

![tornado_bars](charts/tornado_bars.png)

#### 基准对照 · `lollipop_rows`

![lollipop_rows](charts/lollipop_rows.png)

### 分布与不确定性

#### 区间校验 · `interval_rows`

![interval_rows](charts/interval_rows.png)

#### 雨云图 · `raincloud_rows`

![raincloud_rows](charts/raincloud_rows.png)

#### 山脊图 · `ridge_lines`

![ridge_lines](charts/ridge_lines.png)

#### 带区间的轨迹 · `band_lines`

![band_lines](charts/band_lines.png)

#### 热力图 · `heatmap_grid`

![heatmap_grid](charts/heatmap_grid.png)

#### 热力图（发散色带） · `heatmap_grid`

![heatmap_grid_div](charts/heatmap_grid_div.png)

### 结构与关系

#### 雷达图 · `radar_chart`

![radar_chart](charts/radar_chart.png)

#### 环形占比 · `donut_share`

![donut_share](charts/donut_share.png)

#### 桑基/冲积图 · `alluvial_flow`

![alluvial_flow](charts/alluvial_flow.png)

#### 网络图 · `network_graph`

![network_graph](charts/network_graph.png)

#### 排名变化 · `bump_ranks`

![bump_ranks](charts/bump_ranks.png)

#### 甘特图 · `gantt_rows`

![gantt_rows](charts/gantt_rows.png)

### 模型与优化

#### Pareto 前沿 · `pareto_scatter`

![pareto_scatter](charts/pareto_scatter.png)

#### 可行域 · `feasible_region`

![feasible_region](charts/feasible_region.png)

#### 盈亏平衡 · `break_even`

![break_even](charts/break_even.png)

#### 等高线 · `contour_field`

![contour_field](charts/contour_field.png)

#### 3D 曲面 · `surface3d`

![surface3d](charts/surface3d.png)

#### 相图 · `phase_portrait`

![phase_portrait](charts/phase_portrait.png)

### 时间与网格

#### 堆叠面积 · `stacked_area`

![stacked_area](charts/stacked_area.png)

#### 流图 · `stacked_area`

![stacked_area_stream](charts/stacked_area_stream.png)

#### 3D 柱 · `bars3d`

![bars3d](charts/bars3d.png)

## 其他论文示例与原版分图

### 图 1 管理因素

![图 1 管理因素](intro_factors.jpg)

### 图 4 模型 1 分层图

![图 4 模型 1 分层图](m1_layers.png)

### 图 5 双时钟

![图 5 双时钟](m1_two_clocks.png)

### 图 6 根区水桶

![图 6 根区水桶](m1_bucket.png)

### 图 8a 观测与预测

![图 8a 观测与预测](m1_cover_series.png)

### 图 8b 情景轨迹

![图 8b 情景轨迹](m1_scenarios.png)

### 图 9 长期状态

![图 9 长期状态](m1_water_curve.png)

### 图 10 敏感性

![图 10 敏感性](m1_sensitivity.png)

### 图 11 模型 2 分层图

![图 11 模型 2 分层图](m2_layers.png)

### 图 15 韧性与恢复

![图 15 韧性与恢复](m3_resilience.png)

### 图 16 风暴网格与机制对照

![图 16 风暴网格与机制对照](m3_sensitivity_val.png)

## 终稿未用的 M2 图

### 成本与效益

![成本与效益](m2_tradeoff.png)

### 情景敏感性

![情景敏感性](m2_sensitivity.png)

### 保本电价

![保本电价](m2_pv_screen.png)

### 用水与上限

![用水与上限](m2_water.png)

### 批次状态

![批次状态](m2_cohorts.png)
