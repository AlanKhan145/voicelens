from datetime import datetime
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query

from elasticsearch_search import ElasticsearchSearcher
from hybrid_ranker import hybrid_rank
from schemas import SearchResponse
from vector_search import VectorSearcher

router = APIRouter()


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


@router.get("/search", response_model=SearchResponse)
async def search(
    q: str = Query(..., min_length=1),
    mode: Literal["keyword", "semantic", "hybrid"] = Query("hybrid"),
    speaker: Optional[str] = Query(None),
    session_id: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    topic: Optional[str] = Query(None),
    sentiment: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
):
    df = _parse_datetime(date_from)
    dt = _parse_datetime(date_to)
    if sentiment and sentiment not in ("positive", "negative", "neutral"):
        raise HTTPException(400, "sentiment must be positive, negative, or neutral")
    bm25_searcher = ElasticsearchSearcher()
    vector_searcher = VectorSearcher()
    if mode == "keyword":
        hits, total, facets = bm25_searcher.bm25_search(
            query=q,
            speaker=speaker,
            session_id=session_id,
            date_from=df,
            date_to=dt,
            topic=topic,
            sentiment=sentiment,
            page=page,
            size=size,
        )
        return SearchResponse(
            total=total,
            page=page,
            size=size,
            hits=hits,
            facets=facets,
        )
    elif mode == "semantic":
        hits, total = vector_searcher.semantic_search(
            query=q,
            speaker=speaker,
            session_id=session_id,
            date_from=df,
            date_to=dt,
            topic=topic,
            sentiment=sentiment,
            page=page,
            size=size,
        )
        _, _, facets = bm25_searcher.bm25_search(
            query=q, page=1, size=0
        )
        return SearchResponse(
            total=total,
            page=page,
            size=size,
            hits=hits,
            facets=facets,
        )
    else:
        bm25_hits, bm25_total, facets = bm25_searcher.bm25_search(
            query=q,
            speaker=speaker,
            session_id=session_id,
            date_from=df,
            date_to=dt,
            topic=topic,
            sentiment=sentiment,
            page=1,
            size=60,
        )
        sem_hits, _ = vector_searcher.semantic_search(
            query=q,
            speaker=speaker,
            session_id=session_id,
            date_from=df,
            date_to=dt,
            topic=topic,
            sentiment=sentiment,
            page=1,
            size=60,
        )
        ranked = hybrid_rank(bm25_hits, sem_hits, k=60)
        start = (page - 1) * size
        paginated = ranked[start : start + size]
        return SearchResponse(
            total=len(ranked),
            page=page,
            size=size,
            hits=paginated,
            facets=facets,
        )


@router.get("/search/suggest")
async def suggest(q: str = Query(..., min_length=2)):
    from elasticsearch import Elasticsearch
    from config import get_settings
    settings = get_settings()
    es = Elasticsearch(settings.ELASTICSEARCH_URL)
    try:
        body = {
            "suggest": {
                "title-suggest": {
                    "prefix": q,
                    "completion": {
                        "field": "session_title.suggest",
                        "skip_duplicates": True,
                        "size": 10,
                    },
                }
            },
            "size": 0,
        }
        resp = es.search(index="voice_lens_transcripts", body=body)
        opts = resp.get("suggest", {}).get("title-suggest", [{}])[0].get("options", [])
        suggestions = [o["text"] for o in opts if "text" in o]
        return {"suggestions": suggestions}
    except Exception:
        body = {
            "query": {
                "multi_match": {
                    "query": q,
                    "fields": ["session_title", "summary", "topics"],
                    "type": "phrase_prefix",
                }
            },
            "_source": ["session_title", "topics"],
            "size": 10,
        }
        try:
            resp = es.search(index="voice_lens_transcripts", body=body)
            hits = resp.get("hits", {}).get("hits", [])
            seen = set()
            suggestions = []
            for h in hits:
                src = h.get("_source", {})
                t = src.get("session_title", "")
                if t and t not in seen:
                    seen.add(t)
                    suggestions.append(t)
                for top in src.get("topics", [])[:2]:
                    if top and top not in seen:
                        seen.add(top)
                        suggestions.append(top)
            return {"suggestions": suggestions[:10]}
        except Exception:
            return {"suggestions": []}
