from fastapi import APIRouter, Depends
from app.deps import get_current_user
from app.models import User
from app.schemas import UserOut

router = APIRouter()

@router.get('/me')
def get_me(user:User = Depends(get_current_user)):
    return UserOut.model_validate(user)