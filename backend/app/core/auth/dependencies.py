"""The check that protects an address: a valid token or a 401."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.auth import service
from app.core.db import get_session

bearer = HTTPBearer(auto_error=False)


def require_login(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    session: Annotated[Session, Depends(get_session)],
) -> str:
    """Return the token of the signed-in request."""
    if credentials is None or not service.is_valid_token(
        session, credentials.credentials, service.utc_now()
    ):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            detail="Sign in first",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials
