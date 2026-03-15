import asyncio
import logging
from confluent_kafka import KafkaError

from kafka_consumer import create_consumer
from kafka_producer import get_kafka_producer
from schemas import AudioChunkEvent, PartialTranscriptEvent
from whisper_engine import get_whisper_engine

logger = logging.getLogger(__name__)


class StreamingASRConsumer:
    def __init__(self) -> None:
        self.consumer = create_consumer(
            "asr-streaming-group",
            ["audio.raw"],
            auto_offset_reset="latest",
        )
        self.engine = get_whisper_engine("streaming")
        self.publisher = get_kafka_producer()
        self.chunk_buffers: dict[str, dict[int, AudioChunkEvent]] = {}
        self.next_expected: dict[str, int] = {}

    def _process_message_sync(self, msg) -> bool:
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                return True
            logger.error("Consumer error: %s", msg.error())
            return True
        try:
            chunk = AudioChunkEvent.model_validate_json(msg.value().decode())
        except Exception as e:
            logger.warning("Invalid message: %s", e)
            return True
        session_id = chunk.session_id
        if session_id not in self.chunk_buffers:
            self.chunk_buffers[session_id] = {}
            self.next_expected[session_id] = 0
        self.chunk_buffers[session_id][chunk.chunk_id] = chunk
        while self.next_expected[session_id] in self.chunk_buffers[session_id]:
            seq = self.next_expected[session_id]
            ready = self.chunk_buffers[session_id].pop(seq)
            result = self.engine.transcribe_streaming(
                ready.data,
                session_id=ready.session_id,
                chunk_id=ready.chunk_id,
            )
            self.publisher.publish_partial_transcript(result)
            self.next_expected[session_id] += 1
        return True

    async def run(self) -> None:
        while True:
            msg = self.consumer.poll(timeout=0.1)
            if msg is None:
                await asyncio.sleep(0.01)
                continue
            await asyncio.to_thread(self._process_message_sync, msg)
