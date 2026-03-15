from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.models import TokenPayload
from auth.rbac import get_current_user, require_permission
from database import get_db
from models import Session

router = APIRouter()


class SessionCreate(BaseModel):
    title: str
    language: str = "vi"


class SessionUpdate(BaseModel):
    title: str | None = None
    status: str | None = None


class SessionResponse(BaseModel):
    id: str
    user_id: str
    title: str
    status: str
    duration_s: int | None
    audio_url: str | None
    language: str
    created_at: str

    class Config:
        from_attributes = True


@router.get("/", response_model=list[SessionResponse])
async def list_sessions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    token: TokenPayload = Depends(require_permission("view_transcript")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Session)
        .where(Session.user_id == UUID(token.sub))
        .order_by(Session.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    sessions = result.scalars().all()
    return [
        SessionResponse(
            id=str(s.id),
            user_id=str(s.user_id),
            title=s.title,
            status=s.status,
            duration_s=s.duration_s,
            audio_url=s.audio_url,
            language=s.language,
            created_at=s.created_at.isoformat() if s.created_at else "",
        )
        for s in sessions
    ]


@router.post("/", response_model=SessionResponse)
async def create_session(
    body: SessionCreate,
    token: TokenPayload = Depends(require_permission("create_session")),
    db: AsyncSession = Depends(get_db),
):
    session = Session(
        user_id=UUID(token.sub),
        title=body.title,
        language=body.language,
        status="processing",
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return SessionResponse(
        id=str(session.id),
        user_id=str(session.user_id),
        title=session.title,
        status=session.status,
        duration_s=session.duration_s,
        audio_url=session.audio_url,
        language=session.language,
        created_at=session.created_at.isoformat() if session.created_at else "",
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: UUID,
    token: TokenPayload = Depends(require_permission("view_transcript")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == UUID(token.sub),
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionResponse(
        id=str(session.id),
        user_id=str(session.user_id),
        title=session.title,
        status=session.status,
        duration_s=session.duration_s,
        audio_url=session.audio_url,
        language=session.language,
        created_at=session.created_at.isoformat() if session.created_at else "",
    )


@router.patch("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: UUID,
    body: SessionUpdate,
    token: TokenPayload = Depends(require_permission("edit_transcript")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == UUID(token.sub),
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if body.title is not None:
        session.title = body.title
    if body.status is not None:
        session.status = body.status
    await db.commit()
    await db.refresh(session)
    return SessionResponse(
        id=str(session.id),
        user_id=str(session.user_id),
        title=session.title,
        status=session.status,
        duration_s=session.duration_s,
        audio_url=session.audio_url,
        language=session.language,
        created_at=session.created_at.isoformat() if session.created_at else "",
    )


@router.delete("/{session_id}")
async def delete_session(
    session_id: UUID,
    token: TokenPayload = Depends(require_permission("delete_session")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == UUID(token.sub),
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    await db.delete(session)
    await db.commit()
    return {"message": "Session deleted"}
