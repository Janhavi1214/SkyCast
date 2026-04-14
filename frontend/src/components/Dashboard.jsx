import { useEffect, useState, useCallback } from "react";
import { getCurrentForecast, getSevenDayForecast } from "../services/api";
import CurrentWeather from "./CurrentWeather";
import ForecastCard from "./ForecastCard";
import TempChart from "./TempChart";
import RainfallChart from "./RainfallChart";

function buildDailyCards(forecast) {
  const daily = [];
  for (let d = 0; d < 7; d++) {
    const slice = forecast.slice(d * 24, d * 24 + 24);
    if (!slice.length) continue;
    const temps = slice.map((s) => s.predicted_temperature);
    const labels = ["Today", "Tomorrow", "Day 3", "Day 4", "Day 5", "Day 6", "Day 7"];
    daily.push({
      day: labels[d] || `Day ${d + 1}`,
      high: Math.max(...temps).toFixed(1),
      low:  Math.min(...temps).toFixed(1),
      avg:  (temps.reduce((a, b) => a + b, 0) / temps.length).toFixed(1),
      isToday: d === 0,
    });
  }
  return daily;
}

export default function Dashboard({ city }) {
  const [current,   setCurrent]   = useState(null);
  const [forecast7, setForecast7] = useState([]);
  const [loading,   setLoading]   = useState(true);
  const [error,     setError]     = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [curr, f7] = await Promise.all([
        getCurrentForecast(city),
        getSevenDayForecast(city),
      ]);
      setCurrent(curr);
      setForecast7(f7.forecast || []);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, [city]);

  useEffect(() => { load(); }, [load]);

  const daily = buildDailyCards(forecast7);

  if (error) {
    return (
      <div className="bg-red-900/30 border border-red-700/50 rounded-2xl p-6 text-center">
        <p className="text-red-300 text-sm">⚠️ {error}</p>
        <button
          onClick={load}
          className="mt-3 text-xs text-red-400 underline hover:text-red-200"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {/* Current prediction hero */}
      <CurrentWeather city={city} current={current} loading={loading} />

      {/* 7-day forecast cards */}
      {loading ? (
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
          {Array.from({ length: 7 }).map((_, i) => (
            <div key={i} className="bg-slate-800/40 rounded-2xl h-32 animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
          {daily.map((d) => <ForecastCard key={d.day} {...d} />)}
        </div>
      )}

      {/* Charts row */}
      {loading ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="bg-slate-800/40 rounded-2xl h-72 animate-pulse" />
          <div className="bg-slate-800/40 rounded-2xl h-72 animate-pulse" />
        </div>
      ) : forecast7.length > 0 ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <TempChart data={forecast7.slice(0, 72)} />
          <RainfallChart data={forecast7.slice(0, 72)} />
        </div>
      ) : null}

      {/* Refresh button */}
      <div className="text-center pt-2">
        <button
          onClick={load}
          disabled={loading}
          className="text-xs text-blue-600 hover:text-blue-400 transition-colors disabled:opacity-40"
        >
          {loading ? "Loading..." : "↻ Refresh forecast"}
        </button>
      </div>
    </div>
  );
}
