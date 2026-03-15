import asyncio
import logging
import tempfile
from pathlib import Path

from confluent_kafka import Consumer, KafkaError, Producer

from alignment import align_with_transcript
from config import get_settings
from diarization_pipeline import get_diarization_pipeline
from schemas import CompleteTranscriptEvent, DiarizedTranscriptEvent
from storage import get_storage, parse_audio_url

logger = logging.getLogger(__name__)


def _delivery_callback(err, msg):
    if err:
        logger.error("Kafka delivery failed: %s", err)


class DiarizationKafkaHandler:
    def __init__(self) -> None:
        settings = get_settings()
        self.consumer = Consumer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "group.id": "diarization-service",
                "auto.offset.reset": "earliest",
                "enable.auto.commit": True,
            }
        )
        self.consumer.subscribe(["transcript.complete"])
        self.producer = Producer(
            {
                "bootstrap.servers": settings.KAFKA_BOOTSTRAP_SERVERS,
                "client.id": "diarization-service",
                "acks": "all",
            }
        )
        self.pipeline = get_diarization_pipeline()
        self.storage = get_storage()

    def _process_message_sync(self, msg) -> bool:
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                return True
            logger.error("Consumer error: %s", msg.error())
            return True
        try:
            event = CompleteTranscriptEvent.model_validate_json(msg.value().decode())
        except Exception as e:
            logger.warning("Invalid message: %s", e)
            return True
        safe_id = event.session_id.replace("/", "_").replace("\\", "_")[:36]
        temp_path = Path(tempfile.gettempdir()) / f"diar_{safe_id}.wav"
        try:
            if not event.words:
                logger.info("No words in transcript for session %s", event.session_id)
                return True
            audio_url = self._get_audio_url(event)
            if not audio_url:
                logger.warning("No audio_url for session %s", event.session_id)
                return True
            object_key = parse_audio_url(audio_url)
            self.storage.download_to_file(object_key, temp_path)
            diarization_segments = self.pipeline.diarize(str(temp_path))
            aligned = align_with_transcript(diarization_segments, event.words)
            diarized_event = DiarizedTranscriptEvent(
                session_id=event.session_id,
                segments=aligned,
                language_detected=event.language_detected,
            )
            self.producer.produce(
                topic="transcript.diarized",
                key=event.session_id.encode("utf-8"),
                value=diarized_event.model_dump_json().encode("utf-8"),
                callback=_delivery_callback,
            )
            self.producer.flush()
            logger.info("Diarized session %s: %d segments", event.session_id, len(aligned))
        except Exception as e:
            logger.exception("Diarization failed for %s: %s", event.session_id, e)
        finally:
            if temp_path.exists():
                temp_path.unlink(missing_ok=True)
        return True

    def _get_audio_url(self, event: CompleteTranscriptEvent) -> str | None:
        if event.audio_url:
            return event.audio_url
        return self._fetch_audio_url_from_db(event.session_id)

    def _fetch_audio_url_from_db(self, session_id: str) -> str | None:
        try:
            from database import get_session_audio_url
            import asyncio
            return asyncio.run(get_session_audio_url(session_id))
        except Exception:
            return None

    def run_sync(self) -> None:
        while True:
            msg = self.consumer.poll(timeout=1.0)
            if msg is None:
                continue
            self._process_message_sync(msg)


