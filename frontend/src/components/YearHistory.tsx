interface YearHistoryProps {
  years: number[];
  selectedYear: number | null;
  onSelect: (year: number) => void;
}

export default function YearHistory({ years, selectedYear, onSelect }: YearHistoryProps) {
  return (
    <aside className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-400">Document history</h2>
      {years.length === 0 ? (
        <p className="mt-3 text-sm text-slate-500">No documents uploaded yet.</p>
      ) : (
        <ul className="mt-3 space-y-2">
          {years
            .slice()
            .reverse()
            .map((year) => (
              <li key={year}>
                <button
                  type="button"
                  onClick={() => onSelect(year)}
                  className={`w-full rounded-lg px-3 py-2 text-left text-sm transition ${
                    selectedYear === year
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-950 text-slate-300 hover:bg-slate-800"
                  }`}
                >
                  {year}
                </button>
              </li>
            ))}
        </ul>
      )}
    </aside>
  );
}
