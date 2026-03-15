from pydantic import BaseModel


class WordTimestamp(BaseModel):
    word: str
    start_ms: int
    end_ms: int
    confidence: float | None = None


class TranscriptSegment(BaseModel):
    speaker_id: str
    start_ms: int
    end_ms: int
    text: str
    words: list[WordTimestamp]


class DiarizedTranscriptEvent(BaseModel):
    session_id: str
    segments: list[TranscriptSegment]
    language_detected: str


class Entity(BaseModel):
    entity: str
    type: str
    start_char: int
    end_char: int
    confidence: float


class Keyword(BaseModel):
    keyword: str
    score: float


class SentimentResult(BaseModel):
    label: str
    score: float


class SegmentNLPResult(BaseModel):
    speaker_id: str
    start_ms: int
    end_ms: int
    text: str
    entities: list[Entity] = []
    keywords: list[Keyword] = []
    sentiment: SentimentResult | None = None


class NLPResultsEvent(BaseModel):
    session_id: str
    session_title: str = ""
    segments: list[SegmentNLPResult] = []
    entities: list[Entity] = []
    keywords: list[Keyword] = []
    topics: list[str] = []
    summary: str = ""
    language_detected: str = ""
