"""Hash de mots de passe et émission/validation de JWT.

NB : pour le scaffold on utilise PBKDF2 (stdlib) — aucune dépendance native.
En PRODUCTION, remplacer par Argon2 (argon2-cffi) : voir requirements.txt.
"""
import datetime as dt
import hashlib
import hmac
import os

import jwt

from .config import settings

_PBKDF2_ROUNDS = 200_000


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _PBKDF2_ROUNDS)
    return f"pbkdf2_sha256${_PBKDF2_ROUNDS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, rounds, salt_hex, digest_hex = stored.split("$")
        assert algo == "pbkdf2_sha256"
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(rounds))
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, AssertionError):
        return False


def _create_token(subject: str, token_type: str, expires: dt.timedelta) -> str:
    now = dt.datetime.now(dt.timezone.utc)
    payload = {"sub": subject, "type": token_type, "iat": now, "exp": now + expires}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def create_access_token(user_id: int) -> str:
    return _create_token(str(user_id), "access", dt.timedelta(minutes=settings.access_token_minutes))


def create_refresh_token(user_id: int) -> str:
    return _create_token(str(user_id), "refresh", dt.timedelta(days=settings.refresh_token_days))


def decode_token(token: str, expected_type: str) -> int:
    """Renvoie l'user_id ; lève jwt.PyJWTError si invalide/mauvais type."""
    payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("type de token inattendu")
    return int(payload["sub"])
