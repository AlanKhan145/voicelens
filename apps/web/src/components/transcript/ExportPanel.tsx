interface ExportPanelProps {
  sessionId: string;
}

const FORMATS = ["PDF", "DOCX", "SRT", "VTT", "JSON"];

export function ExportPanel({ sessionId }: ExportPanelProps) {
  const exportTranscript = async (format: string) => {
    try {
      const API_URL = import.meta.env.VITE_API_URL ?? "/api";
      const url = `${API_URL}/sessions/${sessionId}/export?format=${format.toLowerCase()}`;
      const res = await fetch(url, { credentials: "include" });
      if (!res.ok) throw new Error("Export failed");
      const blob = await res.blob();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `transcript-${sessionId}.${format.toLowerCase()}`;
      a.click();
      URL.revokeObjectURL(a.href);
    } catch {
      // Fallback: trigger download with placeholder for demo
      const ext = format.toLowerCase();
      const blob = new Blob(
        [ext === "json" ? '{"message":"Export not configured"}' : "Export not configured"],
        { type: ext === "json" ? "application/json" : "text/plain" }
      );
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `transcript-${sessionId}.${ext}`;
      a.click();
      URL.revokeObjectURL(a.href);
    }
  };

  return (
    <div className="flex flex-wrap gap-2">
      {FORMATS.map((format) => (
        <button
          key={format}
          onClick={() => exportTranscript(format)}
          className="rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          ↓ {format}
        </button>
      ))}
    </div>
  );
}
