import logging
from concurrent.futures import ThreadPoolExecutor

from confluent_kafka import Consumer, KafkaError, Producer

from config import get_settings
from embedding_generator import get_embedding_generator
from elasticsearch_client import ensure_index, index_transcript
from keyword_extractor import get_keyword_extractor
from ner_extractor import get_ner_extractor
from schemas import DiarizedTranscriptEvent, NLPResultsEvent, SegmentNLPResult
from sentiment_analyzer import get_sentiment_analyzer
from topic_modeler import extract_topics

logger = logging.getLogger(__name__)
_executor = ThreadPoolExecutor(max_workers=6)


def _process_nlp_sync(event: DiarizedTranscriptEvent) -> NLPResultsEvent:
    texts = [seg.text for seg in event.segments]
    if not texts:
        return NLPResultsEvent(
            session_id=event.session_id,
            language_detected=event.language_detected,
        )
    ner = get_ner_extractor()
    kw = get_keyword_extractor()
    sent = get_sentiment_analyzer()
    emb = get_embedding_generator()
    all_entities = ner.extract(texts)
    segment_results: list[SegmentNLPResult] = []
    for i, seg in enumerate(event.segments):
        entities = all_entities[i] if i < len(all_entities) else []
        keywords = kw.extract(seg.text) if seg.text.strip() else []
        sentiment_results = sent.analyze_batch([seg.text]) if seg.text.strip() else []
        sentiment = sentiment_results[0] if sentiment_results else None
        segment_results.append(
            SegmentNLPResult(
                speaker_id=seg.speaker_id,
                start_ms=seg.start_ms,
                end_ms=seg.end_ms,
                text=seg.text,
                entities=entities,
                keywords=keywords,
                sentiment=sentiment,
            )
        )
    full_text = " ".join(texts)
    all_entities_flat = [e for seg_ents in all_entities for e in seg_ents]
    all_keywords = kw.extract(full_text, top_k=15) if full_text.strip() else []
    topics = extract_topics(texts)
    embeddings = emb.generate(texts)
    embeddings_list = embeddings.tolist()
    nlp_event = NLPResultsEvent(
        session_id=event.session_id,
        session_title="",
        segments=segment_results,
        entities=all_entities_flat,
        keywords=all_keywords,
        topics=topics,
        summary="",
        language_detected=event.language_detected,
    )
    try:
        ensure_index()
        index_transcript(
            session_id=event.session_id,
            session_title="",
            diarized_event=event,
            nlp_results=nlp_event,
            segment_embeddings=embeddings_list,
        )
    except Exception as e:
        logger.warning("Elasticsearch index failed: %s", e)
    return nlp_event


class NLPKafkaHandler:
    def __init__(self) -> None:
        settings = get_settings()
        self.consumer = Consumer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "group.id": "nlp-service",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": True,
            }
        )
        self.consumer.subscribe(["transcript.diarized"])
        self.producer = Producer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "client.id": "nlp-service",
                "acks": "all",
            }
        )

    def run_sync(self) -> None:
        while True:
            msg = self.consumer.poll(timeout=1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                logger.error("Consumer error: %s", msg.error())
                continue
            try:
                event = DiarizedTranscriptEvent.model_validate_json(
                    msg.value().decode()
                )
            except Exception as e:
                logger.warning("Invalid message: %s", e)
                continue
            try:
                nlp_event = _executor.submit(_process_nlp_sync, event).result()
                self.producer.produce(
                    topic="nlp.results",
                    key=event.session_id.encode("utf-8"),
                    value=nlp_event.model_dump_json().encode("utf-8"),
                )
                self.producer.flush()
                logger.info("NLP processed session %s", event.session_id)
            except Exception as e:
                logger.exception("NLP failed for %s: %s", event.session_id, e)
