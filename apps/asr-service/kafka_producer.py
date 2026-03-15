import json
import logging
from confluent_kafka import Producer

from config import get_settings
from schemas import CompleteTranscriptEvent, PartialTranscriptEvent

logger = logging.getLogger(__name__)


def _delivery_callback(err, msg):
    if err:
        logger.error("Kafka delivery failed: %s", err)
    else:
        logger.debug("Delivered to %s", msg.topic())


class KafkaProducer:
    def __init__(self) -> None:
        settings = get_settings()
        self._producer = Producer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "client.id": "asr-service",
                "acks": "all",
                "retries": 3,
            }
        )

    def publish_partial_transcript(self, event: PartialTranscriptEvent) -> None:
        self._producer.produce(
            topic="transcript.partial",
            key=event.session_id.encode("utf-8"),
            value=event.model_dump_json().encode("utf-8"),
            callback=_delivery_callback,
        )
        self._producer.poll(0)

    def publish_complete_transcript(self, event: CompleteTranscriptEvent) -> None:
        self._producer.produce(
            topic="transcript.complete",
            key=event.session_id.encode("utf-8"),
            value=event.model_dump_json().encode("utf-8"),
            callback=_delivery_callback,
        )
        self._producer.flush()


_kafka_producer: KafkaProducer | None = None


def get_kafka_producer() -> KafkaProducer:
    global _kafka_producer
    if _kafka_producer is None:
        _kafka_producer = KafkaProducer()
    return _kafka_producer
