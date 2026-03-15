"""
Unit tests for Whisper ASR engine.
"""
import numpy as np
import pytest


class TestWhisperEngine:
    """Tests for WhisperEngine."""

    def test_model_loads_correctly(self):
        from whisper_engine import WhisperEngine
        engine = WhisperEngine(mode="streaming")
        assert engine.model is not None
        assert engine.mode == "streaming"

    @pytest.mark.skip(reason="Requires sample_speech fixture; use sample_audio_16khz for CI")
    def test_streaming_returns_words_with_timestamps(self, sample_audio_speech):
        from whisper_engine import WhisperEngine
        engine = WhisperEngine(mode="streaming")
        audio_np, _ = sample_audio_speech
        words, lang = engine.transcribe_chunk(audio_np)

        assert len(words) > 0
        assert all(hasattr(w, "word") for w in words)
        assert all(hasattr(w, "start_ms") for w in words)
        assert all(w.start_ms < w.end_ms for w in words)
        # confidence can be None in ASR schemas
        for w in words:
            if w.confidence is not None:
                assert 0 <= w.confidence <= 1
        assert lang in ["vi", "en", "zh", "ja", "ko", "en"]  # Whisper lang codes

    @pytest.mark.skip(reason="Requires sample_speech fixture")
    def test_confidence_scores_in_range(self, sample_audio_speech):
        from whisper_engine import WhisperEngine
        engine = WhisperEngine(mode="streaming")
        audio_np, _ = sample_audio_speech
        words, _ = engine.transcribe_chunk(audio_np)
        for word in words:
            if word.confidence is not None:
                assert 0.0 <= word.confidence <= 1.0, (
                    f"Confidence {word.confidence} out of range for word '{word.word}'"
                )

    def test_silent_audio_returns_few_words(self, sample_audio_16khz):
        """Silent/near-silent audio with VAD should produce minimal transcription."""
        from whisper_engine import WhisperEngine
        engine = WhisperEngine(mode="streaming")
        words, _ = engine.transcribe_chunk(sample_audio_16khz)
        # VAD filters silence; expect few or no words
        assert len(words) < 20, "Near-silent audio should produce minimal transcription"
