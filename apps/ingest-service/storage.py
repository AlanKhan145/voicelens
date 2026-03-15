import io
import uuid
from pathlib import Path

from minio import Minio

from config import get_settings


class Storage:
    def __init__(self) -> None:
        settings = get_settings()
        self._client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=False,
        )
        self._bucket = settings.MINIO_BUCKET_AUDIO

    def ensure_bucket(self) -> None:
        if not self._client.bucket_exists(self._bucket):
            self._client.make_bucket(self._bucket)

    def upload_audio(
        self,
        data: bytes,
        user_id: str,
        session_id: str,
        filename: str,
        content_type: str = "audio/wav",
    ) -> str:
        self.ensure_bucket()
        key = f"{user_id}/{session_id}/{filename}"
        self._client.put_object(
            self._bucket,
            key,
            io.BytesIO(data),
            length=len(data),
            content_type=content_type,
        )
        return f"{self._bucket}/{key}"

    def get_presigned_url(self, object_key: str, expires_seconds: int = 3600) -> str:
        return self._client.presigned_get_object(
            self._bucket, object_key, expires=expires_seconds
        )


_storage: Storage | None = None


def get_storage() -> Storage:
    global _storage
    if _storage is None:
        _storage = Storage()
    return _storage
