from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.deps import get_db
from app.models import User
from app.schemas import UserCreate, UserOut, LoginRequest, Token
from app.security import hash_password, verify_password, create_access_token

router = APIRouter()

@router.post('/register')
def register_user(body:UserCreate, db:Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Email уже занят')
    else:
        user = User(
            email=body.email,
            hashed_password=hash_password(body.password),
            first_name=body.first_name
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return UserOut.model_validate(user)

@router.post('/login')
def login_user(body:LoginRequest, db:Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if user is None or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Неверный email или пароль')
    return Token(access_token=create_access_token(user.id), token_type='bearer')

