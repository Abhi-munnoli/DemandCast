import hashlib
import secrets
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User

tokens: dict[str, dict] = {}

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000)
    return f"{salt}${digest.hex()}"

def verify_password(password: str, hashed: str) -> bool:
    try:
        salt, digest = hashed.split("$", 1)
        check = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
        return secrets.compare_digest(check, digest)
    except ValueError:
        return False

def create_token(user: User) -> str:
    token = secrets.token_urlsafe(32)
    tokens[token] = {"id": user.id, "email": user.email, "role": user.role, "name": user.name}
    return token

def get_current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization[7:]
    session = tokens.get(token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    user = db.get(User, session["id"])
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user
