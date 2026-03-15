from schemas import DiarizationSegment, TranscriptSegment, WordTimestamp


def find_speaker_at_time(
    segments: list[DiarizationSegment], time_ms: float
) -> str:
    for seg in segments:
        if seg.start_ms <= time_ms <= seg.end_ms:
            return seg.speaker_id
    if not segments:
        return "S1"
    nearest = min(
        segments,
        key=lambda s: min(
            abs(s.start_ms - time_ms),
            abs(s.end_ms - time_ms),
        ),
    )
    return nearest.speaker_id


def align_with_transcript(
    diarization_segments: list[DiarizationSegment],
    words: list[WordTimestamp],
) -> list[TranscriptSegment]:
    result: list[TranscriptSegment] = []
    current_speaker: str | None = None
    current_text_words: list[WordTimestamp] = []
    current_start: int | None = None
    current_end: int | None = None

    for word in sorted(words, key=lambda w: w.start_ms):
        word_mid = (word.start_ms + word.end_ms) / 2
        speaker = find_speaker_at_time(diarization_segments, word_mid)

        if speaker != current_speaker:
            if current_speaker is not None and current_text_words:
                result.append(
                    TranscriptSegment(
                        speaker_id=current_speaker,
                        start_ms=current_start or 0,
                        end_ms=current_end or 0,
                        text=" ".join(w.word for w in current_text_words),
                        words=current_text_words,
                    )
                )
            current_speaker = speaker
            current_text_words = [word]
            current_start = word.start_ms
            current_end = word.end_ms
        else:
            current_text_words.append(word)
            current_end = word.end_ms

    if current_speaker and current_text_words:
        result.append(
            TranscriptSegment(
                speaker_id=current_speaker,
                start_ms=current_start or 0,
                end_ms=current_end or 0,
                text=" ".join(w.word for w in current_text_words),
                words=current_text_words,
            )
        )
    return result
