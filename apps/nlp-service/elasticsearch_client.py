from datetime import datetime
from typing import Any

from elasticsearch import Elasticsearch

from config import get_settings
from schemas import DiarizedTranscriptEvent, NLPResultsEvent

INDEX_NAME = "voice_lens_transcripts"

INDEX_MAPPING: dict[str, Any] = {
    "mappings": {
        "properties": {
            "session_id": {"type": "keyword"},
            "session_title": {"type": "text", "analyzer": "standard"},
            "created_at": {"type": "date"},
            "segments": {
                "type": "nested",
                "properties": {
                    "speaker_id": {"type": "keyword"},
                    "speaker_name": {"type": "keyword"},
                    "start_ms": {"type": "long"},
                    "end_ms": {"type": "long"},
                    "text": {
                        "type": "text",
                        "analyzer": "standard",
                        "fields": {"keyword": {"type": "keyword"}},
                    },
                    "confidence": {"type": "float"},
                    "keywords": {"type": "keyword"},
                    "sentiment": {"type": "keyword"},
                    "text_embedding": {
                        "type": "dense_vector",
                        "dims": 384,
                        "index": True,
                        "similarity": "cosine",
                    },
                },
            },
            "summary": {"type": "text", "analyzer": "standard"},
            "topics": {"type": "keyword"},
            "action_items": {"type": "text"},
        }
    },
    "settings": {
        "number_of_shards": 3,
        "number_of_replicas": 1,
    },
}

_es_client: Elasticsearch | None = None


def get_elasticsearch() -> Elasticsearch:
    global _es_client
    if _es_client is None:
        settings = get_settings()
        _es_client = Elasticsearch(settings.ELASTICSEARCH_URL)
    return _es_client


def ensure_index() -> None:
    es = get_elasticsearch()
    if not es.indices.exists(index=INDEX_NAME):
        es.indices.create(index=INDEX_NAME, body=INDEX_MAPPING)


def index_transcript(
    session_id: str,
    session_title: str,
    diarized_event: DiarizedTranscriptEvent,
    nlp_results: NLPResultsEvent,
    segment_embeddings: list[list[float]],
) -> None:
    es = get_elasticsearch()
    ensure_index()
    segments_doc: list[dict[str, Any]] = []
    for i, seg in enumerate(diarized_event.segments):
        nlp_seg = nlp_results.segments[i] if i < len(nlp_results.segments) else None
        embedding = segment_embeddings[i] if i < len(segment_embeddings) else []
        keywords = [k.keyword for k in nlp_seg.keywords] if nlp_seg else []
        sentiment = nlp_seg.sentiment.label if nlp_seg and nlp_seg.sentiment else ""
        segments_doc.append(
            {
                "speaker_id": seg.speaker_id,
                "speaker_name": "",
                "start_ms": seg.start_ms,
                "end_ms": seg.end_ms,
                "text": seg.text,
                "confidence": 0.0,
                "keywords": keywords,
                "sentiment": sentiment,
                "text_embedding": embedding,
            }
        )
    doc = {
        "session_id": session_id,
        "session_title": session_title,
        "created_at": datetime.utcnow().isoformat(),
        "segments": segments_doc,
        "summary": nlp_results.summary,
        "topics": nlp_results.topics,
        "action_items": "",
    }
    es.index(index=INDEX_NAME, id=session_id, document=doc)
    es.indices.refresh(index=INDEX_NAME)
