// TypeScript type definitions
export interface Session {
  id: string;
  name: string;
  createdAt: string;
  status: "recording" | "processing" | "completed" | "done" | "failed";
}

export interface TranscriptSegment {
  start: number;
  end: number;
  text: string;
  speaker?: string;
  speaker_id?: string;
}

// Dashboard API types
export interface DashboardStats {
  sessions: { total: number; trend: number; sparkline: number[] };
  processing_hours: { total: number; trend: number; sparkline: number[] };
  accuracy: { value: number; trend: number; sparkline: number[] };
  keywords: { total: number; trend: number; sparkline: number[] };
}

export interface ActivityDay {
  date: string;
  minutes: number;
  label?: string;
}

export interface RecentSession {
  id: string;
  title: string;
  status: "done" | "processing" | "failed";
  duration_min: number;
  createdAt: string;
  participant_count: number;
}

export interface TranscriptExcerpt {
  speaker_id: string;
  speaker_name: string;
  timestamp: string;
  text: string;
}

// Real-time transcript (from ASR stream)
export interface PartialTranscriptEvent {
  chunk_id: string;
  speaker_id?: string;
  timestamp_ms?: number;
  full_text: string;
  is_final?: boolean;
}

// Transcript viewer
export interface SessionSummary {
  overview: string;
  action_items: { text: string; completed: boolean; assignee?: string }[];
  insights: Record<string, string[]>;
}

export interface TranscriptViewSegment {
  id: string;
  speaker_id: string;
  speaker_name?: string;
  start_ms: number;
  end_ms?: number;
  text: string;
  keywords?: string[];
}
