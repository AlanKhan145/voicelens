from enum import Enum

from fastapi import Depends, Header, HTTPException
from jose import JWTError
from redis.asyncio import Redis

from auth.jwt_handler import is_blacklisted, verify_access_token
from auth.models import TokenPayload
from dependencies import get_redis


class Role(str, Enum):
    VIEWER = "viewer"
    EDITOR = "editor"
    MANAGER = "manager"
    ADMIN = "admin"


PERMISSIONS: dict[str, list[Role]] = {
    "view_transcript": [Role.VIEWER, Role.EDITOR, Role.MANAGER, Role.ADMIN],
    "edit_transcript": [Role.EDITOR, Role.MANAGER, Role.ADMIN],
    "create_session": [Role.VIEWER, Role.EDITOR, Role.MANAGER, Role.ADMIN],
    "delete_session": [Role.MANAGER, Role.ADMIN],
    "manage_users": [Role.ADMIN],
    "system_config": [Role.ADMIN],
    "view_audit_log": [Role.ADMIN],
}


async def get_current_user(
    authorization: str | None = Header(None, alias="Authorization"),
    redis: Redis = Depends(get_redis),
) -> TokenPayload:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    token_str = authorization[7:]
    try:
        payload = verify_access_token(token_str)
        if await is_blacklisted(payload.jti, redis):
            raise HTTPException(status_code=401, detail="Token has been revoked")
        return payload
    except (ValueError, JWTError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def require_permission(permission: str):
    async def checker(
        token: TokenPayload = Depends(get_current_user),
    ) -> TokenPayload:
        if permission not in PERMISSIONS:
            raise HTTPException(status_code=500, detail=f"Unknown permission: {permission}")
        try:
            role = Role(token.role)
        except ValueError:
            raise HTTPException(status_code=403, detail="Invalid role")
        if role not in PERMISSIONS[permission]:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return token

    return checker
