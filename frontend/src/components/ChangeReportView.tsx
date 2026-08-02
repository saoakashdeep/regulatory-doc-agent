import type { ChangeReport } from "../types";

interface ChangeReportViewProps {
  report: ChangeReport;
}

function ChangeCard({
  title,
  items,
  tone,
}: {
  title: string;
  items: Array<{ section: string; text: string; impact: string; page?: number | null }>;
  tone: "green" | "red" | "yellow";
}) {
  const toneClasses = {
    green: "border-emerald-800 bg-emerald-950/40",
    red: "border-rose-800 bg-rose-950/40",
    yellow: "border-amber-800 bg-amber-950/40",
  };

  return (
    <div className={`rounded-xl border p-4 ${toneClasses[tone]}`}>
      <h3 className="font-semibold text-white">{title}</h3>
      {items.length === 0 ? (
        <p className="mt-2 text-sm text-slate-400">None detected.</p>
      ) : (
        <ul className="mt-3 space-y-3">
          {items.map((item, index) => (
            <li key={`${item.section}-${index}`} className="rounded-lg bg-slate-950/60 p-3">
              <p className="text-sm font-medium text-slate-200">
                {item.section}
                {item.page ? ` (page ${item.page})` : ""}
              </p>
              <p className="mt-1 text-sm text-slate-300">{item.text}</p>
              <p className="mt-2 text-xs text-slate-400">Impact: {item.impact}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default function ChangeReportView({ report }: ChangeReportViewProps) {
  return (
    <div className="space-y-4">
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <h3 className="font-semibold text-white">Summary</h3>
        <p className="mt-2 whitespace-pre-wrap text-sm text-slate-300">{report.summary}</p>
      </div>

      <ChangeCard title="Additions" items={report.additions} tone="green" />
      <ChangeCard title="Removals" items={report.removals} tone="red" />

      <div className="rounded-xl border border-amber-800 bg-amber-950/40 p-4">
        <h3 className="font-semibold text-white">Modifications</h3>
        {report.modifications.length === 0 ? (
          <p className="mt-2 text-sm text-slate-400">None detected.</p>
        ) : (
          <ul className="mt-3 space-y-3">
            {report.modifications.map((item, index) => (
              <li key={`${item.section}-${index}`} className="rounded-lg bg-slate-950/60 p-3">
                <p className="text-sm font-medium text-slate-200">
                  {item.section}
                  {item.page ? ` (page ${item.page})` : ""} — {item.change_type}
                </p>
                <p className="mt-2 text-xs uppercase tracking-wide text-slate-500">Old</p>
                <p className="text-sm text-slate-300">{item.old_text}</p>
                <p className="mt-2 text-xs uppercase tracking-wide text-slate-500">New</p>
                <p className="text-sm text-slate-300">{item.new_text}</p>
                <p className="mt-2 text-xs text-slate-400">Impact: {item.impact}</p>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
