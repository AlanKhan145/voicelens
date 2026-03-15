import { create } from "zustand";

export type SearchMode = "keyword" | "semantic" | "hybrid";

export interface SearchFilters {
  speaker: string | null;
  dateFrom: Date | null;
  dateTo: Date | null;
  topic: string | null;
  sentiment: "positive" | "negative" | "neutral" | null;
}

interface SearchState {
  query: string;
  mode: SearchMode;
  filters: SearchFilters;
  setQuery: (q: string) => void;
  setMode: (mode: SearchMode) => void;
  setFilter: (key: keyof SearchFilters, value: SearchFilters[keyof SearchFilters]) => void;
  clearFilters: () => void;
}

const initialFilters: SearchFilters = {
  speaker: null,
  dateFrom: null,
  dateTo: null,
  topic: null,
  sentiment: null,
};

export const useSearchStore = create<SearchState>((set) => ({
  query: "",
  mode: "hybrid",
  filters: initialFilters,

  setQuery: (q) => set({ query: q }),
  setMode: (mode) => set({ mode }),
  setFilter: (key, value) =>
    set((state) => ({
      filters: { ...state.filters, [key]: value },
    })),
  clearFilters: () => set({ filters: initialFilters }),
}));
