import json
import logging

from confluent_kafka import Consumer, KafkaError, Producer

from config import get_settings
from schemas import TranscriptSegment
from summarizer import get_summarizer

logger = logging.getLogger(__name__)


def _segments_from_nlp_event(event: dict) -> list[TranscriptSegment]:
    segments = event.get("segments", [])
    return [
        TranscriptSegment(
            speaker_id=s.get("speaker_id", ""),
            start_ms=s.get("start_ms", 0),
            end_ms=s.get("end_ms", 0),
            text=s.get("text", ""),
        )
        for s in segments
    ]


def _process_message_sync(msg) -> dict | None:
    if msg.error():
        return None
    try:
        import json
        event = json.loads(msg.value().decode())
    except Exception as e:
        logger.warning("Invalid message: %s", e)
        return None
    session_id = event.get("session_id", "")
    segments = _segments_from_nlp_event(event)
    if not segments or not any(s.text.strip() for s in segments):
        logger.info("No content to summarize for session %s", session_id)
        return None
    summarizer = get_summarizer()
    import asyncio
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            summarizer.summarize_full_transcript(segments)
        )
    finally:
        loop.close()
    return {
        "session_id": session_id,
        "overview": result.overview,
        "key_points": result.key_points,
        "action_items": result.action_items,
        "decisions": result.decisions,
        "full_markdown": result.full_markdown,
    }


class SummaryKafkaHandler:
    def __init__(self) -> None:
        settings = get_settings()
        self.consumer = Consumer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "group.id": "summary-service",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": True,
            }
        )
        self.consumer.subscribe(["nlp.results"])
        self.producer = Producer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "client.id": "summary-service",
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
                result = _process_message_sync(msg)
                if result:
                    self.producer.produce(
                        topic="summary.complete",
                        key=result["session_id"].encode("utf-8"),
                        value=json.dumps(result).encode("utf-8"),
                    )
                    self.producer.flush()
                    logger.info("Summary done for session %s", result["session_id"])
            except Exception as e:
                logger.exception("Summary failed: %s", e)
