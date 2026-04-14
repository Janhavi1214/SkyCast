import { useState } from "react";
import Dashboard from "./components/Dashboard";
import CitySearch from "./components/CitySearch";
import AlertBanner from "./components/AlertBanner";

export default function App() {
  const [city, setCity] = useState("Mumbai");

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-950 to-slate-900 text-white font-sans">
      {/* Header */}
      <header className="px-6 py-4 flex items-center justify-between border-b border-blue-800/40 backdrop-blur sticky top-0 z-50 bg-slate-900/80">
        <div className="flex items-center gap-3">
          <span className="text-3xl">🌤️</span>
          <div>
            <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-sky-400 to-blue-300 bg-clip-text text-transparent leading-none">
              SkyCast
            </h1>
            <p className="text-xs text-blue-500 leading-none mt-0.5">
              Big Data Weather Intelligence
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="hidden sm:flex items-center gap-2 text-xs text-blue-500">
            <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse inline-block"></span>
            Live · LSTM + XGBoost
          </div>
          <CitySearch onSelect={setCity} currentCity={city} />
        </div>
      </header>

      {/* Main */}
      <main className="px-4 sm:px-6 py-6 max-w-7xl mx-auto space-y-5">
        <AlertBanner city={city} />
        <Dashboard city={city} />
      </main>

      {/* Footer */}
      <footer className="text-center text-blue-800 text-xs py-6 mt-4 border-t border-blue-900/40">
        SkyCast · Powered by Apache Spark · Kafka · LSTM · XGBoost · FastAPI · React
      </footer>
    </div>
  );
}
