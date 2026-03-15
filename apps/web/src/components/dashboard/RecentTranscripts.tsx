import type { TranscriptExcerpt } from "../../types";

interface RecentTranscriptsProps {
  transcript: TranscriptExcerpt[];
}

const speakerColors = [
  "bg-blue-100 text-blue-800",
  "bg-purple-100 text-purple-800",
  "bg-amber-100 text-amber-800",
  "bg-emerald-100 text-emerald-800",
];

export default function RecentTranscripts({ transcript }: RecentTranscriptsProps) {
  const excerpts = transcript.slice(0, 2);

  return (
    <div className="rounded-xl border border-gray-100 bg-white p-4 shadow-sm">
      <h3 className="mb-4 text-base font-semibold text-gray-900">
        Trích đoạn gần đây
      </h3>
      <div className="space-y-4">
        {excerpts.length === 0 ? (
          <p className="text-sm text-gray-500">Chưa có bản ghi âm</p>
        ) : (
          excerpts.map((ex, i) => (
            <div key={i}>
              <div className="mb-1 flex items-baseline gap-2">
                <span
                  className={`shrink-0 rounded px-2 py-0.5 text-xs font-medium ${
                    speakerColors[i % speakerColors.length]
                  }`}
                >
                  {ex.speaker_name || ex.speaker_id || `Speaker ${i + 1}`}
                </span>
                <span className="text-xs text-gray-400">- {ex.timestamp}</span>
              </div>
              <p className="line-clamp-2 text-sm text-gray-700">{ex.text}</p>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
