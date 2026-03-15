import numpy as np
import torch

SAMPLE_RATE = 16000
FRAME_DURATION_MS = 30
VAD_THRESHOLD = 0.5
MARGIN_SAMPLES = int(0.2 * 16000)
MIN_SEGMENT_SAMPLES = int(0.5 * 16000)


class AudioProcessor:
    def __init__(self) -> None:
        self.vad_model, _ = torch.hub.load(
            repo_or_dir="snakers4/silero-vad",
            model="silero_vad",
            force_reload=False,
            trust_repo=True,
        )
        self.vad_model.eval()
        self.SAMPLE_RATE = SAMPLE_RATE
        self.FRAME_DURATION_MS = FRAME_DURATION_MS
        self.VAD_THRESHOLD = VAD_THRESHOLD
        self.MARGIN_SAMPLES = MARGIN_SAMPLES
        self.MIN_SEGMENT_SAMPLES = MIN_SEGMENT_SAMPLES

    def detect_speech_segments(
        self, audio_np: np.ndarray
    ) -> list[tuple[int, int]]:
        """Returns list of (start_sample, end_sample) for speech segments."""
        frame_size = int(
            self.SAMPLE_RATE * self.FRAME_DURATION_MS / 1000
        )
        segments: list[tuple[int, int]] = []
        current_start: int | None = None

        step = max(1, frame_size // 3)
        for i in range(0, len(audio_np) - frame_size, step):
            frame = audio_np[i : i + frame_size].astype(np.float32)
            if len(frame) < frame_size:
                break
            frame_tensor = torch.from_numpy(frame)
            with torch.no_grad():
                prob = self.vad_model(frame_tensor, self.SAMPLE_RATE).item()

            if prob > self.VAD_THRESHOLD and current_start is None:
                current_start = max(0, i - self.MARGIN_SAMPLES)
            elif prob <= self.VAD_THRESHOLD and current_start is not None:
                end = min(len(audio_np), i + frame_size + self.MARGIN_SAMPLES)
                if (end - current_start) >= self.MIN_SEGMENT_SAMPLES:
                    segments.append((current_start, end))
                current_start = None

        if current_start is not None:
            segments.append((current_start, len(audio_np)))

        return segments

    def normalize_loudness(self, audio_np: np.ndarray) -> np.ndarray:
        """Normalize to -23 LUFS (EBU R128) using RMS approximation."""
        rms = np.sqrt(np.mean(audio_np.astype(np.float64) ** 2))
        if rms < 1e-8:
            return audio_np
        target_rms = 10 ** (-23 / 20)
        return (audio_np.astype(np.float64) * (target_rms / rms)).astype(
            np.float32
        )

    def chunk_with_overlap(
        self,
        audio_np: np.ndarray,
        chunk_s: float = 30,
        overlap_s: float = 0.5,
    ) -> list[np.ndarray]:
        chunk_samples = int(chunk_s * self.SAMPLE_RATE)
        overlap_samples = int(overlap_s * self.SAMPLE_RATE)
        chunks: list[np.ndarray] = []
        start = 0
        while start < len(audio_np):
            end = min(start + chunk_samples, len(audio_np))
            chunks.append(audio_np[start:end])
            start += chunk_samples - overlap_samples
        return chunks


_audio_processor: AudioProcessor | None = None


def get_audio_processor() -> AudioProcessor:
    global _audio_processor
    if _audio_processor is None:
        _audio_processor = AudioProcessor()
    return _audio_processor
