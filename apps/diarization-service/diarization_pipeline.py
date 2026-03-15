import os
from typing import List

import torch
from pyannote.audio import Pipeline

from schemas import DiarizationSegment

_pipeline: "DiarizationPipeline | None" = None


class DiarizationPipeline:
    def __init__(self) -> None:
        token = os.getenv("HUGGINGFACE_TOKEN") or os.getenv("HF_TOKEN")
        if not token:
            raise ValueError("HUGGINGFACE_TOKEN or HF_TOKEN env var required")
        self.diarization_pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            use_auth_token=token,
        )
        if torch.cuda.is_available():
            self.diarization_pipeline.to(torch.device("cuda"))

    def diarize(
        self, audio_path: str, num_speakers: int | None = None
    ) -> list[DiarizationSegment]:
        diarization = self.diarization_pipeline(
            audio_path,
            num_speakers=num_speakers,
            min_speakers=1,
            max_speakers=8,
        )
        segments: list[DiarizationSegment] = []
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            segments.append(
                DiarizationSegment(
                    speaker_id=speaker,
                    start_ms=int(turn.start * 1000),
                    end_ms=int(turn.end * 1000),
                )
            )
        speaker_map: dict[str, str] = {}
        counter = 1
        for seg in segments:
            if seg.speaker_id not in speaker_map:
                speaker_map[seg.speaker_id] = f"S{counter}"
                counter += 1
        for seg in segments:
            seg.speaker_id = speaker_map[seg.speaker_id]
        return segments


def get_diarization_pipeline() -> DiarizationPipeline:
    global _pipeline
    if _pipeline is None:
        _pipeline = DiarizationPipeline()
    return _pipeline
