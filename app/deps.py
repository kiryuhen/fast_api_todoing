from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.auth import decode_token

def get_current_user(
        authorization: str | None = Header(default=None),
        db: Session = Depends(get_db)
) -> User:
    if not authorization:
        raise HTTPException(status_code=401, detail='Unauthorized')

    raw = authorization.strip()
    if raw.lower().startswith('Bearer '):
        raw = raw[7:].strip()

    user_id = decode_token(raw)
    if not user_id:
        raise HTTPException(status_code=401, detail='Unauthorized')

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail='Unauthorized')

    return user
