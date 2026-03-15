import { useState } from "react";
import { ChevronDown, ChevronUp, X } from "lucide-react";
import { useSearchStore } from "../../stores/searchStore";

interface SearchFiltersProps {
  speakers?: { key: string; count: number }[];
  topics?: { key: string; count: number }[];
}

export function SearchFilters({ speakers = [], topics = [] }: SearchFiltersProps) {
  const [advancedOpen, setAdvancedOpen] = useState(false);
  const { mode, setMode, filters, setFilter, clearFilters } = useSearchStore();

  const hasFilters =
    filters.speaker ||
    filters.dateFrom ||
    filters.dateTo ||
    filters.topic ||
    filters.sentiment;

  const removeTopic = () => setFilter("topic", null);
  const topicChips = filters.topic ? [filters.topic] : [];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-4">
        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-500">Chế độ tìm kiếm:</span>
          <div className="flex overflow-hidden rounded-lg border border-gray-200">
            {(["keyword", "semantic", "hybrid"] as const).map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setMode(m)}
                className={`px-3 py-1.5 text-xs font-medium transition-colors ${
                  mode === m
                    ? "bg-blue-600 text-white"
                    : "bg-white text-gray-600 hover:bg-gray-50"
                }`}
              >
                {m === "keyword"
                  ? "Từ khoá"
                  : m === "semantic"
                  ? "Ngữ nghĩa"
                  : "Kết hợp ⚡"}
              </button>
            ))}
          </div>
        </div>

        <button
          type="button"
          onClick={() => setAdvancedOpen(!advancedOpen)}
          className="flex items-center gap-1 text-sm text-gray-600 hover:text-gray-900"
        >
          Advanced {advancedOpen ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
        </button>

        {hasFilters && (
          <button
            type="button"
            onClick={clearFilters}
            className="text-sm text-gray-500 hover:text-red-600"
          >
            Xoá bộ lọc
          </button>
        )}
      </div>

      {advancedOpen && (
        <div className="space-y-4 rounded-lg border border-gray-200 bg-gray-50 p-4">
          {/* Speaker */}
          <div>
            <label className="mb-2 block text-xs font-medium text-gray-600">
              Người nói
            </label>
            <select
              value={filters.speaker ?? ""}
              onChange={(e) =>
                setFilter("speaker", e.target.value || null)
              }
              className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm"
            >
              <option value="">Tất cả</option>
              {speakers.map((s) => (
                <option key={s.key} value={s.key}>
                  {s.key} ({s.count})
                </option>
              ))}
            </select>
          </div>

          {/* Date range */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="mb-2 block text-xs font-medium text-gray-600">
                Từ ngày
              </label>
              <input
                type="date"
                value={
                  filters.dateFrom
                    ? filters.dateFrom.toISOString().slice(0, 10)
                    : ""
                }
                onChange={(e) =>
                  setFilter(
                    "dateFrom",
                    e.target.value ? new Date(e.target.value) : null
                  )
                }
                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="mb-2 block text-xs font-medium text-gray-600">
                Đến ngày
              </label>
              <input
                type="date"
                value={
                  filters.dateTo
                    ? filters.dateTo.toISOString().slice(0, 10)
                    : ""
                }
                onChange={(e) =>
                  setFilter(
                    "dateTo",
                    e.target.value ? new Date(e.target.value) : null
                  )
                }
                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm"
              />
            </div>
          </div>

          {/* Topic chips */}
          <div>
            <label className="mb-2 block text-xs font-medium text-gray-600">
              Chủ đề
            </label>
            <div className="flex flex-wrap gap-2">
              {topicChips.map((t) => (
                <span
                  key={t}
                  className="inline-flex items-center gap-1 rounded-full bg-blue-100 px-3 py-1 text-xs font-medium text-blue-800"
                >
                  {t}
                  <button
                    type="button"
                    onClick={removeTopic}
                    className="hover:text-blue-900"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </span>
              ))}
              {topics
                .filter((t) => !filters.topic || t.key !== filters.topic)
                .slice(0, 5)
                .map((t) => (
                  <button
                    key={t.key}
                    type="button"
                    onClick={() => setFilter("topic", t.key)}
                    className="rounded-full border border-gray-200 bg-white px-3 py-1 text-xs text-gray-600 hover:border-gray-300"
                  >
                    {t.key} ({t.count})
                  </button>
                ))}
            </div>
          </div>

          {/* Sentiment */}
          <div>
            <label className="mb-2 block text-xs font-medium text-gray-600">
              Cảm xúc
            </label>
            <div className="flex gap-2">
              {(
                [
                  ["positive", "😊 Tích cực", "bg-green-100 border-green-500 text-green-700"],
                  ["negative", "😞 Tiêu cực", "bg-red-100 border-red-500 text-red-700"],
                  ["neutral", "😐 Trung tính", "bg-gray-100 border-gray-500 text-gray-700"],
                ] as const
              ).map(([s, label, activeClass]) => (
                <button
                  key={s}
                  type="button"
                  onClick={() =>
                    setFilter(
                      "sentiment",
                      filters.sentiment === s ? null : s
                    )
                  }
                  className={`rounded-full border px-3 py-1 text-sm transition-colors ${
                    filters.sentiment === s
                      ? activeClass
                      : "border-gray-200 text-gray-500 hover:border-gray-400"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
