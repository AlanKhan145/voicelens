import base64
from typing import Literal

import numpy as np
import torch
from faster_whisper import WhisperModel

from config import get_settings
from schemas import PartialTranscriptEvent, WordTimestamp

STREAMING_MODEL_SIZE = "small"
BATCH_MODEL_SIZE = "large-v3"

_streaming_engine: "WhisperEngine | None" = None
_batch_engine: "WhisperEngine | None" = None


class WhisperEngine:
    def __init__(self, mode: Literal["streaming", "batch"]) -> None:
        settings = get_settings()
        device = "cuda" if torch.cuda.is_available() else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
        model_size = STREAMING_MODEL_SIZE if mode == "streaming" else BATCH_MODEL_SIZE
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
            download_root=settings.MODELS_ROOT,
            num_workers=4,
        )
        self.mode = mode

    def transcribe_chunk(
        self, audio_np: np.ndarray, language: str | None = None
    ) -> tuple[list[WordTimestamp], str]:
        """Transcribe a single audio chunk (e.g. 30s)."""
        beam_size = 5 if self.mode == "batch" else 1
        best_of = 5 if self.mode == "batch" else 1
        segments, info = self.model.transcribe(
            audio_np,
            word_timestamps=True,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500},
            language=language,
            beam_size=beam_size,
            best_of=best_of,
        )
        words: list[WordTimestamp] = []
        for segment in segments:
            if segment.words:
                for word in segment.words:
                    words.append(
                        WordTimestamp(
                            word=word.word.strip() if word.word else "",
                            start_ms=int((word.start or 0) * 1000),
                            end_ms=int((word.end or 0) * 1000),
                            confidence=getattr(word, "probability", None),
                        )
                    )
        lang = getattr(info, "language", "en") or "en"
        return words, lang

    def transcribe_streaming(
        self, audio_chunk_b64: str, session_id: str = "", chunk_id: int = 0
    ) -> PartialTranscriptEvent:
        """Streaming inference – called per chunk."""
        audio_bytes = base64.b64decode(audio_chunk_b64)
        try:
            audio_np = np.frombuffer(audio_bytes, dtype=np.float32)
        except (ValueError, TypeError):
            audio_np = (
                np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            )
        if len(audio_np) == 0:
            return PartialTranscriptEvent(
                session_id=session_id,
                chunk_id=chunk_id,
                words=[],
                language_detected="",
                is_final=False,
            )
        words, lang = self.transcribe_chunk(audio_np)
        return PartialTranscriptEvent(
            session_id=session_id,
            chunk_id=chunk_id,
            words=words,
            language_detected=lang,
            is_final=False,
        )


def get_whisper_engine(mode: Literal["streaming", "batch"]) -> WhisperEngine:
    global _streaming_engine, _batch_engine
    if mode == "streaming":
        if _streaming_engine is None:
            _streaming_engine = WhisperEngine(mode="streaming")
        return _streaming_engine
    else:
        if _batch_engine is None:
            _batch_engine = WhisperEngine(mode="batch")
        return _batch_engine
