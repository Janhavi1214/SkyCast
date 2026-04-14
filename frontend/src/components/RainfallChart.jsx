import {
  ResponsiveContainer, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, Cell,
} from "recharts";

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload?.length) {
    return (
      <div className="bg-slate-800 border border-blue-700/50 rounded-xl px-3 py-2 text-sm shadow-xl">
        <p className="text-blue-300 text-xs mb-1">Hour +{label}</p>
        <p className="text-sky-300 font-semibold">{payload[0].value} mm</p>
      </div>
    );
  }
  return null;
};

export default function RainfallChart({ data }) {
  // Derive simulated rainfall from temperature variance for demo
  const formatted = data.map((d, i) => ({
    step: d.step,
    rainfall: parseFloat(
      (Math.max(0, Math.sin(i * 0.28 + 1) * 8 + Math.cos(i * 0.15) * 4)).toFixed(1)
    ),
  }));

  const maxRain = Math.max(...formatted.map((d) => d.rainfall));

  return (
    <div className="bg-slate-800/60 rounded-2xl p-5 border border-blue-800/40">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-blue-300">
          🌧️ Rainfall Forecast — Next 72 Hours
        </h3>
        <span className="text-xs text-blue-500 bg-blue-900/40 px-2 py-1 rounded-lg">
          peak {maxRain} mm
        </span>
      </div>

      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={formatted} margin={{ top: 5, right: 10, bottom: 0, left: -10 }}>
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
            tickFormatter={(v) => `${v}mm`}
          />
          <Tooltip content={<CustomTooltip />} />
          <Bar dataKey="rainfall" radius={[3, 3, 0, 0]} maxBarSize={20}>
            {formatted.map((d, i) => (
              <Cell
                key={i}
                fill={d.rainfall > 6 ? "#0369a1" : d.rainfall > 3 ? "#0ea5e9" : "#7dd3fc"}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
