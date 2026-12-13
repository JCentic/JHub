"""Login rules. The current time is passed in, so tests can fake it."""

import hashlib
import secrets
from datetime import datetime, timedelta
from threading import Lock

from pwdlib import PasswordHash
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.auth.models import Account, Token
from app.core.clock import utc_now  # noqa: F401  (used as service.utc_now)

MIN_PIN_LENGTH = 6
MAX_PIN_LENGTH = 128
MAX_ATTEMPTS = 5
LOCK_TIME = timedelta(minutes=15)
TOKEN_LIFETIME = timedelta(days=30)

ACCOUNT_ID = 1

_password_hash = PasswordHash.recommended()
# Sign-ins are checked one at a time, so parallel guesses cannot skip the count.
_login_lock = Lock()


class AlreadySetUp(Exception):
    pass


class NotSetUp(Exception):
    pass


class WrongPin(Exception):
    pass


class Locked(Exception):
    def __init__(self, until: datetime):
        super().__init__("Sign-in is locked")
        self.until = until


def is_set_up(session: Session) -> bool:
    return session.get(Account, ACCOUNT_ID) is not None


def set_up(session: Session, pin: str, now: datetime) -> str:
    """Create the account and sign in."""
    if is_set_up(session):
        raise AlreadySetUp
    session.add(Account(id=ACCOUNT_ID, pin_hash=_password_hash.hash(pin)))
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise AlreadySetUp from error
    return _new_token(session, now)


def login(session: Session, pin: str, now: datetime) -> str:
    with _login_lock:
        _check_pin(session, pin, now)
        session.execute(delete(Token).where(Token.expires_at <= now))
        return _new_token(session, now)


def change_pin(
    session: Session, current_pin: str, new_pin: str, token: str, now: datetime
) -> None:
    """Set a new PIN and sign out everywhere except the request asking."""
    with _login_lock:
        account = _check_pin(session, current_pin, now)
        account.pin_hash = _password_hash.hash(new_pin)
        session.execute(delete(Token).where(Token.token_hash != _hash_token(token)))
        session.commit()


def reset_pin(session: Session, new_pin: str) -> None:
    """For a forgotten PIN, from the command line only. Signs out everywhere."""
    account = session.get(Account, ACCOUNT_ID)
    if account is None:
        raise NotSetUp
    account.pin_hash = _password_hash.hash(new_pin)
    account.failed_attempts = 0
    account.locked_until = None
    session.execute(delete(Token))
    session.commit()


def _check_pin(session: Session, pin: str, now: datetime) -> Account:
    """Return the account if the PIN is right. Wrong tries count towards a lock."""
    account = session.get(Account, ACCOUNT_ID)
    if account is None:
        raise NotSetUp
    if account.locked_until and now < account.locked_until:
        raise Locked(account.locked_until)

    if not _password_hash.verify(pin, account.pin_hash):
        account.failed_attempts += 1
        if account.failed_attempts >= MAX_ATTEMPTS:
            account.failed_attempts = 0
            account.locked_until = now + LOCK_TIME
        session.commit()
        if account.locked_until and now < account.locked_until:
            raise Locked(account.locked_until)
        raise WrongPin

    account.failed_attempts = 0
    account.locked_until = None
    session.commit()
    return account


def is_valid_token(session: Session, token: str, now: datetime) -> bool:
    query = select(Token.id).where(
        Token.token_hash == _hash_token(token), Token.expires_at > now
    )
    return session.scalar(query) is not None


def logout(session: Session, token: str) -> None:
    session.execute(delete(Token).where(Token.token_hash == _hash_token(token)))
    session.commit()


def _hash_token(token: str) -> str:
    # A token is long and random, so a fast hash is enough (unlike a PIN).
    return hashlib.sha256(token.encode()).hexdigest()


def _new_token(session: Session, now: datetime) -> str:
    token = secrets.token_urlsafe(32)
    session.add(
        Token(
            token_hash=_hash_token(token),
            created_at=now,
            expires_at=now + TOKEN_LIFETIME,
        )
    )
    session.commit()
    return token
