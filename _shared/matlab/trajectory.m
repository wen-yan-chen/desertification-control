function h = trajectory(ax, x, y, colour, varargin)
%TRAJECTORY Common M1/M2 trajectory. Use a dashed line for a comparison.
h = plot(ax, x, y, '-', 'Color', colour, 'LineWidth', 1.3, varargin{:});
end
