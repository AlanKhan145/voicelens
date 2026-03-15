from pydantic import BaseModel


class WordTimestamp(BaseModel):
    word: str
    start_ms: int
    end_ms: int
    confidence: float | None = None


class DiarizationSegment(BaseModel):
    speaker_id: str
    start_ms: int
    end_ms: int


class TranscriptSegment(BaseModel):
    speaker_id: str
    start_ms: int
    end_ms: int
    text: str
    words: list[WordTimestamp]


class CompleteTranscriptEvent(BaseModel):
    session_id: str
    words: list[WordTimestamp]
    language_detected: str
    full_text: str
    audio_url: str | None = None


class DiarizedTranscriptEvent(BaseModel):
    session_id: str
    segments: list[TranscriptSegment]
    language_detected: str
