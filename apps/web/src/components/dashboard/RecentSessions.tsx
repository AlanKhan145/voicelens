import { useNavigate } from "react-router-dom";
import { Mic } from "lucide-react";
import { format, isToday, isYesterday, parseISO } from "date-fns";
import type { RecentSession } from "../../types";
interface RecentSessionsProps {
  sessions: RecentSession[];
}

function formatDuration(min: number): string {
  if (min >= 60) {
    const h = Math.floor(min / 60);
    const m = min % 60;
    return m > 0 ? `${h}h ${m}min` : `${h}h`;
  }
  return `${min} min`;
}

function formatDate(dateStr: string): string {
  const d = parseISO(dateStr);
  if (isToday(d)) return "Hôm nay";
  if (isYesterday(d)) return "Hôm qua";
  return format(d, "dd/MM/yyyy");
}

function StatusBadge({ status }: { status: RecentSession["status"] }) {
  if (status === "done") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-green-100 px-2 py-0.5 text-xs font-medium text-green-700">
        ✓ Hoàn tất
      </span>
    );
  }
  if (status === "processing") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-blue-100 px-2 py-0.5 text-xs font-medium text-blue-700 animate-pulse">
        Đang xử lý...
      </span>
    );
  }
  if (status === "failed") {
    return (
      <span className="inline-flex items-center rounded-full bg-red-100 px-2 py-0.5 text-xs font-medium text-red-700">
        Lỗi
      </span>
    );
  }
  return null;
}

export default function RecentSessions({ sessions }: RecentSessionsProps) {
  const navigate = useNavigate();

  return (
    <div className="rounded-xl border border-gray-100 bg-white p-4 shadow-sm">
      <h3 className="mb-4 text-base font-semibold text-gray-900">
        Phiên gần đây
      </h3>
      <div className="space-y-3">
        {sessions.length === 0 ? (
          <p className="text-sm text-gray-500">Chưa có phiên nào</p>
        ) : (
          sessions.map((s) => (
            <button
              key={s.id}
              onClick={() => navigate(`/transcript/${s.id}`)}
              className="flex w-full items-start gap-3 rounded-lg p-3 text-left transition-colors hover:bg-gray-50"
            >
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-gray-100">
                <Mic className="h-4 w-4 text-gray-600" />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-medium text-gray-900">{s.title}</span>
                  <StatusBadge status={s.status} />
                </div>
                <div className="mt-1 flex items-center gap-2 text-sm text-gray-500">
                  <span>{formatDate(s.createdAt)}</span>
                  <span>·</span>
                  <span>
                    {s.participant_count} người nói
                  </span>
                  <span className="ml-auto shrink-0 font-medium text-gray-700">
                    {formatDuration(s.duration_min)}
                  </span>
                </div>
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  );
}
