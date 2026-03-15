"""
Kafka event schemas - Pydantic v2 models.
Shared across ingest, ASR, diarization, NLP, summary services.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class WordTimestamp(BaseModel):
    word: str
    start_ms: int
    end_ms: int
    confidence: float = Field(ge=0.0, le=1.0)


class AudioChunkEvent(BaseModel):
    session_id: str
    chunk_id: int
    sequence_number: int  # for ordering out-of-order Kafka messages
    timestamp_ms: int  # absolute timestamp from session start
    audio_data: str  # base64-encoded PCM 16kHz mono int16
    sample_rate: int = 16000
    channels: int = 1
    duration_ms: float
    is_final_chunk: bool = False  # True when user stops recording


class PartialTranscriptEvent(BaseModel):
    session_id: str
    chunk_id: int
    words: list[WordTimestamp]
    full_text: str
    language_detected: str  # "vi", "en", etc.
    is_final: bool = False  # False = partial, True = chunk finalized
    processing_time_ms: int  # ASR inference latency


class CompleteTranscriptEvent(BaseModel):
    session_id: str
    total_chunks: int
    words: list[WordTimestamp]  # all words from all chunks
    full_text: str  # joined text
    language: str
    wer_estimate: Optional[float] = None  # estimated WER if reference available
    audio_url: str  # MinIO URL to original audio file


class DiarizationSegment(BaseModel):
    segment_id: str
    speaker_id: str  # "S1", "S2", ...
    speaker_name: Optional[str] = None  # populated if speaker identified in DB
    start_ms: int
    end_ms: int
    text: str
    confidence: float
    words: list[WordTimestamp]


class DiarizedTranscriptEvent(BaseModel):
    session_id: str
    segments: list[DiarizationSegment]
    num_speakers: int


class Entity(BaseModel):
    entity: str
    type: str  # PER, ORG, LOC, DATE, MISC
    confidence: float


class Keyword(BaseModel):
    keyword: str
    score: float


class SentimentResult(BaseModel):
    segment_id: str
    label: str  # positive, negative, neutral
    score: float


class NLPResultsEvent(BaseModel):
    session_id: str
    entities: list[Entity]
    keywords: list[Keyword]
    topics: list[str]
    sentiment_per_segment: list[SentimentResult]
    embeddings_stored: bool = False


class UploadJobEvent(BaseModel):
    session_id: str
    job_id: str
    user_id: str
    audio_url: str
    language: str
    file_size_bytes: int
    duration_estimate_s: Optional[int] = None


class SummaryResult(BaseModel):
    session_id: str
    overview: str
    key_points: list[str]
    action_items: list[str]
    decisions: list[str]
    rouge1_score: Optional[float] = None
    generated_at: datetime
