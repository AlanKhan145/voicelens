import { useNavigate } from "react-router-dom";
import type { SearchHit } from "../../lib/searchApi";
import { format, parseISO } from "date-fns";

function formatDate(createdAt: string): string {
  if (!createdAt) return "";
  try {
    return format(parseISO(createdAt), "dd/MM/yyyy");
  } catch {
    return createdAt;
  }
}

function formatTimestamp(ms: number): string {
  const s = Math.floor(ms / 1000) % 60;
  const m = Math.floor(ms / 60000) % 60;
  const h = Math.floor(ms / 3600000);
  const pad = (n: number) => n.toString().padStart(2, "0");
  return h > 0 ? `${pad(h)}:${pad(m)}:${pad(s)}` : `${pad(m)}:${pad(s)}`;
}

interface ResultCardProps {
  hit: SearchHit;
  onPlaySegment?: (sessionId: string, timestampMs: number) => void;
}

export function ResultCard({ hit, onPlaySegment }: ResultCardProps) {
  const navigate = useNavigate();

  return (
    <div className="rounded-xl border border-gray-100 bg-white p-4 transition-shadow hover:shadow-md">
      <div className="mb-2 flex items-start justify-between">
        <div>
          <h3 className="font-semibold text-gray-900">{hit.session_title}</h3>
          <span className="text-xs text-gray-500">
            {formatDate(hit.created_at)} · Speaker: {hit.speaker_name || hit.speaker_id} ·{" "}
            {formatTimestamp(hit.timestamp_ms)}
          </span>
        </div>
        <span className="shrink-0 text-xs font-medium text-blue-600">
          {(hit.score * 100).toFixed(0)}% match
        </span>
      </div>

      <p
        className="text-sm leading-relaxed text-gray-700 [&_em]:font-medium [&_em]:not-italic [&_em]:bg-yellow-100 [&_em]:text-gray-900"
        dangerouslySetInnerHTML={{ __html: hit.text_snippet }}
      />

      <div className="mt-3 flex gap-2">
        <button
          type="button"
          onClick={() => onPlaySegment?.(hit.session_id, hit.timestamp_ms)}
          className="rounded-lg border border-gray-200 bg-white px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          ▶ Nghe đoạn này
        </button>
        <button
          type="button"
          onClick={() =>
            navigate(`/transcript/${hit.session_id}?t=${hit.timestamp_ms}`)
          }
          className="rounded-lg bg-white px-3 py-1.5 text-sm font-medium text-gray-600 hover:bg-gray-100"
        >
          Xem đầy đủ →
        </button>
      </div>
    </div>
  );
}
