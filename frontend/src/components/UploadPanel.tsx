interface UploadPanelProps {
  year: number;
  onYearChange: (year: number) => void;
  onUpload: (file: File, overwrite: boolean) => void;
  uploading: boolean;
  progressMessage: string;
}

export default function UploadPanel({
  year,
  onYearChange,
  onUpload,
  uploading,
  progressMessage,
}: UploadPanelProps) {
  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    const overwrite = window.confirm(
      `Upload ${file.name} for year ${year}? If this year already exists, it will be overwritten.`,
    );
    if (overwrite) {
      onUpload(file, true);
    }
    event.target.value = "";
  };

  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">
      <h2 className="text-lg font-semibold text-white">Upload Regulatory PDF</h2>
      <p className="mt-2 text-sm text-slate-400">
        Upload a yearly document. The system stores it in ChromaDB and compares it with the previous year.
      </p>

      <div className="mt-4 flex flex-col gap-4 sm:flex-row sm:items-end">
        <label className="flex flex-col gap-1 text-sm">
          <span className="text-slate-300">Document year</span>
          <input
            type="number"
            value={year}
            min={2000}
            max={2100}
            onChange={(event) => onYearChange(Number(event.target.value))}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2"
          />
        </label>

        <label className="flex flex-1 cursor-pointer flex-col gap-1 text-sm">
          <span className="text-slate-300">PDF file</span>
          <input
            type="file"
            accept="application/pdf"
            disabled={uploading}
            onChange={handleFileChange}
            className="rounded-lg border border-dashed border-slate-700 bg-slate-950 px-3 py-2 file:mr-4 file:rounded-md file:border-0 file:bg-indigo-600 file:px-3 file:py-1 file:text-white hover:file:bg-indigo-500"
          />
        </label>
      </div>

      {progressMessage && (
        <p className="mt-4 rounded-lg bg-slate-950 px-3 py-2 text-sm text-indigo-300">{progressMessage}</p>
      )}
    </section>
  );
}
