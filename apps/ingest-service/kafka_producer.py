import json
import logging
from confluent_kafka import Producer

from config import get_settings
from schemas import AudioChunkEvent, SessionEndEvent, UploadJobEvent

logger = logging.getLogger(__name__)


def _delivery_callback(err, msg):
    if err:
        logger.error("Kafka delivery failed: %s", err)
    else:
        logger.debug("Delivered to %s [%s]", msg.topic(), msg.partition())


class KafkaProducer:
    def __init__(self) -> None:
        settings = get_settings()
        self._producer = Producer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "client.id": "ingest-service",
                "acks": "all",
                "retries": 3,
                "retry.backoff.ms": 300,
            }
        )

    def publish_audio_chunk(self, session_id: str, chunk_data: AudioChunkEvent) -> None:
        key = session_id.encode("utf-8")
        value = chunk_data.model_dump_json().encode("utf-8")
        self._producer.produce(
            topic="audio.raw",
            key=key,
            value=value,
            callback=_delivery_callback,
        )
        self._producer.poll(0)

    def publish_upload_job(self, job: UploadJobEvent) -> None:
        self._producer.produce(
            topic="jobs.upload",
            key=job.session_id.encode("utf-8"),
            value=job.model_dump_json().encode("utf-8"),
            callback=_delivery_callback,
        )
        self._producer.flush()

    def publish_session_end(self, event: SessionEndEvent) -> None:
        self._producer.produce(
            topic="notifications",
            key=event.session_id.encode("utf-8"),
            value=event.model_dump_json().encode("utf-8"),
            callback=_delivery_callback,
        )
        self._producer.poll(0)

    def flush(self) -> None:
        self._producer.flush()


_kafka_producer: KafkaProducer | None = None


def get_kafka_producer() -> KafkaProducer:
    global _kafka_producer
    if _kafka_producer is None:
        _kafka_producer = KafkaProducer()
    return _kafka_producer
