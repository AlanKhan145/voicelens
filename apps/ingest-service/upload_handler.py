import io
import tempfile
import uuid
from pathlib import Path
from typing import Optional

import ffmpeg
import magic
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from jwt_validator import verify_token
from kafka_producer import get_kafka_producer
from models import Session
from schemas import UploadJobEvent
from storage import get_storage

router = APIRouter()

ALLOWED_MIME_TYPES = {
    "audio/mpeg",
    "audio/mp3",
    "audio/wav",
    "audio/x-wav",
    "audio/x-m4a",
    "audio/mp4",
    "audio/flac",
    "audio/ogg",
    "video/mp4",
    "video/x-matroska",
    "video/quicktime",
}
MAX_FILE_SIZE = 2 * 1024 * 1024 * 1024


async def get_user_id(request: Request) -> str:
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization")
    try:
        payload = verify_token(auth[7:])
        uid = payload.get("sub")
        if not uid:
            raise HTTPException(status_code=401, detail="Invalid token")
        return uid
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.post("/upload")
async def upload_audio(
    request: Request,
    file: UploadFile = File(...),
    title: str = Form("Untitled"),
    language: str = Form("vi"),
    description: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    user_id = await get_user_id(request)

    content = await file.read(512)
    await file.seek(0)
    mime = magic.from_buffer(content, mime=True)
    if mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail=f"Unsupported media type: {mime}")

    size = 0
    suffix = Path(file.filename or "file").suffix
    temp_path = Path(tempfile.gettempdir()) / f"upload_{uuid.uuid4()}{suffix}"
    try:
        with open(temp_path, "wb") as f:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_FILE_SIZE:
                    raise HTTPException(status_code=413, detail="File too large")
                f.write(chunk)

        wav_path = temp_path.with_suffix(".wav")
        is_video = mime.startswith("video/")
        if is_video:
            (
                ffmpeg.input(str(temp_path))
                .output(str(wav_path), vn=True, ar=16000, ac=1, acodec="pcm_s16le")
                .overwrite_output()
                .run(quiet=True)
            )
            with open(wav_path, "rb") as f:
                audio_data = f.read()
        else:
            try:
                (
                    ffmpeg.input(str(temp_path))
                    .output(str(wav_path), ar=16000, ac=1, acodec="pcm_s16le")
                    .overwrite_output()
                    .run(quiet=True)
                )
                with open(wav_path, "rb") as f:
                    audio_data = f.read()
            except ffmpeg.Error:
                with open(temp_path, "rb") as f:
                    audio_data = f.read()

        storage = get_storage()
        session_id = str(uuid.uuid4())
        filename = file.filename or "audio"
        object_key = f"{user_id}/{session_id}/{Path(filename).stem}.wav"
        storage.ensure_bucket()
        storage._client.put_object(
            storage._bucket,
            object_key,
            io.BytesIO(audio_data),
            length=len(audio_data),
            content_type="audio/wav",
        )
        audio_url = f"{storage._bucket}/{object_key}"

        session = Session(
            id=uuid.UUID(session_id),
            user_id=uuid.UUID(user_id),
            title=title,
            status="processing",
            audio_url=audio_url,
            language=language,
        )
        db.add(session)
        await db.flush()

        job_id = str(uuid.uuid4())
        kafka = get_kafka_producer()
        kafka.publish_upload_job(
            UploadJobEvent(
                session_id=session_id,
                user_id=user_id,
                job_id=job_id,
                audio_url=audio_url,
                language=language,
                title=title,
            )
        )

        estimated_duration_s = max(1, len(audio_data) // 32000)

        return {
            "session_id": session_id,
            "job_id": job_id,
            "status": "processing",
            "estimated_duration_s": estimated_duration_s,
            "message": "File uploaded. Processing started.",
        }
    finally:
        if temp_path.exists():
            temp_path.unlink(missing_ok=True)
        wav_p = temp_path.with_suffix(".wav")
        if wav_p.exists():
            wav_p.unlink(missing_ok=True)
