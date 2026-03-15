"""
Pytest configuration and shared fixtures for Voice Lens.
"""
import os
import sys
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

# Add project root and app paths (folder names use hyphen; add for direct imports)
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "apps" / "asr-service"))
sys.path.insert(0, str(ROOT / "apps" / "nlp-service"))

# Testcontainers - optional, skip integration if not installed
try:
    from testcontainers.postgres import PostgresContainer
except ImportError:
    PostgresContainer = None

try:
    from testcontainers.kafka import KafkaContainer
except ImportError:
    try:
        from testcontainers.core.generic import DockerContainer as KafkaContainer
    except ImportError:
        KafkaContainer = None

try:
    from testcontainers.elasticsearch import ElasticsearchContainer
except ImportError:
    ElasticsearchContainer = None


@pytest.fixture(scope="session")
def test_settings():
    """Override env for tests."""
    return {
        "DATABASE_URL": "postgresql+asyncpg://voicelens:voicelens_dev@localhost:5432/voice_lens_test",
        "REDIS_URL": "redis://localhost:6379/1",
        "JWT_PRIVATE_KEY": os.getenv("JWT_PRIVATE_KEY", ""),
        "JWT_PUBLIC_KEY": os.getenv("JWT_PUBLIC_KEY", ""),
    }


@pytest.fixture(scope="session")
def postgres_container():
    """Session-scoped Postgres container. Requires testcontainers[postgres]."""
    if PostgresContainer is None:
        pytest.skip("testcontainers not installed")
    with PostgresContainer("postgres:16-alpine", username="voicelens", password="voicelens_dev", dbname="voice_lens_test") as pg:
        yield pg


@pytest.fixture(scope="session")
def kafka_container():
    """Session-scoped Kafka container. Requires testcontainers[kafka]."""
    if KafkaContainer is None:
        pytest.skip("testcontainers[kafka] not installed")
    with KafkaContainer() as kafka:
        yield kafka


@pytest.fixture(scope="session")
def elasticsearch_container():
    """Session-scoped Elasticsearch container."""
    if ElasticsearchContainer is None:
        pytest.skip("testcontainers[elasticsearch] not installed")
    with ElasticsearchContainer("docker.elastic.co/elasticsearch/elasticsearch:8.11.0") as es:
        yield es


@pytest_asyncio.fixture
async def api_client(test_settings):
    """Async HTTP client for API Gateway. Requires api-gateway deps."""
    # Apply test env before import
    for k, v in test_settings.items():
        if v:
            os.environ[k] = v

    sys.path.insert(0, str(ROOT / "apps" / "api-gateway"))
    try:
        from main import app
    except ImportError as e:
        pytest.skip(f"Could not import api-gateway app: {e}")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def sample_audio_16khz():
    """30 second silent/near-silent audio at 16kHz for testing."""
    import numpy as np
    sr = 16000
    duration = 30
    # Low-amplitude noise at ~-40dB
    rng = np.random.default_rng(42)
    audio = rng.normal(0, 0.001, sr * duration).astype(np.float32)
    return audio


@pytest.fixture
def sample_audio_speech():
    """Load test WAV file with speech. Skips if file not found."""
    import numpy as np
    fixture_path = ROOT / "tests" / "fixtures" / "sample_speech_vi_30s.wav"
    if not fixture_path.exists():
        pytest.skip(
            f"Fixture not found: {fixture_path}. "
            "Add a 30s WAV file for speech tests."
        )
    try:
        import soundfile as sf
        audio, sr = sf.read(str(fixture_path))
        return (audio.astype(np.float32), sr)
    except ImportError:
        pytest.skip("soundfile not installed")


def _make_wav_bytes(duration_s: int) -> bytes:
    import io
    import wave
    sr = 16000
    n_samples = sr * duration_s
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"\x00\x00" * n_samples)
    return buf.getvalue()


@pytest.fixture
def test_audio_file():
    """Minimal WAV file (2s) for upload tests."""
    return _make_wav_bytes(2)


@pytest.fixture
def short_audio_file():
    """Short WAV (5s) for pipeline tests."""
    return _make_wav_bytes(5)
