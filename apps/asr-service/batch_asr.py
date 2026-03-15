import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from confluent_kafka import KafkaError

from database import update_session_status
from kafka_consumer import create_consumer
from kafka_producer import get_kafka_producer
from models import Session
from schemas import CompleteTranscriptEvent, UploadJobEvent, WordTimestamp
from storage import get_storage, parse_audio_url
from whisper_engine import get_whisper_engine


def _process_upload_job(job: UploadJobEvent) -> None:
    storage = get_storage()
    engine = get_whisper_engine("batch")
    publisher = get_kafka_producer()

    suffix = Path(job.audio_url).suffix or ".wav"
    temp_path = Path(tempfile.gettempdir()) / f"asr_{job.session_id}{suffix}"
    try:
        object_key = parse_audio_url(job.audio_url)
        storage.download_to_file(object_key, temp_path)

        data, sr = sf.read(str(temp_path), dtype="float32")
        if len(data.shape) > 1:
            data = np.mean(data, axis=1)
        if sr != 16000:
            import librosa
            data = librosa.resample(data.astype(np.float64), orig_sr=sr, target_sr=16000)
            data = data.astype(np.float32)

        lang = job.language or None
        if lang and len(lang) == 2:
            lang = lang
        else:
            lang = None

        segments, info = engine.model.transcribe(
            data,
            word_timestamps=True,
            vad_filter=True,
            language=lang,
            beam_size=5,
            best_of=5,
            temperature=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
            condition_on_previous_text=True,
            compression_ratio_threshold=2.4,
            log_prob_threshold=-1.0,
            no_speech_threshold=0.6,
        )

        words: list[WordTimestamp] = []
        full_text_parts: list[str] = []
        for segment in segments:
            if segment.words:
                for word in segment.words:
                    w = word.word.strip() if word.word else ""
                    if w:
                        words.append(
                            WordTimestamp(
                                word=w,
                                start_ms=int((word.start or 0) * 1000),
                                end_ms=int((word.end or 0) * 1000),
                                confidence=getattr(word, "probability", None),
                            )
                        )
                        full_text_parts.append(w)
            elif segment.text:
                full_text_parts.append(segment.text.strip())

        full_text = " ".join(full_text_parts)
        try:
            from deepmultilingualpunctuation import PunctuationModel
            punct_model = PunctuationModel()
            full_text = punct_model.restore(full_text)
        except ImportError:
            pass

        lang_detected = getattr(info, "language", job.language or "en") or "en"

        event = CompleteTranscriptEvent(
            session_id=job.session_id,
            words=words,
            language_detected=lang_detected,
            full_text=full_text,
            audio_url=job.audio_url,
        )
        publisher.publish_complete_transcript(event)

    except Exception as e:
        import asyncio
        import logging
        logging.getLogger(__name__).exception("Batch ASR failed: %s", e)
        asyncio.run(update_session_status(job.session_id, "failed"))
        raise
    finally:
        if temp_path.exists():
            temp_path.unlink(missing_ok=True)

    import asyncio
    asyncio.run(update_session_status(job.session_id, "done"))


class BatchASRConsumer:
    def __init__(self) -> None:
        self.consumer = create_consumer(
            "asr-batch-group",
            ["jobs.upload"],
            auto_offset_reset="earliest",
        )

    def run_sync(self) -> None:
        import asyncio
        import logging
        logger = logging.getLogger(__name__)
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
                job = UploadJobEvent.model_validate_json(msg.value().decode())
                _process_upload_job(job)
            except Exception as e:
                logger.exception("Batch ASR job failed: %s", e)
