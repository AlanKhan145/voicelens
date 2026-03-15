import os

from schemas import SearchHit

BM25_WEIGHT = float(os.getenv("SEARCH_BM25_WEIGHT", "0.6"))
SEMANTIC_WEIGHT = 1.0 - BM25_WEIGHT


def hybrid_rank(
    bm25_hits: list[SearchHit],
    semantic_hits: list[SearchHit],
    k: int = 60,
) -> list[SearchHit]:
    scores: dict[str, float] = {}
    all_hits: dict[str, SearchHit] = {}
    for rank, hit in enumerate(bm25_hits, 1):
        rrf_score = BM25_WEIGHT / (k + rank)
        sid = hit.segment_id
        scores[sid] = scores.get(sid, 0) + rrf_score
        all_hits[sid] = hit
    for rank, hit in enumerate(semantic_hits, 1):
        rrf_score = SEMANTIC_WEIGHT / (k + rank)
        sid = hit.segment_id
        scores[sid] = scores.get(sid, 0) + rrf_score
        if sid not in all_hits:
            all_hits[sid] = hit
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    result: list[SearchHit] = []
    for doc_id, score in ranked:
        if doc_id in all_hits:
            hit = all_hits[doc_id]
            result.append(
                SearchHit(
                    segment_id=hit.segment_id,
                    session_id=hit.session_id,
                    session_title=hit.session_title,
                    speaker_id=hit.speaker_id,
                    speaker_name=hit.speaker_name,
                    text_snippet=hit.text_snippet,
                    timestamp_ms=hit.timestamp_ms,
                    score=round(score, 4),
                    sentiment=hit.sentiment,
                    created_at=hit.created_at,
                )
            )
    return result
