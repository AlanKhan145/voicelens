/**
 * Kafka event schemas - TypeScript interfaces.
 * Shared across frontend and backend tooling.
 */

export interface WordTimestamp {
  word: string;
  start_ms: number;
  end_ms: number;
  confidence: number;
}

export interface AudioChunkEvent {
  session_id: string;
  chunk_id: number;
  sequence_number: number;
  timestamp_ms: number;
  audio_data: string;
  sample_rate: number;
  channels: number;
  duration_ms: number;
  is_final_chunk: boolean;
}

export interface PartialTranscriptEvent {
  session_id: string;
  chunk_id: number;
  words: WordTimestamp[];
  full_text: string;
  language_detected: string;
  is_final: boolean;
  processing_time_ms: number;
  speaker_id?: string; // populated after diarization if available
}

export interface CompleteTranscriptEvent {
  session_id: string;
  total_chunks: number;
  words: WordTimestamp[];
  full_text: string;
  language: string;
  wer_estimate?: number;
  audio_url: string;
}

export interface DiarizationSegment {
  segment_id: string;
  speaker_id: string;
  speaker_name?: string;
  start_ms: number;
  end_ms: number;
  text: string;
  confidence: number;
  words: WordTimestamp[];
  keywords?: string[];
  sentiment?: "positive" | "negative" | "neutral";
}

export interface DiarizedTranscriptEvent {
  session_id: string;
  segments: DiarizationSegment[];
  num_speakers: number;
}

export interface Entity {
  entity: string;
  type: string; // PER, ORG, LOC, DATE, MISC
  confidence: number;
}

export interface Keyword {
  keyword: string;
  score: number;
}

export interface SentimentResult {
  segment_id: string;
  label: string;
  score: number;
}

export interface NLPResultsEvent {
  session_id: string;
  entities: Entity[];
  keywords: Keyword[];
  topics: string[];
  sentiment_per_segment: SentimentResult[];
  embeddings_stored?: boolean;
}

export interface UploadJobEvent {
  session_id: string;
  job_id: string;
  user_id: string;
  audio_url: string;
  language: string;
  file_size_bytes: number;
  duration_estimate_s?: number;
}

export interface SummaryResult {
  session_id: string;
  overview: string;
  key_points: string[];
  action_items: string[];
  decisions: string[];
  rouge1_score?: number;
  generated_at: string; // ISO datetime
}

// API / UI types

export interface ActionItem {
  id: string;
  text: string;
  completed: boolean;
  assignee?: string;
  deadline?: string;
}

export interface SessionSummary {
  session_id: string;
  overview: string;
  key_points: string[];
  action_items: ActionItem[];
  decisions: string[];
  insights?: Record<string, string[]>;
}

export interface SearchHit {
  session_id: string;
  session_title: string;
  speaker_id: string;
  speaker_name?: string;
  text_snippet: string;
  timestamp_ms: number;
  score: number;
  sentiment?: string;
  created_at: string;
}
