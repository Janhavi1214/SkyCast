import {
  ResponsiveContainer, AreaChart, Area,
  XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine,
} from "recharts";

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload?.length) {
    return (
      <div className="bg-slate-800 border border-blue-700/50 rounded-xl px-3 py-2 text-sm shadow-xl">
        <p className="text-blue-300 text-xs mb-1">Hour +{label}</p>
        <p className="text-white font-semibold">{payload[0].value}°C</p>
      </div>
    );
  }
  return null;
};

export default function TempChart({ data }) {
  const formatted = data.map((d) => ({
    step: d.step,
    temp: d.predicted_temperature,
  }));

  const avg = formatted.length
    ? (formatted.reduce((s, d) => s + d.temp, 0) / formatted.length).toFixed(1)
    : null;

  return (
    <div className="bg-slate-800/60 rounded-2xl p-5 border border-blue-800/40">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-blue-300">
          🌡️ Temperature Forecast — Next 72 Hours
        </h3>
        {avg && (
          <span className="text-xs text-blue-500 bg-blue-900/40 px-2 py-1 rounded-lg">
            avg {avg}°C
          </span>
        )}
      </div>

      <ResponsiveContainer width="100%" height={220}>
        <AreaChart data={formatted} margin={{ top: 5, right: 10, bottom: 0, left: -10 }}>
          <defs>
            <linearGradient id="tempGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%"  stopColor="#38bdf8" stopOpacity={0.35} />
              <stop offset="95%" stopColor="#38bdf8" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e3a5f" vertical={false} />
          <XAxis
            dataKey="step"
            tick={{ fill: "#64748b", fontSize: 10 }}
            tickLine={false}
            axisLine={false}
            interval={11}
            tickFormatter={(v) => `+${v}h`}
          />
          <YAxis
            tick={{ fill: "#64748b", fontSize: 10 }}
            tickLine={false}
            axisLine={false}
            tickFormatter={(v) => `${v}°`}
          />
          {avg && (
            <ReferenceLine
              y={parseFloat(avg)}
              stroke="#f59e0b"
              strokeDasharray="4 4"
              strokeWidth={1}
            />
          )}
          <Tooltip content={<CustomTooltip />} />
          <Area
            type="monotone"
            dataKey="temp"
            stroke="#38bdf8"
            strokeWidth={2}
            fill="url(#tempGrad)"
            dot={false}
            activeDot={{ r: 4, fill: "#38bdf8", strokeWidth: 0 }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
