from jose import JWTError, jwt

from config import get_settings

JWT_ALGORITHM = "RS256"


def verify_token(token: str) -> dict:
    """Verify JWT and return payload. Raises ValueError if invalid."""
    settings = get_settings()
    if not settings.JWT_PUBLIC_KEY:
        raise ValueError("JWT_PUBLIC_KEY not configured")
    try:
        payload = jwt.decode(
            token, settings.JWT_PUBLIC_KEY, algorithms=[JWT_ALGORITHM]
        )
        return payload
    except JWTError as e:
        raise ValueError(f"Invalid token: {e}") from e
