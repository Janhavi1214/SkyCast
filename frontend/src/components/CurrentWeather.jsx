export default function CurrentWeather({ city, current, loading }) {
  if (loading) {
    return (
      <div className="bg-gradient-to-r from-blue-900/40 to-sky-900/30 rounded-2xl p-6 border border-blue-700/40 animate-pulse">
        <div className="h-4 w-32 bg-blue-800/60 rounded mb-4"></div>
        <div className="h-16 w-48 bg-blue-800/40 rounded"></div>
      </div>
    );
  }

  if (!current) {
    return (
      <div className="bg-slate-800/60 rounded-2xl p-6 border border-blue-800/40 text-center">
        <p className="text-blue-500 text-sm">
          No prediction data yet — models may still be training.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-blue-900/50 to-sky-900/30 rounded-2xl p-6 border border-blue-700/40 shadow-xl shadow-blue-900/20">
      <div className="flex flex-col sm:flex-row sm:items-end gap-4">
        {/* Hero temp */}
        <div>
          <p className="text-blue-400 text-xs font-semibold uppercase tracking-widest mb-1">
            📍 {city} · Next Hour Prediction
          </p>
          <div className="flex items-end gap-2">
            <span className="text-7xl font-bold text-white leading-none">
              {current.ensemble}
            </span>
            <span className="text-3xl text-blue-300 mb-1">°C</span>
          </div>
        </div>

        {/* Model breakdown */}
        <div className="sm:ml-auto grid grid-cols-3 gap-3">
          {[
            { label: "LSTM",     val: current.lstm_prediction, color: "text-sky-400" },
            { label: "XGBoost",  val: current.xgb_prediction,  color: "text-violet-400" },
            { label: "Ensemble", val: current.ensemble,         color: "text-amber-400" },
          ].map((m) => (
            <div key={m.label} className="bg-slate-900/40 rounded-xl px-3 py-2 text-center">
              <p className={`text-lg font-bold ${m.color}`}>{m.val}°</p>
              <p className="text-xs text-slate-500 mt-0.5">{m.label}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="mt-4 text-xs text-blue-700">
        Ensemble weight: 60% LSTM + 40% XGBoost · Cached 5 min · Served by FastAPI + Redis
      </div>
    </div>
  );
}
