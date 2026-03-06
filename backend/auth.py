import hashlib
import secrets
from datetime import datetime

TOKEN_STORE: dict[str, dict] = {}


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    return hash_password(password) == password_hash


def create_token(user_id: int, username: str, role: str) -> str:
    token = secrets.token_urlsafe(32)
    TOKEN_STORE[token] = {
        "user_id": user_id,
        "username": username,
        "role": role,
        "created_at": datetime.utcnow().isoformat(),
    }
    return token
