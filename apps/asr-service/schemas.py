from pydantic import BaseModel


class WordTimestamp(BaseModel):
    word: str
    start_ms: int
    end_ms: int
    confidence: float | None = None


class PartialTranscriptEvent(BaseModel):
    session_id: str = ""
    chunk_id: int = 0
    words: list[WordTimestamp] = []
    language_detected: str = ""
    is_final: bool = False


class AudioChunkEvent(BaseModel):
    session_id: str
    chunk_id: int
    data: str
    sample_rate: int = 16000
    channels: int = 1


class UploadJobEvent(BaseModel):
    session_id: str
    user_id: str
    job_id: str
    audio_url: str
    language: str = "vi"
    title: str = ""


class CompleteTranscriptEvent(BaseModel):
    session_id: str
    words: list[WordTimestamp]
    language_detected: str
    full_text: str
    audio_url: str | None = None
