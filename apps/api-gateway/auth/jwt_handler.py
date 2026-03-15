import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt

from auth.models import TokenPayload
from config import get_settings

JWT_ALGORITHM = "RS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 30
REFRESH_TOKEN_PREFIX = "refresh:"
JWT_BLACKLIST_PREFIX = "jwt_blacklist:"


def _get_rsa_keys() -> tuple[str, str]:
    settings = get_settings()
    if settings.JWT_PRIVATE_KEY and settings.JWT_PUBLIC_KEY:
        return settings.JWT_PRIVATE_KEY, settings.JWT_PUBLIC_KEY
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    public_pem = key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return private_pem, public_pem


_PRIVATE_KEY, _PUBLIC_KEY = _get_rsa_keys()


def create_access_token(data: dict[str, Any]) -> str:
    jti = secrets.token_urlsafe(16)
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(data["user_id"]),
        "email": data["email"],
        "role": data["role"],
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": jti,
    }
    return jwt.encode(payload, _PRIVATE_KEY, algorithm=JWT_ALGORITHM)


async def create_refresh_token(user_id: str, redis_client: Any) -> str:
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    key = f"{REFRESH_TOKEN_PREFIX}{token_hash}"
    ttl = REFRESH_TOKEN_EXPIRE_DAYS * 24 * 3600
    await redis_client.setex(key, ttl, str(user_id))
    return token


async def verify_refresh_token(token: str, redis_client: Any) -> str | None:
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    key = f"{REFRESH_TOKEN_PREFIX}{token_hash}"
    user_id = await redis_client.get(key)
    return str(user_id) if user_id else None


async def delete_refresh_token(token: str, redis_client: Any) -> None:
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    key = f"{REFRESH_TOKEN_PREFIX}{token_hash}"
    await redis_client.delete(key)


def verify_access_token(token: str) -> TokenPayload:
    try:
        payload = jwt.decode(
            token, _PUBLIC_KEY, algorithms=[JWT_ALGORITHM]
        )
        return TokenPayload(
            sub=payload["sub"],
            email=payload["email"],
            role=payload["role"],
            iat=payload["iat"],
            exp=payload["exp"],
            jti=payload.get("jti"),
        )
    except JWTError:
        raise ValueError("Invalid or expired token")


async def rotate_refresh_token(
    old_token: str, redis_client: Any, user_data: dict[str, Any]
) -> tuple[str, str]:
    user_id = await verify_refresh_token(old_token, redis_client)
    if not user_id:
        raise ValueError("Invalid refresh token")
    await delete_refresh_token(old_token, redis_client)
    access_token = create_access_token(user_data)
    refresh_token = await create_refresh_token(user_id, redis_client)
    return access_token, refresh_token


async def add_to_blacklist(jti: str, exp: int, redis_client: Any) -> None:
    ttl = max(1, exp - int(datetime.now(timezone.utc).timestamp()))
    key = f"{JWT_BLACKLIST_PREFIX}{jti}"
    await redis_client.setex(key, ttl, "1")


async def is_blacklisted(jti: str | None, redis_client: Any) -> bool:
    if not jti:
        return False
    key = f"{JWT_BLACKLIST_PREFIX}{jti}"
    return await redis_client.exists(key) > 0
