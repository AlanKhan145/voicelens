export interface TranscriptSegment {
  start: number;
  end: number;
  text: string;
  speaker?: string;
}

export interface Transcript {
  sessionId: string;
  segments: TranscriptSegment[];
}
