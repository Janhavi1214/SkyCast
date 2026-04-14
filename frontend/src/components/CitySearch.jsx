import { useState, useRef, useEffect } from "react";

const CITIES = [
  "Mumbai", "Delhi", "London", "New York",
  "Tokyo", "Sydney", "Dubai", "Singapore",
];

export default function CitySearch({ onSelect, currentCity }) {
  const [query, setQuery]   = useState("");
  const [open, setOpen]     = useState(false);
  const ref                  = useRef(null);

  const filtered = CITIES.filter((c) =>
    c.toLowerCase().includes(query.toLowerCase())
  );

  // Close on outside click
  useEffect(() => {
    const handler = (e) => { if (!ref.current?.contains(e.target)) setOpen(false); };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  return (
    <div ref={ref} className="relative">
      <div className="flex items-center gap-2 bg-blue-900/40 border border-blue-700/50 rounded-lg px-3 py-2">
        <span className="text-blue-400 text-sm">📍</span>
        <input
          className="bg-transparent text-sm text-white placeholder-blue-400 focus:outline-none w-40"
          placeholder="Search city..."
          value={query}
          onChange={(e) => { setQuery(e.target.value); setOpen(true); }}
          onFocus={() => setOpen(true)}
        />
      </div>

      {open && filtered.length > 0 && (
        <ul className="absolute right-0 top-11 w-52 bg-slate-800 border border-blue-700/50 rounded-xl shadow-2xl z-50 overflow-hidden">
          {filtered.map((c) => (
            <li
              key={c}
              className={`px-4 py-2.5 text-sm cursor-pointer flex items-center gap-2 hover:bg-blue-700/40 transition-colors ${
                c === currentCity ? "bg-blue-700/50 text-sky-300" : "text-white"
              }`}
              onClick={() => { onSelect(c); setQuery(""); setOpen(false); }}
            >
              {c === currentCity && <span className="text-sky-400">✓</span>}
              {c}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
