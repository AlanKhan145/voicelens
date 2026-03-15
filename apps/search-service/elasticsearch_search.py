from datetime import datetime
from typing import Any

from elasticsearch import Elasticsearch

from config import get_settings
from schemas import SearchHit

INDEX_NAME = "voice_lens_transcripts"


def _build_filters(
    speaker: str | None,
    session_id: str | None,
    date_from: datetime | None,
    date_to: datetime | None,
    topic: str | None,
    sentiment: str | None,
) -> list[dict]:
    filters: list[dict] = []
    if speaker:
        filters.append(
            {"nested": {"path": "segments", "query": {"term": {"segments.speaker_id": speaker}}}}
        )
    if session_id:
        filters.append({"term": {"session_id": session_id}})
    if date_from or date_to:
        range_q: dict[str, Any] = {}
        if date_from:
            range_q["gte"] = date_from.isoformat()
        if date_to:
            range_q["lte"] = date_to.isoformat()
        if range_q:
            filters.append({"range": {"created_at": range_q}})
    if topic:
        filters.append({"term": {"topics": topic}})
    if sentiment:
        filters.append(
            {"nested": {"path": "segments", "query": {"term": {"segments.sentiment": sentiment}}}}
        )
    return filters


def _parse_hit(hit: dict, inner_hit: dict | None = None) -> SearchHit | None:
    source = hit.get("_source", {})
    segments = source.get("segments", [])
    session_id = source.get("session_id", "")
    session_title = source.get("session_title", "")
    created_at = source.get("created_at", "")
    if inner_hit:
        seg_source = inner_hit.get("_source", {})
        seg_idx = inner_hit.get("_nested", {}).get("offset", 0)
        segment_id = f"{session_id}_{seg_idx}"
        text = seg_source.get("text", "")
        highlights = inner_hit.get("highlight", {})
        text_snippet = ""
        if "segments.text" in highlights:
            text_snippet = highlights["segments.text"][0]
        else:
            text_snippet = text[:300] + "..." if len(text) > 300 else text
        return SearchHit(
            segment_id=segment_id,
            session_id=session_id,
            session_title=session_title,
            speaker_id=seg_source.get("speaker_id", ""),
            speaker_name=seg_source.get("speaker_name", ""),
            text_snippet=text_snippet,
            timestamp_ms=seg_source.get("start_ms", 0),
            score=hit.get("_score", 0),
            sentiment=seg_source.get("sentiment", ""),
            created_at=created_at,
        )
    if segments:
        seg = segments[0]
        return SearchHit(
            segment_id=f"{session_id}_0",
            session_id=session_id,
            session_title=session_title,
            speaker_id=seg.get("speaker_id", ""),
            speaker_name=seg.get("speaker_name", ""),
            text_snippet=seg.get("text", "")[:300],
            timestamp_ms=seg.get("start_ms", 0),
            score=hit.get("_score", 0),
            sentiment=seg.get("sentiment", ""),
            created_at=created_at,
        )
    return None


class ElasticsearchSearcher:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = Elasticsearch(settings.ELASTICSEARCH_URL)
        self.index = INDEX_NAME

    def bm25_search(
        self,
        query: str,
        speaker: str | None = None,
        session_id: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        topic: str | None = None,
        sentiment: str | None = None,
        page: int = 1,
        size: int = 10,
    ) -> tuple[list[SearchHit], int, dict]:
        filters = _build_filters(
            speaker, session_id, date_from, date_to, topic, sentiment
        )
        must = [
            {
                "bool": {
                    "should": [
                        {"match": {"summary": {"query": query, "boost": 2, "fuzziness": "AUTO"}}},
                        {"match": {"session_title": {"query": query, "boost": 1, "fuzziness": "AUTO"}}},
                        {
                            "nested": {
                                "path": "segments",
                                "query": {
                                    "match": {
                                        "segments.text": {
                                            "query": query,
                                            "boost": 3,
                                            "fuzziness": "AUTO",
                                        }
                                    }
                                },
                                "inner_hits": {
                                    "size": 5,
                                    "highlight": {
                                        "fields": {
                                            "segments.text": {
                                                "fragment_size": 200,
                                                "number_of_fragments": 1,
                                            }
                                        },
                                        "pre_tags": ["<em>"],
                                        "post_tags": ["</em>"],
                                    },
                                    "sort": [{"segments.start_ms": "asc"}],
                                },
                            }
                        },
                    ],
                    "minimum_should_match": 1,
                }
            }
        ]
        bool_q: dict[str, Any] = {"must": must}
        if filters:
            bool_q["filter"] = filters
        body: dict[str, Any] = {
            "query": {"bool": bool_q},
            "aggs": {
                "speakers": {
                    "nested": {"path": "segments"},
                    "aggs": {
                        "by_speaker": {
                            "terms": {"field": "segments.speaker_id", "size": 20}
                        }
                    },
                },
                "topics": {"terms": {"field": "topics", "size": 10}},
                "by_date": {
                    "date_histogram": {
                        "field": "created_at",
                        "calendar_interval": "day",
                    }
                },
            },
            "from": (page - 1) * size,
            "size": size,
        }
        try:
            resp = self.client.search(index=self.index, body=body)
        except Exception:
            return [], 0, {}
        hits: list[SearchHit] = []
        for hit in resp.get("hits", {}).get("hits", []):
            inner = hit.get("inner_hits", {}).get("segments", {}).get("hits", {}).get("hits", [])
            if inner:
                sh = _parse_hit(hit, inner[0])
                if sh:
                    hits.append(sh)
            else:
                sh = _parse_hit(hit)
                if sh:
                    hits.append(sh)
        total = resp.get("hits", {}).get("total", {})
        total_val = total.get("value", len(hits)) if isinstance(total, dict) else total
        aggs = resp.get("aggregations", {})
        facets: dict[str, Any] = {}
        if "speakers" in aggs:
            buckets = aggs["speakers"].get("by_speaker", {}).get("buckets", [])
            facets["speakers"] = [{"key": b["key"], "count": b["doc_count"]} for b in buckets]
        if "topics" in aggs:
            facets["topics"] = [
                {"key": b["key"], "count": b["doc_count"]}
                for b in aggs["topics"].get("buckets", [])
            ]
        if "by_date" in aggs:
            facets["date_histogram"] = [
                {"date": b["key_as_string"][:10], "count": b["doc_count"]}
                for b in aggs["by_date"].get("buckets", [])
            ]
        return hits, total_val, facets
