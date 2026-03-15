from pydantic import BaseModel


class SearchHit(BaseModel):
    segment_id: str
    session_id: str
    session_title: str
    speaker_id: str
    speaker_name: str
    text_snippet: str
    timestamp_ms: int
    score: float
    sentiment: str = ""
    created_at: str = ""


class FacetBucket(BaseModel):
    key: str
    count: int


class DateHistogramBucket(BaseModel):
    date: str
    count: int


class SearchResponse(BaseModel):
    total: int
    page: int
    size: int
    hits: list[SearchHit]
    facets: dict = {}
