import numpy as np
from elasticsearch import Elasticsearch
from sentence_transformers import SentenceTransformer

from config import get_settings
from schemas import SearchHit

INDEX_NAME = "voice_lens_transcripts"
_encoder: SentenceTransformer | None = None


def _get_encoder() -> SentenceTransformer:
    global _encoder
    if _encoder is None:
        _encoder = SentenceTransformer("all-MiniLM-L6-v2")
    return _encoder




class VectorSearcher:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = Elasticsearch(settings.ELASTICSEARCH_URL)
        self.index = INDEX_NAME
        self.encoder = _get_encoder()

    def semantic_search(
        self,
        query: str,
        speaker: str | None = None,
        session_id: str | None = None,
        date_from=None,
        date_to=None,
        topic: str | None = None,
        sentiment: str | None = None,
        page: int = 1,
        size: int = 10,
    ) -> tuple[list[SearchHit], int]:
        query_vector = self.encoder.encode(
            query, normalize_embeddings=True, convert_to_numpy=True
        ).tolist()
        knn: dict = {
            "field": "segments.text_embedding",
            "query_vector": query_vector,
            "k": 50,
            "num_candidates": 100,
        }
        filters: list[dict] = []
        if session_id:
            filters.append({"term": {"session_id": session_id}})
        if date_from:
            filters.append({"range": {"created_at": {"gte": date_from.isoformat()}}})
        if date_to:
            filters.append({"range": {"created_at": {"lte": date_to.isoformat()}}})
        if topic:
            filters.append({"term": {"topics": topic}})
        if speaker:
            filters.append({
                "nested": {"path": "segments", "query": {"term": {"segments.speaker_id": speaker}}}
            })
        if sentiment:
            filters.append({
                "nested": {"path": "segments", "query": {"term": {"segments.sentiment": sentiment}}}
            })
        if filters:
            knn["filter"] = {"bool": {"filter": filters}}
        body: dict = {
            "knn": knn,
            "from": (page - 1) * size,
            "size": size,
        }
        try:
            resp = self.client.search(index=self.index, body=body)
        except Exception:
            return [], 0
        hits: list[SearchHit] = []
        for hit in resp.get("hits", {}).get("hits", []):
            source = hit.get("_source", {})
            segments = source.get("segments", [])
            seg_idx = 0
            segment_id = f"{source.get('session_id', '')}_{seg_idx}"
            seg = segments[0] if segments else {}
            sh = SearchHit(
                segment_id=segment_id,
                session_id=source.get("session_id", ""),
                session_title=source.get("session_title", ""),
                speaker_id=seg.get("speaker_id", ""),
                speaker_name=seg.get("speaker_name", ""),
                text_snippet=seg.get("text", "")[:300],
                timestamp_ms=seg.get("start_ms", 0),
                score=float(hit.get("_score", 0)),
                sentiment=seg.get("sentiment", ""),
                created_at=source.get("created_at", ""),
            )
            hits.append(sh)
        total = resp.get("hits", {}).get("total", {})
        total_val = total.get("value", len(hits)) if isinstance(total, dict) else total
        return hits[:size], total_val
