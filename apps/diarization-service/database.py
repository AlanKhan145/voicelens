from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import get_settings

engine = None
async_session_maker = None


async def init_db() -> None:
    global engine, async_session_maker
    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL, pool_pre_ping=True)
    async_session_maker = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )


async def get_session_audio_url(session_id: str) -> str | None:
    from models import Session

    if async_session_maker is None:
        return None
    try:
        sid = UUID(session_id)
    except ValueError:
        return None
    async with async_session_maker() as db:
        result = await db.execute(select(Session.audio_url).where(Session.id == sid))
        row = result.scalar_one_or_none()
        return row[0] if row and row[0] else None
