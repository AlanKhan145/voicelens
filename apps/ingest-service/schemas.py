from pydantic import BaseModel


class AudioChunkEvent(BaseModel):
    session_id: str
    chunk_id: int
    data: str  # base64 encoded PCM
    sample_rate: int = 16000
    channels: int = 1


class UploadJobEvent(BaseModel):
    session_id: str
    user_id: str
    job_id: str
    audio_url: str
    language: str = "vi"
    title: str = ""


class SessionEndEvent(BaseModel):
    session_id: str
    user_id: str
    total_chunks: int
    duration_s: float
