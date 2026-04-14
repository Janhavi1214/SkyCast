import { useEffect, useState } from "react";
import { getAlerts } from "../services/api";

const ALERT_STYLES = {
  extreme_heat: { bg: "bg-red-900/50",    border: "border-red-600/60",    icon: "🔥", color: "text-red-300" },
  heavy_rain:   { bg: "bg-blue-900/50",   border: "border-blue-500/60",   icon: "🌧️", color: "text-blue-300" },
  high_wind:    { bg: "bg-yellow-900/50", border: "border-yellow-600/60", icon: "💨", color: "text-yellow-300" },
  cold_wave:    { bg: "bg-indigo-900/50", border: "border-indigo-500/60", icon: "❄️", color: "text-indigo-300" },
};

export default function AlertBanner({ city }) {
  const [alerts, setAlerts]     = useState([]);
  const [dismissed, setDismiss] = useState([]);

  useEffect(() => {
    setAlerts([]);
    setDismiss([]);
    getAlerts(city).then((d) => setAlerts(d.alerts || []));
  }, [city]);

  const visible = alerts.filter((_, i) => !dismissed.includes(i));
  if (!visible.length) return null;

  return (
    <div className="space-y-2">
      {visible.map((a, idx) => {
        const style = ALERT_STYLES[a.alert_type] || ALERT_STYLES.extreme_heat;
        return (
          <div
            key={idx}
            className={`flex items-center justify-between gap-3 ${style.bg} border ${style.border} rounded-xl px-4 py-3`}
          >
            <div className="flex items-center gap-3">
              <span className="text-xl">{style.icon}</span>
              <div>
                <span className={`font-semibold text-sm ${style.color}`}>{a.label}</span>
                {a.value != null && (
                  <span className="text-xs text-slate-400 ml-2">
                    Current: {a.value.toFixed(1)}
                  </span>
                )}
              </div>
            </div>
            <button
              onClick={() => setDismiss((d) => [...d, idx])}
              className="text-slate-500 hover:text-white text-lg leading-none transition-colors"
            >
              ×
            </button>
          </div>
        );
      })}
    </div>
  );
}
