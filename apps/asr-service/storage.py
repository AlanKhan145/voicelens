import io
import tempfile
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

    def download_to_file(self, object_key: str, local_path: Path) -> None:
        """Stream download from MinIO to local file."""
        response = self._client.get_object(self._bucket, object_key)
        with open(local_path, "wb") as f:
            for chunk in response.stream(32 * 1024):
                f.write(chunk)
        response.close()
        response.release_conn()


def parse_audio_url(audio_url: str) -> str:
    """Extract object key from audio_url (bucket/obj_key format)."""
    url = audio_url.lstrip("/")
    parts = url.split("/", 1)
    return parts[1] if len(parts) > 1 else url


_storage: Storage | None = None


def get_storage() -> Storage:
    global _storage
    if _storage is None:
        _storage = Storage()
    return _storage
