import { useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { useInfiniteQuery } from "@tanstack/react-query";
import { useSearchStore } from "../stores/searchStore";
import { searchApi } from "../lib/searchApi";
import { SearchBar } from "../components/search/SearchBar";
import { SearchFilters } from "../components/search/SearchFilters";
import { ResultCard } from "../components/search/ResultCard";

export default function Search() {
  const { query, mode, filters } = useSearchStore();
  const loadMoreRef = useRef<HTMLDivElement>(null);

  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isLoading,
  } = useInfiniteQuery({
    queryKey: ["search", query, mode, filters],
    queryFn: ({ pageParam = 1 }) =>
      searchApi.search({
        q: query,
        mode,
        speaker: filters.speaker,
        dateFrom: filters.dateFrom,
        dateTo: filters.dateTo,
        topic: filters.topic,
        sentiment: filters.sentiment,
        page: pageParam,
        size: 10,
      }),
    getNextPageParam: (lastPage, pages) => {
      const totalLoaded = pages.length * 10;
      return totalLoaded < lastPage.total ? pages.length + 1 : undefined;
    },
    initialPageParam: 1,
    enabled: query.length >= 2,
  });

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry?.isIntersecting && hasNextPage && !isFetchingNextPage) {
          fetchNextPage();
        }
      },
      { threshold: 0.1 }
    );
    const el = loadMoreRef.current;
    if (el) observer.observe(el);
    return () => observer.disconnect();
  }, [hasNextPage, fetchNextPage, isFetchingNextPage]);

  const hits = data?.pages.flatMap((p) => p.hits) ?? [];
  const total = data?.pages[0]?.total ?? 0;
  const facets = data?.pages[0]?.facets ?? {};

  const handlePlaySegment = (sessionId: string, timestampMs: number) => {
    navigate(`/transcript/${sessionId}?t=${timestampMs}`);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Tìm kiếm</h1>
        <p className="text-gray-500">
          Tìm trong transcript và ghi âm
        </p>
      </div>

      <SearchBar />
      <SearchFilters
        speakers={facets.speakers}
        topics={facets.topics}
      />

      {query.length < 2 ? (
        <div className="rounded-xl border border-dashed border-gray-200 bg-gray-50/50 py-12 text-center text-gray-500">
          Nhập ít nhất 2 ký tự để tìm kiếm
        </div>
      ) : isLoading ? (
        <div className="flex justify-center py-12">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      ) : hits.length === 0 ? (
        <div className="rounded-xl border border-gray-200 bg-white py-12 text-center text-gray-500">
          Không tìm thấy kết quả
        </div>
      ) : (
        <>
          <div className="text-sm text-gray-500">
            {total} kết quả
          </div>
          <div className="space-y-4">
            {hits.map((hit) => (
              <ResultCard
                key={hit.segment_id}
                hit={hit}
                onPlaySegment={handlePlaySegment}
              />
            ))}
          </div>
          <div ref={loadMoreRef} className="h-4" />
          {isFetchingNextPage && (
            <div className="flex justify-center py-4">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            </div>
          )}
        </>
      )}
    </div>
  );
}
