import asyncio
import base64
import logging
import time
from uuid import UUID

import numpy as np
import opuslib
from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy import select

from audio_processor import get_audio_processor
from database import async_session_maker
from jwt_validator import verify_token
from kafka_producer import get_kafka_producer
from models import Session
from schemas import AudioChunkEvent, SessionEndEvent

logger = logging.getLogger(__name__)

CHUNK_MIN_BYTES = 100
CHUNK_MAX_BYTES = 64 * 1024
OPUS_HEADER = b"OpusHead"
SAMPLE_RATE = 16000
CHANNELS = 1


def _decode_opus_to_pcm(data: bytes) -> np.ndarray:
    dec = opuslib.Decoder(16000, 1)
    max_samples = 960
    try:
        pcm = dec.decode(data, max_samples)
        return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    except Exception:
        return np.array([], dtype=np.float32)


def _is_opus(data: bytes) -> bool:
    if len(data) < 1:
        return False
    if data[:4] == b"OggS":
        return True
    if len(data) >= 8 and b"Opus" in data[:20]:
        return True
    toc = data[0]
    return (toc & 0xF0) in (0x80, 0x90, 0xA0, 0xB0, 0xC0)


def _ensure_mono_16k(audio_np: np.ndarray, orig_sr: int, orig_channels: int) -> np.ndarray:
    if orig_channels > 1:
        audio_np = np.mean(audio_np.reshape(-1, orig_channels), axis=1)
    if orig_sr != SAMPLE_RATE:
        import librosa
        audio_np = librosa.resample(
            audio_np.astype(np.float64),
            orig_sr=orig_sr,
            target_sr=SAMPLE_RATE,
        ).astype(np.float32)
    return audio_np


async def get_or_create_session(
    session_id: str, user_id: str
) -> tuple[str, bool]:
    """Returns (session_id, created)."""
    try:
        sid = UUID(session_id)
    except ValueError:
        import uuid
        sid = uuid.uuid4()

    async with async_session_maker() as db:
        result = await db.execute(
            select(Session).where(
                Session.id == sid,
                Session.user_id == UUID(user_id),
            )
        )
        session = result.scalar_one_or_none()
        if session:
            return str(session.id), False
        session = Session(
            id=sid,
            user_id=UUID(user_id),
            title="Streaming session",
            status="processing",
        )
        db.add(session)
        await db.commit()
        return str(session.id), True


async def handle_websocket(websocket: WebSocket, session_id: str) -> None:
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    try:
        payload = verify_token(token)
    except ValueError:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    sess_id, _ = await get_or_create_session(session_id, user_id)
    await websocket.accept()
    await websocket.send_json({"type": "connected", "session_id": sess_id})

    processor = get_audio_processor()
    kafka = get_kafka_producer()
    chunk_counter = 0
    total_samples = 0
    start_time = time.time()

    try:
        while True:
            data = await websocket.receive_bytes()
            if len(data) < CHUNK_MIN_BYTES:
                continue
            if len(data) > CHUNK_MAX_BYTES:
                continue

            if _is_opus(data):
                audio_np = _decode_opus_to_pcm(data)
            else:
                audio_np = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
                audio_np = _ensure_mono_16k(audio_np, SAMPLE_RATE, 1)

            segments = processor.detect_speech_segments(audio_np)
            if not segments:
                continue

            combined = np.concatenate(
                [audio_np[s:e] for s, e in segments]
            )
            if len(combined) < 100:
                continue

            normalized = processor.normalize_loudness(combined)
            chunks = processor.chunk_with_overlap(normalized, chunk_s=30, overlap_s=0.5)

            for ch in chunks:
                if len(ch) < 16000 * 2:
                    continue
                b64 = base64.b64encode(ch.astype(np.float32).tobytes()).decode()
                chunk_counter += 1
                event = AudioChunkEvent(
                    session_id=sess_id,
                    chunk_id=chunk_counter,
                    data=b64,
                    sample_rate=SAMPLE_RATE,
                    channels=CHANNELS,
                )
                kafka.publish_audio_chunk(sess_id, event)
                await websocket.send_json({"type": "ack", "chunk_id": chunk_counter})

            total_samples += len(audio_np)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.exception("WebSocket error: %s", e)
    finally:
        duration_s = time.time() - start_time
        kafka.publish_session_end(
            SessionEndEvent(
                session_id=sess_id,
                user_id=user_id,
                total_chunks=chunk_counter,
                duration_s=duration_s,
            )
        )
        kafka.flush()

        async with async_session_maker() as db:
            result = await db.execute(select(Session).where(Session.id == UUID(sess_id)))
            session = result.scalar_one_or_none()
            if session:
                session.status = "processing"
                session.duration_s = int(duration_s)
                await db.commit()

        logger.info("Session %s ended: %d chunks, %.1fs", sess_id, chunk_counter, duration_s)
