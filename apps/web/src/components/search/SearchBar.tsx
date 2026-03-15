import { useEffect, useState } from "react";
import { Search, X } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { useDebounce } from "../../hooks/useDebounce";
import { useSearchStore } from "../../stores/searchStore";
import { searchApi } from "../../lib/searchApi";

const RECENT_KEY = "recent-searches";
const MAX_RECENT = 10;

function getRecentSearches(): string[] {
  try {
    return JSON.parse(localStorage.getItem(RECENT_KEY) || "[]");
  } catch {
    return [];
  }
}

function addRecentSearch(q: string) {
  if (!q.trim()) return;
  const recent = getRecentSearches().filter((s) => s !== q);
  recent.unshift(q);
  localStorage.setItem(RECENT_KEY, JSON.stringify(recent.slice(0, MAX_RECENT)));
}

export function SearchBar() {
  const [localQuery, setLocalQuery] = useState("");
  const [showSuggestions, setShowSuggestions] = useState(true);
  const debouncedQuery = useDebounce(localQuery, 300);
  const { setQuery, query } = useSearchStore();

  useEffect(() => {
    if (debouncedQuery.length >= 2) {
      setQuery(debouncedQuery);
    }
  }, [debouncedQuery, setQuery]);

  const { data: suggestions } = useQuery({
    queryKey: ["suggestions", localQuery],
    queryFn: () => searchApi.suggest(localQuery),
    enabled: localQuery.length >= 2,
    staleTime: 30_000,
  });

  const recentSearches = getRecentSearches();

  const handleSelectSuggestion = (s: string) => {
    setLocalQuery(s);
    setQuery(s);
    addRecentSearch(s);
    setShowSuggestions(false);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (localQuery.trim().length >= 2) {
      addRecentSearch(localQuery.trim());
      setQuery(localQuery.trim());
    }
  };

  return (
    <div className="relative">
      <form onSubmit={handleSubmit}>
        <div className="flex items-center rounded-xl border-2 border-gray-200 bg-white px-4 py-3 focus-within:border-blue-500">
          <Search className="mr-3 h-5 w-5 shrink-0 text-gray-400" />
          <input
            value={localQuery}
            onChange={(e) => {
              setLocalQuery(e.target.value);
              setShowSuggestions(true);
            }}
            onFocus={() => setShowSuggestions(true)}
            placeholder="Tìm kiếm trong transcript..."
            className="flex-1 text-base text-gray-900 outline-none"
          />
          {localQuery && (
            <button
              type="button"
              onClick={() => setLocalQuery("")}
              className="shrink-0"
            >
              <X className="h-4 w-4 text-gray-400 hover:text-gray-600" />
            </button>
          )}
        </div>
      </form>

      {showSuggestions && (localQuery.length >= 2 || recentSearches.length > 0) && (
        <div className="absolute left-0 right-0 top-full z-50 mt-1 rounded-lg border border-gray-200 bg-white shadow-lg">
          {localQuery.length >= 2 && suggestions?.suggestions?.length ? (
            suggestions.suggestions.map((s) => (
              <button
                key={s}
                type="button"
                className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50"
                onClick={() => handleSelectSuggestion(s)}
              >
                🔍 {s}
              </button>
            ))
          ) : localQuery.length < 2 && recentSearches.length > 0 ? (
            <>
              <div className="border-b border-gray-100 px-4 py-2 text-xs font-medium text-gray-500">
                Tìm kiếm gần đây
              </div>
              {recentSearches.map((s) => (
                <button
                  key={s}
                  type="button"
                  className="w-full px-4 py-2 text-left text-sm hover:bg-gray-50"
                  onClick={() => handleSelectSuggestion(s)}
                >
                  🔍 {s}
                </button>
              ))}
            </>
          ) : null}
        </div>
      )}
    </div>
  );
}
