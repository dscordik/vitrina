from fastapi import APIRouter, Depends, status, HTTPException
from app.config import settings
from app.deps import get_current_user, get_db, get_owned_business
from app.models import User, Business
from app.schemas import UserOut, BusinessCreate, BusinessOut, BusinessRename
from sqlalchemy.orm import Session

router = APIRouter()

@router.post('/businesses')
def create_business(body:BusinessCreate, user:User = Depends(get_current_user), db:Session = Depends(get_db)):
    user_business_count = db.query(Business).filter(Business.owner_id == user.id).count()
    if user_business_count >= settings.MAX_BUSINESSES_PER_USER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Лимит бизнесов исчерпан')
    unic_slug = db.query(Business).filter(Business.slug == body.slug).first()
    if unic_slug:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Адрес уже занят')
    business = Business(
        name=body.name,
        slug=body.slug,
        owner_id=user.id
    )
    db.add(business)
    db.commit()
    db.refresh(business)
    return BusinessOut.model_validate(business)

@router.get('/businesses')
def get_my_businesses(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    businesses = db.query(Business).filter(Business.owner_id == user.id).all()
    return [BusinessOut.model_validate(b) for b in businesses]

@router.get('/businesses/{business_id}')
def get_business_by_id(business:Business = Depends(get_owned_business)):
    return BusinessOut.model_validate(business)

@router.patch('/businesses/{business_id}')
def update_business(body:BusinessRename, business:Business = Depends(get_owned_business), db: Session = Depends(get_db)):
    business.name = body.name
    db.commit()
    db.refresh(business)
    return BusinessOut.model_validate(business)

@router.delete('/businesses/{business_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_business(business: Business = Depends(get_owned_business), db: Session = Depends(get_db)):
    db.delete(business)
    db.commit()