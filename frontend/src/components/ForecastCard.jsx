const DAY_ICONS = ["☀️", "🌤️", "⛅", "🌦️", "🌧️", "⛈️", "🌩️"];

function getIcon(high) {
  if (high > 38) return "🔥";
  if (high > 30) return "☀️";
  if (high > 22) return "🌤️";
  if (high > 15) return "⛅";
  if (high > 8)  return "🌦️";
  return "❄️";
}

export default function ForecastCard({ day, high, low, avg, isToday }) {
  const icon = getIcon(parseFloat(high));

  return (
    <div
      className={`rounded-2xl p-3 text-center transition-all hover:scale-105 cursor-default
        ${isToday
          ? "bg-gradient-to-b from-blue-700/50 to-blue-900/40 border border-sky-500/50 shadow-lg shadow-sky-500/10"
          : "bg-slate-800/60 border border-blue-800/30 hover:border-sky-500/40"
        }`}
    >
      <p className={`text-xs font-semibold ${isToday ? "text-sky-300" : "text-blue-400"}`}>
        {day}
      </p>
      <p className="text-3xl my-2">{icon}</p>
      <p className="text-xl font-bold text-white">{avg}°</p>
      <div className="flex justify-between text-xs mt-1.5">
        <span className="text-red-400">↑{high}°</span>
        <span className="text-blue-400">↓{low}°</span>
      </div>
    </div>
  );
}
