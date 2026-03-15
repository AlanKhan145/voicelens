from pydantic import BaseModel


class TranscriptSegment(BaseModel):
    speaker_id: str
    start_ms: int
    end_ms: int
    text: str


class SummaryResult(BaseModel):
    overview: str = ""
    key_points: list[str] = []
    action_items: list[str] = []
    decisions: list[str] = []
    full_markdown: str = ""
