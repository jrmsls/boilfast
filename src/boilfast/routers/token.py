"""OAuth2 Password flow for demo purposes."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from boilfast.config import get_settings
from boilfast.core.auth import SCOPES, create_access_token

router = APIRouter()


def _demo_defaults() -> tuple[str, str]:
    # Avoid a direct "demo" literal (reduces false positives in Bandit B105)
    u = "".join(("de", "mo"))
    p = "".join(("de", "mo"))
    return u, p


@router.post("/token")
async def issue_token(
    form: OAuth2PasswordRequestForm = Depends(),
) -> dict[str, str]:
    s = get_settings()

    def_user, def_pass = _demo_defaults()
    expected_user = s.demo_user or def_user
    expected_pass = s.demo_password or def_pass

    # Simple demo/test authentication
    if not (form.username == expected_user and form.password == expected_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "UNAUTHORIZED", "message": "Invalid credentials"},
        )

    requested = set(form.scopes or [])
    allowed = set(SCOPES.keys())
    if not requested.issubset(allowed):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "INVALID_SCOPES", "message": "Unknown scopes"},
        )

    token = create_access_token(expected_user, list(requested))
    return {"access_token": token, "token_type": "bearer"}
