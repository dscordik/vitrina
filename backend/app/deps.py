from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import SessionLocal
from fastapi import Depends, HTTPException, status
from app.models import User, Business
from app.security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status_code=401, detail=detail, headers={'WWW-Authenticate': 'Bearer'})

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)):
    if credentials is None:
        raise _unauthorized('Требуется авторизация')
    token = decode_access_token(credentials.credentials)
    if token is None:
        raise _unauthorized('Невалидный токен')
    try:
        user_id = int(token['sub'])
    except (KeyError, TypeError, ValueError):
        user_id = None
    user = db.get(User, user_id)
    if user is None:
        raise _unauthorized('Пользователь не найден')
    return user

def get_owned_business(business_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    business = db.query(Business).filter(Business.id == business_id, Business.owner_id == user.id).first()
    if business is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Бизнес не найден')
    return business