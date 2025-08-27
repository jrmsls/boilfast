"""JWT-based authentication and scope checks."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from boilfast.config import get_settings

SCOPES: dict[str, str] = {
    "orders:read": "Read orders",
    "orders:write": "Create/update/cancel orders",
    "customers:read": "Read customers",
    "customers:write": "Create/update customers",
}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token", scopes=SCOPES)


def decode_token(token: str) -> dict:
    """Decode a JWT and return its claims."""
    settings = get_settings()
    return jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],
    )


def create_access_token(subject: str, scopes: list[str]) -> str:
    """Create a short-lived JWT access token with scopes."""
    settings = get_settings()
    now = datetime.now(UTC)
    exp = now + timedelta(minutes=60)
    payload = {
        "sub": subject,
        "scopes": scopes,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def get_current_claims(token: Annotated[str, Depends(oauth2_scheme)]) -> dict:
    """Return claims from the bearer JWT or raise 401."""
    try:
        claims = decode_token(token)
        return claims
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": "UNAUTHORIZED",
                "message": "Invalid authentication token",
            },
        ) from exc


def require_scopes(required: set[str]) -> Callable[[dict], dict]:
    """Dependency factory enforcing required OAuth scopes."""

    def _enforce(claims: Annotated[dict, Depends(get_current_claims)]) -> dict:
        token_scopes = set(claims.get("scopes", []))
        if not required.issubset(token_scopes):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "code": "FORBIDDEN",
                    "message": "Insufficient scopes",
                },
            )
        return claims

    return _enforce
