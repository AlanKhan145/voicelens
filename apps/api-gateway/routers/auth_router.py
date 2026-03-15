from uuid import UUID

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.jwt_handler import (
    add_to_blacklist,
    create_access_token,
    create_refresh_token,
    delete_refresh_token,
    rotate_refresh_token,
    verify_refresh_token,
)
from auth.models import LoginRequest, RegisterRequest, TokenPayload, UserResponse
from auth.rbac import get_current_user
from database import get_db
from dependencies import get_redis
from models import User, Workspace

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

REFRESH_TOKEN_COOKIE = "refresh_token"
COOKIE_OPTIONS = {"httponly": True, "samesite": "strict", "path": "/auth"}


@router.post("/login")
async def login(
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account is disabled")
    if not pwd_context.verify(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token(
        {"user_id": str(user.id), "email": user.email, "role": user.role}
    )
    refresh_token = await create_refresh_token(str(user.id), redis)
    response.set_cookie(
        REFRESH_TOKEN_COOKIE,
        refresh_token,
        max_age=30 * 24 * 3600,
        **COOKIE_OPTIONS,
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            role=user.role,
        ),
    }


@router.post("/refresh")
async def refresh(
    response: Response,
    refresh_token: str | None = Cookie(None, alias=REFRESH_TOKEN_COOKIE),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Missing refresh token")

    user_id = await verify_refresh_token(refresh_token, redis)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    result = await db.execute(select(User).where(User.id == UUID(user_id)))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")

    new_access, new_refresh = await rotate_refresh_token(
        refresh_token,
        redis,
        {"user_id": user_id, "email": user.email, "role": user.role},
    )
    response.set_cookie(
        REFRESH_TOKEN_COOKIE,
        new_refresh,
        max_age=30 * 24 * 3600,
        **COOKIE_OPTIONS,
    )
    return {"access_token": new_access, "token_type": "bearer"}


@router.post("/logout")
async def logout(
    response: Response,
    token: TokenPayload = Depends(get_current_user),
    refresh_token: str | None = Cookie(None, alias=REFRESH_TOKEN_COOKIE),
    redis=Depends(get_redis),
):
    if refresh_token:
        await delete_refresh_token(refresh_token, redis)
    if token.jti:
        await add_to_blacklist(token.jti, token.exp, redis)
    response.delete_cookie(REFRESH_TOKEN_COOKIE, path="/auth")
    return {"message": "Logged out successfully"}


@router.post("/register")
async def register(
    body: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    result = await db.execute(select(User).where(User.email == body.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=body.email,
        hashed_password=pwd_context.hash(body.password),
        full_name=body.full_name,
        role="viewer",
    )
    db.add(user)
    await db.flush()
    workspace = Workspace(name=body.workspace_name, owner_id=user.id)
    db.add(workspace)
    await db.commit()
    await db.refresh(user)

    access_token = create_access_token(
        {"user_id": str(user.id), "email": user.email, "role": user.role}
    )
    refresh_token = await create_refresh_token(str(user.id), redis)
    response.set_cookie(
        REFRESH_TOKEN_COOKIE,
        refresh_token,
        max_age=30 * 24 * 3600,
        **COOKIE_OPTIONS,
    )
    return {
        "user": UserResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            role=user.role,
        ),
        "access_token": access_token,
        "token_type": "bearer",
    }
