from collections.abc import AsyncGenerator
from uuid import UUID

from sqlalchemy import update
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


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    if async_session_maker is None:
        raise RuntimeError("Database not initialized")
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def update_session_status(
    session_id: str, status: str, audio_url: str | None = None
) -> None:
    from models import Session

    if async_session_maker is None:
        return
    async with async_session_maker() as db:
        values: dict = {"status": status}
        if audio_url is not None:
            values["audio_url"] = audio_url
        stmt = update(Session).where(Session.id == UUID(session_id)).values(**values)
        await db.execute(stmt)
        await db.commit()


async def close_db() -> None:
    global engine
    if engine:
        await engine.dispose()
        engine = None
