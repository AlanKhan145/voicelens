import { apiClient } from "./api";

export interface SearchHit {
  segment_id: string;
  session_id: string;
  session_title: string;
  speaker_id: string;
  speaker_name: string;
  text_snippet: string;
  timestamp_ms: number;
  score: number;
  sentiment: string;
  created_at: string;
}

export interface SearchResponse {
  total: number;
  page: number;
  size: number;
  hits: SearchHit[];
  facets?: {
    speakers?: { key: string; count: number }[];
    topics?: { key: string; count: number }[];
    date_histogram?: { date: string; count: number }[];
  };
}

export interface SearchParams {
  q: string;
  mode: "keyword" | "semantic" | "hybrid";
  speaker?: string | null;
  dateFrom?: Date | null;
  dateTo?: Date | null;
  topic?: string | null;
  sentiment?: string | null;
  page?: number;
  size?: number;
}

function buildSearchUrl(params: SearchParams): string {
  const sp = new URLSearchParams();
  sp.set("q", params.q);
  sp.set("mode", params.mode);
  if (params.speaker) sp.set("speaker", params.speaker);
  if (params.dateFrom) sp.set("date_from", params.dateFrom.toISOString());
  if (params.dateTo) sp.set("date_to", params.dateTo.toISOString());
  if (params.topic) sp.set("topic", params.topic);
  if (params.sentiment) sp.set("sentiment", params.sentiment);
  sp.set("page", String(params.page ?? 1));
  sp.set("size", String(params.size ?? 10));
  return `/api/search?${sp.toString()}`;
}

export const searchApi = {
  search: (params: SearchParams) =>
    apiClient.get<SearchResponse>(buildSearchUrl(params)),

  suggest: (q: string) =>
    apiClient.get<{ suggestions: string[] }>(`/api/search/suggest?q=${encodeURIComponent(q)}`),
};
