import { useEffect, useState } from "react";
import { checkHealth, fetchComparison, fetchYears, uploadDocument } from "./api";
import ChangeReportView from "./components/ChangeReportView";
import TestCases from "./components/TestCases";
import UploadPanel from "./components/UploadPanel";
import UserStories from "./components/UserStories";
import YearHistory from "./components/YearHistory";
import type { PipelineResult } from "./types";

type Tab = "changes" | "stories" | "tests";

export default function App() {
  const [year, setYear] = useState(new Date().getFullYear());
  const [years, setYears] = useState<number[]>([]);
  const [selectedYear, setSelectedYear] = useState<number | null>(null);
  const [result, setResult] = useState<PipelineResult | null>(null);
  const [activeTab, setActiveTab] = useState<Tab>("changes");
  const [uploading, setUploading] = useState(false);
  const [progressMessage, setProgressMessage] = useState("");
  const [error, setError] = useState("");
  const [healthy, setHealthy] = useState(true);

  const loadYears = async () => {
    const storedYears = await fetchYears();
    setYears(storedYears);
    if (storedYears.length > 0 && selectedYear === null) {
      const latestYear = storedYears[storedYears.length - 1];
      setSelectedYear(latestYear);
      await loadComparison(latestYear);
    }
  };

  const loadComparison = async (targetYear: number) => {
    try {
      const comparison = await fetchComparison(targetYear);
      setResult(comparison);
      setError("");
    } catch {
      setResult(null);
      setError(`No saved comparison found for ${targetYear}.`);
    }
  };

  useEffect(() => {
    checkHealth()
      .then(setHealthy)
      .catch(() => setHealthy(false));
    loadYears().catch(() => setError("Could not load document history."));
  }, []);

  const handleUpload = async (file: File, overwrite: boolean) => {
    setUploading(true);
    setError("");
    setProgressMessage("Starting upload...");

    try {
      const pipelineResult = await uploadDocument(year, file, overwrite, (_stage, message) => {
        setProgressMessage(message);
      });
      setResult(pipelineResult);
      setSelectedYear(year);
      await loadYears();
      if (pipelineResult.status === "stored_only") {
        setActiveTab("changes");
      } else if (pipelineResult.changes) {
        setActiveTab("changes");
      }
    } catch (uploadError) {
      setError(uploadError instanceof Error ? uploadError.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const tabs: Array<{ id: Tab; label: string }> = [
    { id: "changes", label: "Changes" },
    { id: "stories", label: "User Stories" },
    { id: "tests", label: "Test Cases" },
  ];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <header className="mb-8">
        <p className="text-sm uppercase tracking-[0.2em] text-indigo-400">3-layer agent pipeline</p>
        <h1 className="mt-2 text-3xl font-bold text-white">Regulatory Document Comparison Agent</h1>
        <p className="mt-2 max-w-3xl text-slate-400">
          Upload yearly regulatory PDFs, compare against the previous year, and generate change insights,
          user stories, and test cases.
        </p>
        {!healthy && (
          <p className="mt-3 rounded-lg border border-rose-800 bg-rose-950/40 px-3 py-2 text-sm text-rose-200">
            Backend is not reachable. Start the API server on port 8000.
          </p>
        )}
      </header>

      <div className="grid gap-6 lg:grid-cols-[240px_1fr]">
        <YearHistory
          years={years}
          selectedYear={selectedYear}
          onSelect={async (targetYear) => {
            setSelectedYear(targetYear);
            await loadComparison(targetYear);
          }}
        />

        <main className="space-y-6">
          <UploadPanel
            year={year}
            onYearChange={setYear}
            onUpload={handleUpload}
            uploading={uploading}
            progressMessage={progressMessage}
          />

          {error && (
            <p className="rounded-lg border border-rose-800 bg-rose-950/40 px-3 py-2 text-sm text-rose-200">
              {error}
            </p>
          )}

          {result && (
            <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-xl font-semibold text-white">Results for {result.year}</h2>
                  {result.previous_year && (
                    <p className="text-sm text-slate-400">Compared against {result.previous_year}</p>
                  )}
                </div>
                <span className="rounded-full bg-slate-950 px-3 py-1 text-xs uppercase tracking-wide text-slate-300">
                  {result.status}
                </span>
              </div>

              {result.message && (
                <p className="mt-4 rounded-lg bg-slate-950 px-3 py-2 text-sm text-slate-300">{result.message}</p>
              )}

              {result.status === "completed" && (
                <>
                  <div className="mt-6 flex flex-wrap gap-2">
                    {tabs.map((tab) => (
                      <button
                        key={tab.id}
                        type="button"
                        onClick={() => setActiveTab(tab.id)}
                        className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
                          activeTab === tab.id
                            ? "bg-indigo-600 text-white"
                            : "bg-slate-950 text-slate-300 hover:bg-slate-800"
                        }`}
                      >
                        {tab.label}
                      </button>
                    ))}
                  </div>

                  <div className="mt-6">
                    {activeTab === "changes" && result.changes && <ChangeReportView report={result.changes} />}
                    {activeTab === "stories" && result.user_stories && (
                      <UserStories stories={result.user_stories.user_stories} />
                    )}
                    {activeTab === "tests" && result.test_cases && (
                      <TestCases testCases={result.test_cases.test_cases} />
                    )}
                  </div>
                </>
              )}
            </section>
          )}
        </main>
      </div>
    </div>
  );
}
